from django.http import Http404
from django.shortcuts import redirect, render

from .respondent_language import activate_survey_language
from .permissions import get_effective_survey_role, SURVEY_ROLE_RANK
from .embedding import frame_ancestors


def mark_indexing(request, survey):
    """Flag whether this survey's pages may be indexed.

    Only a published survey may. Everything else -- draft, testing, closed,
    archived -- is either not ready for an audience or no longer has one, and
    the sitemap fix alone does not cover it: crawlers reach unpublished surveys
    through links creators circulate before publishing, which is how seven
    `private` drafts ended up crawled in the two days after error tracking
    shipped.

    Set here, applied by `SurveyIndexingMiddleware`. A flag rather than a
    header on the spot because the caller often returns `None` and lets the
    view build its own response, and because `survey_header` redirects to a
    section or a language picker -- a header set on a response we do not own
    would be lost.
    """
    request.survey_noindex = survey.status != 'published'


def mark_embeddable(request, survey):
    """Flag which sites may frame this survey's pages (change embed-surveys).

    Set here, applied by `SurveyEmbedMiddleware` as a `frame-ancestors`
    directive, for the same reason `mark_indexing` is split from its
    middleware. The allow-list lives on the canonical row: that is the survey
    `resolve_survey` serves, whichever version the link named. Not called for
    a draft or a held lure, so those keep `X-Frame-Options: SAMEORIGIN`.
    """
    from .versioning import canonical_of
    hosts = canonical_of(survey).embed_allowed_hosts or []
    request.survey_frame_ancestors = frame_ancestors(hosts)


def check_survey_access(request, survey):
    """Check if the current request is allowed to access the survey.

    Returns None if access is allowed, or an HttpResponse to return instead.
    """
    mark_indexing(request, survey)

    # Editors and owners always bypass access control
    if request.user.is_authenticated:
        role = get_effective_survey_role(request.user, survey)
        if role and SURVEY_ROLE_RANK.get(role, -1) >= SURVEY_ROLE_RANK.get('editor', 99):
            mark_embeddable(request, survey)
            return None

    status = survey.status

    if status == 'draft':
        # Still a bare 404. The body comes from `survey_not_found`, wired as
        # handler404, so a draft and a UUID that names nothing produce the same
        # response down to the headers -- rendering an "unavailable" page here
        # instead would make a draft distinguishable, which is the survey
        # enumeration `tenant-data-exposure` just closed.
        raise Http404

    if status == 'testing':
        mark_embeddable(request, survey)
        return _check_testing_access(request, survey)

    if status == 'published':
        # Held for the owner's phishing review (openspec: phishing-content-review):
        # the same 404 page an unknown UUID gets, so a held lure is
        # indistinguishable from a dead link — and no session is created.
        from .content_screening import is_held
        if is_held(survey):
            request.survey_noindex = True
            activate_survey_language(request, survey)
            return render(request, 'survey_unavailable.html', status=404)
        mark_embeddable(request, survey)
        # The survey period (change survey-schedule): exact to the minute here,
        # whatever the periodic task has done. Before the start a findable
        # "opens on" page (200, noindex); after the end the closed page a
        # `closed` survey gets. Neither view creates a session.
        from . import schedule
        current = schedule.phase(survey)
        if current in ('before', 'after'):
            activate_survey_language(request, survey)
        if current == 'before':
            request.survey_noindex = True
            owner = schedule._canonical(survey)
            return render(request, 'survey_not_yet_open.html', {
                'survey': survey,
                'opens_text': schedule.format_in_zone(owner.opens_at, survey),
                'zone_name': schedule.zone_name(survey),
            })
        if current == 'after':
            return render(request, 'survey_closed.html', {'survey': survey})
        return _check_published_access(request, survey)

    if status in ('closed', 'archived'):
        mark_embeddable(request, survey)
        activate_survey_language(request, survey)
        return render(request, 'survey_closed.html', {'survey': survey})

    mark_embeddable(request, survey)
    return None


def _check_testing_access(request, survey):
    """Testing surveys require a valid test token or password (if set)."""
    session_key = f'test_access_{survey.id}'

    # Already validated in this session
    if request.session.get(session_key):
        return None

    # Check token in query params
    token = request.GET.get('token')
    if token:
        try:
            import uuid as uuid_module
            parsed = uuid_module.UUID(str(token))
            if parsed == survey.test_token:
                request.session[session_key] = True
                return None
        except (ValueError, AttributeError):
            pass

    # If no password set, allow open access in testing
    if not survey.has_password():
        return None

    # Check password session
    password_key = f'survey_password_{survey.id}'
    if request.session.get(password_key):
        return None

    # No valid access — redirect to password page
    from django.urls import reverse
    return redirect(reverse('survey_password_gate', kwargs={'survey_slug': str(survey.uuid)}))


def _check_published_access(request, survey):
    """Published surveys are open unless password-protected."""
    if not survey.has_password():
        return None

    password_key = f'survey_password_{survey.id}'
    if request.session.get(password_key):
        return None

    from django.urls import reverse
    return redirect(reverse('survey_password_gate', kwargs={'survey_slug': str(survey.uuid)}))
