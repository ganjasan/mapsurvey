import json

from django.conf import settings
from django.utils import timezone
from django.core.cache import cache
from django.db.models import Q
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import render, get_object_or_404
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from . import product_events as pe
from .audit import audit
from .models import Question, Answer, SurveySession, VALIDATION_STATUS_CHOICES, FILE_INPUT_TYPES
from .export import OGR_AVAILABLE
from .comments import open_counts as _thread_counts
from .permissions import survey_permission_required
from billing.trial import may as trial_may
from .analytics import (
    SurveyAnalyticsService, PerformanceAnalyticsService, SessionValidationService,
    EDITABLE_ANSWER_TYPES, version_choices, _answers_q as _responses_answers_q,
    nonempty_sessions,
)
from .events import emit_event
from .layers import build_map_layers_metadata, layers_for, GEOMETRY_TEXT_FIELDS


def _map_layers_with_object_stats(survey):
    """Responses-tab layer metadata: FD-1's list plus, for layers bound to an
    Objects-on-the-map question, {key: {answers, headline, sessions}}."""
    from .object_stats import layer_object_stats
    metas = build_map_layers_metadata(survey)
    layers = {layer.pk: layer for layer in layers_for(survey)}
    for meta in metas:
        if meta.get('bound') and meta['id'] in layers:
            meta['object_stats'] = layer_object_stats(layers[meta['id']])
    area = study_area_reference_meta(survey)
    return ([area] if area else []) + metas


def study_area_reference_meta(survey):
    """The study area as one more reference layer of the Responses map (change
    map-layers-study-area, spec survey-study-area "Outline on the Responses map"): an outline only —
    no fog, not clickable, at the bottom of the stack — listed as "Study area" in the Layers panel.
    The geometry comes from the same gated endpoint the respondent map reads."""
    from django.conf import settings as django_settings
    from django.urls import reverse
    from django.utils.translation import gettext as _
    from .services.study_area import get as study_area_of
    if not django_settings.MAP_REFERENCE_LAYERS or study_area_of(survey) is None:
        return None
    return {
        'id': 'study_area', 'name': _('Study area'), 'color': '#4f46e5', 'label_field': '', 'show_popups': False,
        'source': 'study_area', 'show_tallies': False, 'bound': False, 'legend': [],
        'style': {'opacity': 1, 'weight': 2, 'fill_opacity': 0, 'radius': 5, 'icon': '', 'by': None},
        'url': reverse('survey_study_area_geojson', kwargs={'survey_slug': str(survey.uuid)}),
        'object_url': '',
    }
from .versioning import family_ids_with_draft


def _parse_filter_param(filters_str):
    """Parse '7:1,3;12:2' into {7: [1, 3], 12: [2]}. Returns {} on error."""
    if not filters_str:
        return {}
    result = {}
    try:
        for part in filters_str.split(';'):
            part = part.strip()
            if not part:
                continue
            qid_str, codes_str = part.split(':', 1)
            qid = int(qid_str)
            codes = [int(c) for c in codes_str.split(',') if c.strip()]
            if codes:
                result[qid] = codes
    except (ValueError, AttributeError):
        return {}
    return result


def _resolve_filtered_session_ids(survey, filter_map, service=None):
    """Return set of session PKs matching ALL filters (AND across questions, OR within).

    Chart filters carry lineage-representative question ids; when a service
    is given, each filter expands to the whole lineage so cross-version
    sessions match too.
    """
    if not filter_map:
        return None

    session_sets = None
    for question_id, codes in filter_map.items():
        q_obj = Q()
        for code in codes:
            q_obj |= Q(selected_choices__contains=[code])

        if service is not None:
            question = Question.objects.filter(id=question_id).first()
            qid_list = service._lineage_ids(question) if question else [question_id]
            base = Answer.objects.filter(
                question_id__in=qid_list,
                question__survey_section__survey_header_id__in=service.scope_ids,
            ).filter(_responses_answers_q())
        else:
            base = Answer.objects.filter(
                question_id=question_id,
                question__survey_section__survey_header=survey,
            ).filter(_responses_answers_q())

        matching = set(
            base.filter(q_obj).values_list('survey_session_id', flat=True)
        )
        if session_sets is None:
            session_sets = matching
        else:
            session_sets = session_sets & matching

    return session_sets if session_sets is not None else set()



