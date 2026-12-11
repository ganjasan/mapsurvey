"""Telling free workspaces about the response limit (change free-plan-limit-announcement, #819).

From ``settings.FREE_RESPONSE_LIMIT_FROM`` a workspace without Pro sees and exports the
first ``settings.FREE_RESPONSE_LIMIT`` responses of each survey. Until that date every
creator of such a workspace is told: a one-time modal, a strip on every editor page and a
notice on Responses of a survey already above the limit. Who is told, until when, and the
counts the notices quote are decided HERE; templates and views never test a date or a plan.

The audience is the PLAN (``Entitlements.is_pro``), not ``covers``: a grant of the retired
Pro trial lifts nothing, so such a workspace must hear about the limit too.
"""
from django.conf import settings
from django.db.models import Count
from django.db.models.functions import Coalesce
from django.utils import timezone

#: How many surveys over the limit the modal names.
MODAL_SURVEY_ROWS = 5

#: The values `limit_announcement_clicked` accepts, so the endpoint can refuse junk.
TARGETS = ('pro', 'academic_nonprofit', 'agency', 'help', 'export', 'details', 'close')

#: Which preferences column a × remembers, per surface. Closing the modal is the
#: acknowledgement itself; the strip is ONE banner whether it speaks generally or, on
#: Responses, about the survey at hand -- closing it anywhere closes it everywhere.
CLOSE_FIELDS = {
    'modal': 'limit_announcement_seen_at',
    'strip': 'limit_strip_closed_at',
    'responses': 'limit_strip_closed_at',
}
SURFACES = ('modal', 'strip', 'responses')


def limit():
    return settings.FREE_RESPONSE_LIMIT


def starts_on():
    return settings.FREE_RESPONSE_LIMIT_FROM


def is_running(today=None):
    """The announcement period: before the switch-on date."""
    return (today or timezone.localdate()) < starts_on()


def in_audience(org, today=None):
    """A workspace is told while the announcement runs and it is not on Pro."""
    if org is None or not is_running(today):
        return False
    from billing.entitlements import for_organization
    return not for_organization(org).is_pro


def response_count(survey):
    """The survey's responses as Responses heads them: non-empty, not trashed sessions
    of the version family, moderated ones included. Independent of the page's version
    filter and its show-empty switch, so the notice does not flicker with them."""
    from data.scope import SessionScope
    return SessionScope.for_family(survey, include_moderated=True, nonempty=True).sessions().count()


def surveys_over_limit(org):
    """[(survey, count)] of the workspace's surveys above the limit, largest first.

    One grouped query: every non-draft survey row of the workspace (canonical rows and
    archived versions; trashed surveys left out), sessions folded onto their canonical
    survey. Draft copies own only test sessions and never count."""
    from data.scope import SessionScope
    from .models import SurveyHeader
    rows = SurveyHeader.objects.filter(
        organization=org, published_version__isnull=True,
    ).filter(deleted_at__isnull=True).values_list('id', flat=True)
    counts = (
        SessionScope(rows, include_moderated=True, nonempty=True).sessions()
        .annotate(root=Coalesce('survey__canonical_survey_id', 'survey_id'))
        .values('root').annotate(n=Count('id')).filter(n__gt=limit())
        .order_by('-n')
    )
    by_root = {row['root']: row['n'] for row in counts}
    if not by_root:
        return []
    surveys = SurveyHeader.objects.filter(
        id__in=by_root, deleted_at__isnull=True,
    ).only('id', 'name', 'uuid')
    return sorted(((s, by_root[s.id]) for s in surveys), key=lambda pair: -pair[1])


def pro_url(user, org):
    """The workspace's billing page for those who can buy, else the public pricing page.

    `?from=` names the announcement as the way in, so a checkout can be traced back to it
    -- and keeps the strip's link from reading as a second copy of the workspace
    navigation (`HeaderTest.test_workspace_pages_have_no_second_navigation`)."""
    from django.urls import reverse
    from .permissions import get_org_membership
    membership = get_org_membership(user, org)
    if membership is not None and membership.role in ('owner', 'admin'):
        path = reverse('org_billing', kwargs={'slug': org.slug})
    else:
        path = reverse('pricing')
    return f'{path}?from=limit_announcement'