def _limit_notice(request, survey):
    """The free-plan limit announcement on Responses (change free-plan-limit-announcement):
    for a survey of a non-Pro workspace already above the limit, before the switch-on date,
    the announcement's ONE strip (editor/partials/_limit_announcement.html, rendered by the
    base) names this survey's count and offers its export. The OWNING workspace decides,
    not the active one. Whether the strip shows at all (closed or not) is the strip's call."""
    from . import limit_announcement as la
    org = survey.organization
    if not la.in_audience(org):
        return None
    count = la.response_count(survey)
    if count <= la.limit():
        return None
    return {'count': count}


@survey_permission_required('viewer')
def analytics_dashboard(request, survey_uuid):
    """Full analytics dashboard page for a survey."""
    survey = request.survey
    # Creator returned to the data: the only return that means anything for a
    # project-shaped tool. Creator event, survey id only.
    pe.emit(pe.RESPONSES_VIEWED, request.user.pk, {'survey_id': str(survey.id)})
    version = request.GET.get('version', 'all')
    service = SurveyAnalyticsService(survey, version=version)

    overview = service.get_overview()
    hourly_sessions = service.get_hourly_sessions()
    session_hours = service.get_session_hours()
    geo_collection = service.get_geo_feature_collection()
    question_stats = service.get_all_question_stats()
    answer_matrix = service.get_answer_matrix()

    text_question_ids = [
        stat['question'].id for stat in question_stats
        if stat['type'] == 'text'
    ]

    # Performance tab data
    perf_service = PerformanceAnalyticsService(survey, version=version)
    funnel = perf_service.get_funnel()

    # Responses v2 (openspec: responses-v2-refactor): a separate template file, not
    # in-template conditionals, so the legacy path stays byte-identical and can be
    # deleted in one commit later.
    responses_v2 = getattr(settings, 'RESPONSES_V2', False)
    template_name = (
        'editor/analytics_dashboard_v2.html'
        if responses_v2
        else 'editor/analytics_dashboard.html'
    )

    # Overview-pane aggregates are v2-only: the legacy template has no Overview
    # and must not pay for its queries.
    overview_extras = service.get_overview_extras() if responses_v2 else None

    return render(request, template_name, {
        'limit_notice': _limit_notice(request, survey),
        'thread_counts': _thread_counts(survey, request.user),
        'overview_extras': overview_extras,
        'survey': survey,
        'effective_role': request.effective_survey_role,
        # Operator entry (change operator-entry): editors see the button; it is
        # live while the owning workspace holds the Pro feature, has it in a
        # live trial, or would start its trial with the first sheet
        # (change pro-trial-auto).
        'can_enter_responses': request.effective_survey_role in ('editor', 'owner'),
        'operator_entry_available': trial_may(survey.organization, 'operator_entry'),
        'version_choices': version_choices(survey),
        # The export dialog reads the same choices from its opener button.
        'version_choices_json': json.dumps(version_choices(survey)),
        'has_files': Question.objects.filter(
            survey_section__survey_header_id__in=service.scope_ids,
            input_type__in=FILE_INPUT_TYPES,
        ).exists(),
        'ogr_available': OGR_AVAILABLE,
        # The resolved value, not the raw parameter: an unresolvable one (v99,
        # or 'draft' where no draft exists) must leave the picker showing what
        # is actually reported below it.
        'current_version': service.scope.value,
        'total_sessions': overview['total_sessions'],
        'completed_count': overview['completed_count'],
        'completion_rate': overview['completion_rate'],
        'moderated': service.moderated_counts() if responses_v2 else None,
        'hourly_data_json': json.dumps(hourly_sessions),
        'session_hours_json': json.dumps(session_hours),
        'geo_json': json.dumps(geo_collection),
        'geo_features_count': len(geo_collection['features']),
        # The empty map has two different stories: no geo question to answer,
        # or geo questions that nobody has answered yet. Only the first should
        # send the creator to the editor.
        'has_geo_questions': survey.geo_questions().exists(),
        # Reference layers: metadata only, geometry comes from the gated endpoint.
        # Bound layers also carry per-object aggregates for the map badges and
        # the click-to-select (spec object-answers).
        'map_layers': _map_layers_with_object_stats(survey),
        'question_stats': question_stats,
        'answer_matrix_json': json.dumps(answer_matrix),
        'text_question_ids_json': json.dumps(text_question_ids),
        # Performance tab
        'event_summary': perf_service.get_event_summary(),
        'funnel': funnel,
        'has_conditional_steps': any(step['conditional'] or step['rule_broken'] for step in funnel),
        'referrer_breakdown': perf_service.get_referrer_breakdown(),
        'language_breakdown': perf_service.get_language_breakdown(),
        'device_breakdown': perf_service.get_device_breakdown(),
        'completion_by_referrer': perf_service.get_completion_by_referrer(),
        'page_load_stats': perf_service.get_page_load_stats(),
        'time_on_section': perf_service.get_time_on_section(),
        'campaign_breakdown': perf_service.get_campaign_breakdown(),
    })


@survey_permission_required('viewer')
def analytics_text_answers(request, survey_uuid, question_id):
    """HTMX partial: paginated text answers for a single question."""
    survey = request.survey
    # Family-wide lookup: the question may be an archived-lineage
    # representative, or the draft's clone under the draft scope
    question = get_object_or_404(
        Question,
        id=question_id,
        survey_section__survey_header_id__in=family_ids_with_draft(survey),
    )

    version = request.GET.get('version', 'all')
    service = SurveyAnalyticsService(survey, version=version)
    try:
        page = int(request.GET.get('page', 1))
    except (ValueError, TypeError):
        page = 1
    try:
        page_size = int(request.GET.get('page_size', 20))
    except (ValueError, TypeError):
        page_size = 20

    filters_str = request.GET.get('filters', '')
    filter_map = _parse_filter_param(filters_str)
    session_ids = _resolve_filtered_session_ids(survey, filter_map, service=service)

    result = service.get_text_answers(
        question, page=page, page_size=page_size, session_ids=session_ids,
    )

    return render(request, 'editor/partials/analytics_text_answers.html', {
        'survey': survey,
        'question': question,
        **result,
    })


@survey_permission_required('viewer')
def analytics_session_detail(request, survey_uuid, session_id):
    """HTMX partial: all answers for one session, with mini-map geo data."""
    survey = request.survey
    # An empty session is never shown anywhere (spec responses-empty-sessions): 404.
    session = get_object_or_404(
        nonempty_sessions(SurveySession.objects.filter(survey_id__in=family_ids_with_draft(survey))),
        id=session_id,
    )

    service = SurveyAnalyticsService(survey)
    answer_rows, geo_features = service.format_session_answers(session)
    # An entered (paper, interview, field) response is corrected in the entry
    # form; None for everything else (change operator-edit-from-responses).
    from .operator_entry_views import edit_links
    links = edit_links(request, survey, session)
    if links:
        section_of_object = {}
        for row in answer_rows:
            row['edit_url'] = links['section'](row['section_url_name'])
            if row['geo_object_id']:
                section_of_object[row['geo_object_id']] = row['section_url_name']
        for feature in geo_features:
            name = section_of_object.get(feature['properties']['object_id'])
            if name:
                feature['properties']['edit_url'] = links['section'](name, 'map')
    geo_collection = {'type': 'FeatureCollection', 'features': geo_features}

    from .comment_views import panel_context
    return render(request, 'editor/partials/analytics_session_detail.html', {
        **panel_context(request, survey, anchor=('session', str(session.id)), status='all', inline=True),
        'survey': survey,
        'session': session,
        'is_editor': request.effective_survey_role in ('editor', 'owner'),
        'answer_rows': answer_rows,
        'edit_start_url': links['start'] if links else None,
        'geo_json': json.dumps(geo_collection),
        # The same payload as an object, for `json_script` — it escapes the
        # respondent text these properties carry without `|safe`, which plain
        # interpolation into a <script> block cannot do.
        'geo_collection': geo_collection,
        'has_geo': bool(geo_features),
    })


@survey_permission_required('viewer')
def analytics_table(request, survey_uuid):
    """HTMX partial: paginated attribute table of all sessions."""
    survey = request.survey
    show_trash = request.GET.get('trash') == '1'
    version = request.GET.get('version', 'all')
    service = SurveyAnalyticsService(survey, include_deleted=show_trash, version=version)

    # A saved view (change data-analysis-views): `view=<id>` on the first request of a page
    # opened from one. Its stored state — keyed by question CODES — becomes the table's own
    # parameters here, so the rendered state form holds the filter and later requests repeat it.
    from data import responses_views
    params = request.GET
    opened_view = responses_views.view_for(survey, request.GET.get('view')) if request.GET.get('view') else None
    if opened_view is not None and not show_trash:
        params = request.GET.copy()
        for key in [k for k in params if k.startswith('cf_')] + ['required', 'q', 'sort', 'dir']:
            params.pop(key, None)
        for key, value in responses_views.params_from_config(opened_view.config, service).items():
            params[key] = value

    # Reuse existing filter parsing (ignored in trash mode)
    filter_map = _parse_filter_param(params.get('filters', ''))
    session_ids = _resolve_filtered_session_ids(survey, filter_map, service=service) if not show_trash else None

    try:
        page = int(params.get('page', 1))
    except (ValueError, TypeError):
        page = 1

    sort_col = params.get('sort', 'start_datetime')
    sort_dir = params.get('dir', 'desc')

    try:
        page_size = int(params.get('page_size', 50))
    except (ValueError, TypeError):
        page_size = 50
    page_size = min(max(page_size, 10), 500)

    # Per-column search: search_<col_key>=value
    col_search = {}
    for k, v in params.items():
        if k.startswith('search_') and v.strip():
            col_search[k[7:]] = v.strip()

    # Required questions unanswered (change responses-required-unanswered): one
    # on/off filter plus Complete. An `issues=` parameter from an old link is ignored.
    required_filter = params.get('required', '').strip()
    if required_filter not in ('missing', 'complete'):
        required_filter = ''

    # Typed column filters: cf_<col_key>=v:val1|val2 or r:min|max or d:min|max or t:query
    col_filters = {}
    for k, v in params.items():
        if k.startswith('cf_') and v.strip():
            col_key = k[3:]
            val = v.strip()
            if val.startswith('v:'):
                col_filters[col_key] = {'type': 'values', 'values': val[2:].split('|')}
            elif val.startswith('r:'):
                parts = val[2:].split('|')
                filt = {'type': 'range'}
                if len(parts) >= 1 and parts[0]: filt['min'] = parts[0]
                if len(parts) >= 2 and parts[1]: filt['max'] = parts[1]
                col_filters[col_key] = filt
            elif val.startswith('d:'):
                parts = val[2:].split('|')
                filt = {'type': 'date_range'}
                if len(parts) >= 1 and parts[0]: filt['min'] = parts[0]
                if len(parts) >= 2 and parts[1]: filt['max'] = parts[1]
                col_filters[col_key] = filt
            elif val.startswith('t:'):
                col_filters[col_key] = {'type': 'text', 'query': val[2:]}

    responses_v2 = getattr(settings, 'RESPONSES_V2', False)
    result = service.get_table_page(
        page=page, page_size=page_size, session_ids=session_ids,
        sort_col=sort_col, sort_dir=sort_dir, col_search=col_search,
        show_trash=show_trash, required_filter=required_filter or None,
        col_filters=col_filters, v2=responses_v2,
        query=params.get('q', '').strip(),
    )

    trash_count = 0
    if responses_v2:
        trash_count = nonempty_sessions(
            SurveySession.objects.deleted().filter(survey_id__in=service.scope_ids)
        ).count()

    return render(request, 'editor/partials/analytics_table.html', {
        'survey': survey,
        'show_trash': show_trash,
        'trash_count': trash_count,
        'moderated': service.moderated_counts() if responses_v2 else None,
        'is_editor': request.effective_survey_role in ('editor', 'owner'),
        'page_size_options': [10, 25, 50, 100, 250, 500],
        'required_filter': required_filter,
        'search_query': params.get('q', '').strip(),
        'filtered_ids_json': json.dumps(result.pop('filtered_ids', None) or []),
        # Column metadata for the mobile sort/filter sheet: key, label, type.
        'columns_meta_json': json.dumps([
            {'key': c['key'], 'label': c['label'], 'input_type': c['input_type']}
            for c in result['columns']
        ]),
        'default_hidden_json': json.dumps(
            [c['key'] for c in result['columns'] if c.get('default_hidden')]
        ),
        'unique_values_json': json.dumps(result.pop('unique_values', {})),
        'col_filters_json': json.dumps(col_filters),
        'col_filters_params': {k: v for k, v in params.items() if k.startswith('cf_') and v.strip()},
        'saved_views': responses_views.views_of(survey) if responses_v2 else [],
        'opened_view': opened_view,
        **result,
    })


@survey_permission_required('editor')
@require_POST
def analytics_view_save(request, survey_uuid):
    """Save the table's current filter as a view of the survey's responses dataset (change
    data-analysis-views). The body carries the table's own parameters."""
    from data import responses_views, services as data_services
    from survey.services.context import Actor
    survey = request.survey
    version = request.POST.get('version', 'all')
    service = SurveyAnalyticsService(survey, version=version)
    config = responses_views.config_from_params(request.POST, service)
    try:
        view = data_services.save_responses_view(Actor.from_request(request), survey,
                                                 request.POST.get('name', ''), config)
    except data_services.DataRefused as exc:
        return JsonResponse({'error': exc.message}, status=exc.status)
    return JsonResponse({'id': view.pk, 'name': view.name, 'url': responses_views.open_url(view)}, status=201)


@survey_permission_required('editor')
@require_POST
def analytics_view_delete(request, survey_uuid, view_id):
    """Delete a saved Responses view nothing uses."""
    from data import responses_views, services as data_services
    from survey.services.context import Actor
    view = responses_views.view_for(request.survey, view_id)
    if view is None:
        raise Http404
    try:
        data_services.delete_view(Actor.from_request(request), view)
    except data_services.DataRefused as exc:
        return JsonResponse({'error': exc.message}, status=exc.status)
    return JsonResponse({'deleted': view_id})


@survey_permission_required('editor')
@require_POST
def analytics_answer_edit(request, survey_uuid, session_id, question_id):
    """Edit or create an answer value for a session+question pair."""
    session = get_object_or_404(SurveySession, id=session_id, survey_id__in=family_ids_with_draft(request.survey))
    question = get_object_or_404(
        Question, id=question_id,
        survey_section__survey_header=request.survey,
        parent_question_id__isnull=True,
    )
    try:
        body = json.loads(request.body)
        value = body.get('value')
    except (json.JSONDecodeError, AttributeError):
        return HttpResponse(status=400)

    # Type gate before any query: a geo question holds one root answer per
    # feature, and get_or_create over those raised MultipleObjectsReturned (500).
    itype = question.input_type
    if itype not in EDITABLE_ANSWER_TYPES:
        return HttpResponse(status=400)

    answer = Answer.objects.filter(
        survey_session=session, question=question, parent_answer_id__isnull=True,
    ).order_by('id').first()
    if answer is None:
        answer = Answer.objects.create(survey_session=session, question=question)

    if itype in ('text', 'text_line', 'datetime'):
        answer.text = str(value) if value is not None else ''
        answer.save(update_fields=['text'])
    elif itype in ('number', 'range'):
        try:
            answer.numeric = float(value) if value not in (None, '') else None
        except (ValueError, TypeError):
            return HttpResponse(status=400)
        answer.save(update_fields=['numeric'])
    elif itype in ('choice', 'rating'):
        try:
            answer.selected_choices = [int(value)] if value not in (None, '') else []
        except (ValueError, TypeError):
            return HttpResponse(status=400)
        answer.save(update_fields=['selected_choices'])
    elif itype == 'multichoice':
        if not isinstance(value, list):
            return HttpResponse(status=400)
        try:
            answer.selected_choices = [int(v) for v in value]
        except (ValueError, TypeError):
            return HttpResponse(status=400)
        answer.save(update_fields=['selected_choices'])

    from . import required_state
    required_state.refresh(session)
    return HttpResponse(status=204)


@survey_permission_required('editor')
@require_POST
def analytics_session_update_tags(request, survey_uuid, session_id):
    """Update tags and notes on a session."""
    session = get_object_or_404(SurveySession, id=session_id, survey_id__in=family_ids_with_draft(request.survey))
    try:
        body = json.loads(request.body)
    except (json.JSONDecodeError, AttributeError):
        return HttpResponse(status=400)
    if 'tags' in body:
        tags = body['tags']
        if not isinstance(tags, list) or not all(isinstance(t, str) for t in tags):
            return HttpResponse(status=400)
        session.tags = [t.strip() for t in tags if t.strip()]
    if 'notes' in body:
        session.notes = str(body['notes'])[:2000]
    session.save(update_fields=['tags', 'notes'])
    return HttpResponse(status=204)


@survey_permission_required('editor')
@require_POST
def analytics_session_set_status(request, survey_uuid, session_id):
    """Set validation_status on a session."""
    session = get_object_or_404(SurveySession, id=session_id, survey_id__in=family_ids_with_draft(request.survey), is_deleted=False)
    status = request.POST.get('validation_status', '')
    svc = SessionValidationService()
    old = session.validation_status or ''
    try:
        svc.set_status(session, status)
    except ValueError:
        return HttpResponse(status=400)
    # The same row the API's moderation writes (change api-v2-responses, D6).
    audit(request, 'response_status', request.survey, session_id=session.pk, old=old, new=status)
    return HttpResponse(status=204)


@survey_permission_required('editor')
@require_POST
def analytics_session_trash(request, survey_uuid, session_id):
    """Soft-delete a session (move to trash)."""
    session = get_object_or_404(SurveySession, id=session_id, survey_id__in=family_ids_with_draft(request.survey), is_deleted=False)
    svc = SessionValidationService()
    svc.trash(session)
    return HttpResponse(status=204, headers={'HX-Trigger': 'sessionTrashed'})


@survey_permission_required('editor')
@require_POST
def analytics_session_restore(request, survey_uuid, session_id):
    """Restore a trashed session."""
    session = get_object_or_404(SurveySession, id=session_id, survey_id__in=family_ids_with_draft(request.survey), is_deleted=True)
    svc = SessionValidationService()
    svc.restore(session)
    return HttpResponse(status=204, headers={'HX-Trigger': 'sessionRestored'})


@survey_permission_required('editor')
@require_POST
def analytics_session_hard_delete(request, survey_uuid, session_id):
    """Permanently delete a trashed session and all its answers."""
    session = get_object_or_404(SurveySession, id=session_id, survey_id__in=family_ids_with_draft(request.survey), is_deleted=True)
    svc = SessionValidationService()
    svc.hard_delete(session)
    return HttpResponse(status=204, headers={'HX-Trigger': 'sessionDeleted'})


def _parse_bulk_session_ids(request, survey):
    """Parse JSON body and return list of SurveySession objects for the given IDs."""
    try:
        body = json.loads(request.body)
        ids = body.get('session_ids', [])
    except (json.JSONDecodeError, AttributeError):
        return []
    if not isinstance(ids, list):
        return []
    return list(SurveySession.objects.filter(id__in=ids, survey_id__in=family_ids_with_draft(survey)))


@survey_permission_required('editor')
@require_POST
def analytics_bulk_set_status(request, survey_uuid):
    """Bulk set validation_status on multiple sessions."""
    from django.db import transaction
    sessions = _parse_bulk_session_ids(request, request.survey)
    try:
        body = json.loads(request.body)
        status = body.get('status', '')
    except (json.JSONDecodeError, AttributeError):
        return HttpResponse(status=400)
    svc = SessionValidationService()
    changed = []
    try:
        with transaction.atomic():
            for s in sessions:
                changed.append({'session_id': s.pk, 'old': s.validation_status or ''})
                svc.set_status(s, status)
    except ValueError:
        return HttpResponse(status=400)
    if changed:
        audit(request, 'response_status', request.survey, sessions=changed, new=status)
    return HttpResponse(status=204, headers={'HX-Trigger': 'bulkActionDone'})


@survey_permission_required('editor')
@require_POST
def analytics_bulk_trash(request, survey_uuid):
    """Bulk soft-delete multiple sessions."""
    from django.db import transaction
    sessions = _parse_bulk_session_ids(request, request.survey)
    svc = SessionValidationService()
    with transaction.atomic():
        for s in sessions:
            if not s.is_deleted:
                svc.trash(s)
    return HttpResponse(status=204, headers={'HX-Trigger': 'bulkActionDone'})


@survey_permission_required('editor')
@require_POST
def analytics_bulk_restore(request, survey_uuid):
    """Bulk restore multiple trashed sessions."""
    from django.db import transaction
    sessions = _parse_bulk_session_ids(request, request.survey)
    svc = SessionValidationService()
    with transaction.atomic():
        for s in sessions:
            if s.is_deleted:
                svc.restore(s)
    return HttpResponse(status=204, headers={'HX-Trigger': 'bulkActionDone'})


@survey_permission_required('editor')
@require_POST
def analytics_bulk_hard_delete(request, survey_uuid):
    """Bulk permanently delete multiple trashed sessions."""
    from django.db import transaction
    sessions = _parse_bulk_session_ids(request, request.survey)
    svc = SessionValidationService()
    with transaction.atomic():
        for s in sessions:
            if s.is_deleted:
                svc.hard_delete(s)
    return HttpResponse(status=204, headers={'HX-Trigger': 'bulkActionDone'})


_ALLOWED_CLIENT_EVENTS = {'page_load', 'page_leave'}


@csrf_exempt
@require_POST
def analytics_track_event(request):
    """Public fire-and-forget endpoint for client-side events (page_load, page_leave).

    Security: session_id validated against request.session.
    Rate limited to 20 events/hour/survey_session via Django cache.
    """
    content_type = request.content_type or ''
    if 'application/json' not in content_type:
        return JsonResponse({'error': 'bad content-type'}, status=400)

    try:
        body = json.loads(request.body)
        client_session_id = int(body['session_id'])
        event_type = str(body.get('event_type', ''))
        section_name = str(body.get('section_name', ''))[:100]
    except (KeyError, ValueError, TypeError, json.JSONDecodeError):
        return JsonResponse({'error': 'bad payload'}, status=400)

    if event_type not in _ALLOWED_CLIENT_EVENTS:
        return JsonResponse({'error': 'invalid event_type'}, status=400)

    # Validate session ownership via server session.
    # Fall back to DB lookup for page_leave — the thanks page may have
    # already cleared survey_session_id before the beacon arrives.
    server_session_id = request.session.get('survey_session_id')
    if server_session_id and server_session_id != client_session_id:
        return JsonResponse({}, status=204)
    if not server_session_id and not SurveySession.objects.filter(pk=client_session_id).exists():
        return JsonResponse({}, status=204)
    # Operator-entered sessions write no SurveyEvent rows (change operator-entry).
    if SurveySession.objects.filter(pk=client_session_id).exclude(source=SurveySession.SOURCE_ONLINE).exists():
        return JsonResponse({}, status=204)

    # Rate limit keyed on survey_session_id
    rl_key = f"evt_rl_{client_session_id}"
    count = cache.get(rl_key, 0)
    if count >= settings.TRACK_EVENT_RATE_LIMIT:
        return JsonResponse({}, status=429)
    cache.set(rl_key, count + 1, 3600)

    # Build metadata based on event type
    metadata = {'section_name': section_name}
    if event_type == 'page_load':
        try:
            load_ms = int(body['load_ms'])
        except (KeyError, ValueError, TypeError):
            return JsonResponse({'error': 'bad payload'}, status=400)
        if load_ms <= 0 or load_ms > 120_000:
            return JsonResponse({'error': 'invalid timing'}, status=400)
        metadata['load_ms'] = load_ms
    elif event_type == 'page_leave':
        # The row itself records when the respondent was last seen; the
        # Responses table reads it for the duration of abandoned sessions.
        SurveySession.objects.filter(pk=client_session_id).update(last_activity_at=timezone.now())
        try:
            time_on_page_ms = int(body.get('time_on_page_ms', 0))
        except (ValueError, TypeError):
            time_on_page_ms = 0
        if 0 < time_on_page_ms <= 3_600_000:  # cap at 1 hour
            metadata['time_on_page_ms'] = time_on_page_ms

    try:
        session = SurveySession.objects.get(pk=client_session_id)
        emit_event(session, event_type, metadata)
    except SurveySession.DoesNotExist:
        pass

    return JsonResponse({}, status=204)


# ─── Shared map moderation (spec shared-map-moderation) ─────────────────────

@survey_permission_required('editor')
@require_POST
def analytics_object_status(request, survey_uuid, layer_id, key):
    """Approve / hide / show one respondent's mark on a `question` layer."""
    from django.conf import settings as django_settings
    from django.http import Http404, JsonResponse
    from .layers import layer_owner
    from .models import LayerObject, SurveyMapLayer
    if not django_settings.MAP_REFERENCE_LAYERS:
        raise Http404
    layer = get_object_or_404(SurveyMapLayer.objects.defer(*GEOMETRY_TEXT_FIELDS), pk=layer_id, survey=layer_owner(request.survey), source='question')
    obj = get_object_or_404(LayerObject, layer=layer, key=key)
    from .services import layers as svc_layers
    from .services.context import Actor
    try:
        svc_layers.set_object_status(Actor.from_request(request), layer, obj, request.POST.get('status', ''))
    except svc_layers.LayerError:
        return HttpResponse(status=400)
    return JsonResponse({'key': obj.key, 'status': obj.status})


@survey_permission_required('editor')
@require_POST
def analytics_comment_hidden(request, survey_uuid, answer_id):
    """Hide / show one comment (a text sub-answer about a `question`-layer object)."""
    from django.conf import settings as django_settings
    from django.http import Http404, JsonResponse
    from .layers import rebuild_layer
    if not django_settings.MAP_REFERENCE_LAYERS:
        raise Http404
    answer = get_object_or_404(
        Answer, pk=answer_id, layer_object__isnull=False,
        layer_object__layer__source='question',
        survey_session__survey_id__in=family_ids_with_draft(request.survey),
    )
    answer.hidden = request.POST.get('hidden', '') in ('1', 'true', 'on')
    answer.save(update_fields=['hidden'])
    rebuild_layer(answer.layer_object.layer)
    return JsonResponse({'id': answer.pk, 'hidden': answer.hidden})
