import hashlib
import hmac
import json
from django.conf import settings
from django.db.models import Case, IntegerField, When
from django.utils.translation import gettext as _

from .models import Membership

# Mirrors the settings.py default. Duplicated deliberately: the point is to have a
# value that survives an empty setting, so deriving it from the setting is circular.
POSTHOG_API_HOST_DEFAULT = 'https://eu.i.posthog.com'


def mapbox(request):
    """The public token and the Streets entry (change map-styles-library, #542).

    Surfaces that offer the survey's basemaps render `{% basemap_table %}`; the four
    streets-only maps (settings picker, reference-layer style preview, Responses overview
    thumbnail and map modal) build their one layer from `MAPBOX_STREETS` — the same
    resolver entry, so the 512-px tile shape cannot drift between them. The secret
    styles token is deliberately absent: it belongs to the worker."""
    from . import basemaps
    streets = basemaps.resolve('streets', None)
    return {
        'MAPBOX_ACCESS_TOKEN': settings.MAPBOX_ACCESS_TOKEN,
        'MAPBOX_STREETS': json.dumps(streets.leaflet() if streets else None),
    }


def contact(request):
    return {
        'CONTACT_EMAIL': getattr(settings, 'CONTACT_EMAIL', ''),
        'CONTACT_TELEGRAM': getattr(settings, 'CONTACT_TELEGRAM', ''),
        'GITHUB_REPO_URL': getattr(settings, 'GITHUB_REPO_URL', ''),
        'DEMO_SURVEY_URL': getattr(settings, 'DEMO_SURVEY_URL', ''),
    }


def survey_start(request):
    """The creator's remembered way to start (change first-survey-onboarding).

    `survey_start_default` drives how the dashboard renders "+ New Survey":
    '' = the start page, 'ai' = the create page, 'blank' = a one-click POST.
    Lazy like `whats_new`: one small query, and only when a template reads it.
    """
    from django.utils.functional import SimpleLazyObject

    def build():
        from .models import CreatorPreferences
        user = getattr(request, 'user', None)
        if user is None or not user.is_authenticated:
            return ''
        row = (CreatorPreferences.objects
               .filter(user=user).values_list('survey_start_default', flat=True)
               .first())
        return row or ''

    return {'survey_start_default': SimpleLazyObject(build)}


def mobile_adaptive(request):
    return {
        'MOBILE_EDITOR_NAV': getattr(settings, 'MOBILE_EDITOR_NAV', False),
        'EDITOR_AUTOSAVE': getattr(settings, 'EDITOR_AUTOSAVE', False),
        'LIVE_SURVEY_EDITING': getattr(settings, 'LIVE_SURVEY_EDITING', False),
        'CREATE_STEER_AI': getattr(settings, 'CREATE_STEER_AI', False),
        'CONDITIONAL_VISIBILITY': getattr(settings, 'CONDITIONAL_VISIBILITY', False),
        'FILE_UPLOAD_QUESTIONS': getattr(settings, 'FILE_UPLOAD_QUESTIONS', False),
        'RESPONSES_V2': getattr(settings, 'RESPONSES_V2', False),
    }


def analytics(request):
    return {
        # Google Search Console URL-prefix verification (meta-tag method).
        # Empty (default) renders nothing; set the env var to the token GSC shows.
        'GOOGLE_SITE_VERIFICATION': getattr(settings, 'GOOGLE_SITE_VERIFICATION', ''),
        'POSTHOG_PROJECT_KEY': _posthog_key_for(request),
        # The browser gets the client host -- the first-party proxy when one is
        # provisioned, the PostHog host otherwise. The server-side client keeps
        # POSTHOG_API_HOST (survey/apps.py); the two are separate on purpose.
        #
        # The whole chain is resolved here, at request time, rather than in
        # settings.py at import time -- otherwise an override of POSTHOG_API_HOST
        # would move the server and leave the browser on the value frozen at
        # startup. The last link matters because an empty api_host initialises the
        # SDK against nothing, which is indistinguishable from working analytics
        # until someone notices the project has no events.
        'POSTHOG_CLIENT_HOST': (
            getattr(settings, 'POSTHOG_CLIENT_HOST', '')
            or getattr(settings, 'POSTHOG_API_HOST', '')
            or POSTHOG_API_HOST_DEFAULT
        ),
        'POSTHOG_PERSON': _posthog_person(request),
        # Off unless switched on; see settings.py for why it is an environment variable.
        'POSTHOG_SESSION_REPLAY': bool(getattr(settings, 'POSTHOG_SESSION_REPLAY', False)),
    }


def _posthog_key_for(request):
    """The PostHog key, or '' on surfaces that belong to somebody else's audience.

    Returning an empty key rather than a separate template flag reuses the
    "unset means off" shape the other trackers already have, so one `{% if %}`
    in `_analytics.html` covers both "not configured" and "not our page".
    """
    key = getattr(settings, 'POSTHOG_PROJECT_KEY', '')
    if not key:
        return ''
    path = getattr(request, 'path', '') or ''
    excluded = getattr(settings, 'POSTHOG_EXCLUDED_PREFIXES', ())
    if any(path.startswith(prefix) for prefix in excluded):
        return ''
    # Respondent surfaces the prefix test cannot see: the editor's preview iframes serve a real
    # respondent page from under `/editor/`, where we do want tracking on the page around them.
    # `resolver_match` is None before URL resolution (an error page rendered by middleware, say);
    # treat that as not excluded -- tracking a page we meant to track is the recoverable
    # direction, silently losing the editor is not.
    match = getattr(request, 'resolver_match', None)
    excluded_views = getattr(settings, 'POSTHOG_EXCLUDED_VIEW_NAMES', ())
    if match is not None and match.url_name in excluded_views:
        return ''
    return key


def _posthog_person(request):
    """Identify data for a signed-in creator, or None.

    `distinct_id` is the primary key, not the email or username: both of those
    are editable, and re-identifying an existing person under a new id would
    split one creator's history into two.
    """
    user = getattr(request, 'user', None)
    if user is None or not user.is_authenticated:
        return None
    date_joined = getattr(user, 'date_joined', None)
    return {
        'distinct_id': str(user.pk),
        'email': user.email or '',
        'username': user.get_username(),
        'date_joined': date_joined.isoformat() if date_joined else '',
    }


def active_org(request):
    """Inject active organization and user's org list into template context."""
    if not hasattr(request, 'user') or not request.user.is_authenticated:
        return {}

    org = getattr(request, 'active_org', None)
    memberships = (
        Membership.objects
        .filter(user=request.user)
        .select_related('organization')
        .order_by('joined_at')
    )
    user_orgs = [m.organization for m in memberships]
    org_role = None
    for m in memberships:
        if org and m.organization_id == org.id:
            org_role = m.role
            break

    return {
        'active_org': org,
        'user_orgs': user_orgs,
        'org_role': org_role,
    }


def _onboarding(org, role):
    """A creator before their first survey (change onboarding-friction, #638): the
    sidebar opens as the rail on workspace-level pages too, so nothing in the
    navigation competes with the start page. Same test as the dashboard's
    redirect to the start page; viewers cannot create, so never."""
    if org is None or role not in ('owner', 'admin', 'editor'):
        return False
    from .models import SurveyHeader
    return not SurveyHeader.objects.filter(
        organization=org, is_canonical=True, deleted_at__isnull=True).exists()


def app_nav(request):
    """The application sidebar (change app-sidebar): whether it shows, which item is active,
    the rows this member sees and the workspace's plan chip. Lazy: pages without the sidebar
    never touch billing."""
    from django.utils.functional import SimpleLazyObject
    from . import app_nav as nav

    if not nav.shows_sidebar(request):
        return {'app_nav': {'show': False}}

    def build():
        org = getattr(request, 'active_org', None)
        role = None
        if org is not None:
            role = (Membership.objects.filter(user=request.user, organization=org)
                    .values_list('role', flat=True).first())
        return {
            'show': True,
            'active': nav.active_item(request),
            'modules': nav.MODULES,
            'integrations': nav.items_for(role, nav.INTEGRATIONS),
            'library': nav.items_for(role, nav.LIBRARY) if org is not None else (),
            'workspace': nav.items_for(role) if org is not None else (),
            'plan': nav.plan_chip(org, request.user),
            'onboarding': _onboarding(org, role),
        }

    return {'app_nav': SimpleLazyObject(build)}


def icon_sprites(request):
    """Hashed sprite URLs and the picker catalog URL for the browser-side marker icon resolver.

    Rendered into `data-icon-sprites` on <body> by the base templates, so `MarkerIcon` never
    hard-codes a static path that the manifest storage has renamed.
    """
    from django.templatetags.static import static
    from survey import marker_icons
    return {
        'ICON_SPRITES_JSON': json.dumps(marker_icons.sprite_urls()),
        'ICON_CATALOG_URL': static(marker_icons.CATALOG_STATIC_PATH),
    }


def _hero_link(hero):
    """The hero's call-to-action URL: `link` resolved, `link_query` appended."""
    from django.urls import NoReverseMatch, reverse
    try:
        url = reverse(hero.link)
    except NoReverseMatch:
        # A renamed URL name since the entry shipped: the banner still renders,
        # without its button. The shipped-directory test keeps this off deploys.
        return ''
    return f'{url}?{hero.link_query}' if hero.link_query else url


def whats_new(request):
    """In-app changelog state for the editor chrome (change in-app-changelog).

    Lazy on purpose: this processor runs for every template, respondent pages
    included, and only `editor_base.html` reads the value. Nothing is computed
    -- and no query runs -- until a template touches `whats_new`. Anonymous
    users resolve to the empty shape without a query either.
    """
    from django.utils.functional import SimpleLazyObject

    def build():
        from django.utils import timezone
        from . import changelog
        from .changelog_audience import Audience
        from .models import CreatorPreferences, SurveyHeader
        empty = {'latest': None, 'unseen': (), 'unseen_count': 0,
                 'show_card': False, 'card': None, 'cards': True,
                 'hero': None, 'hero_chips': (), 'hero_note': '', 'hero_link': ''}
        user = getattr(request, 'user', None)
        if user is None or not user.is_authenticated:
            return empty
        # A creator opening their own survey, its password gate or a public
        # results page is on a respondent surface: no changelog chrome there,
        # whichever base template the page happens to extend.
        path = getattr(request, 'path', '') or ''
        if any(path.startswith(prefix) for prefix in changelog.RESPONDENT_PREFIXES):
            return empty
        newest = changelog.latest()
        if newest is None:
            return empty
        prefs = (CreatorPreferences.objects
                 .filter(user=user)
                 .values('changelog_seen', 'changelog_cards')
                 .first()) or {'changelog_seen': '', 'changelog_cards': True}
        seen = prefs['changelog_seen']
        unseen = changelog.unseen(seen)
        value = dict(empty, latest=newest, unseen=unseen, unseen_count=len(unseen),
                     cards=prefs['changelog_cards'])
        if not unseen or not prefs['changelog_cards']:
            return value
        # The hero tier (change changelog-hero): a pending hero is the only
        # thing shown, and only the dashboard draws it; the small card waits.
        # Audience predicates run only while an unseen hero is inside its
        # lifetime -- for everyone else this costs nothing new.
        org = getattr(request, 'active_org', None)
        hero = None
        if changelog.hero_candidates(seen, timezone.localdate()):
            audience = Audience(user, org)
            hero = changelog.hero_for(seen, audience)
        # The sidebar shows the NEWEST unseen entry (owner, 2026-11-07): a pending hero
        # wins only when nothing newer has shipped since; an older hero no longer keeps a
        # newer card out of sight for its 30 days. Ids start with the date, so newer = larger.
        card = changelog.latest_card(seen)
        if hero is not None and card is not None and card.id > hero.id:
            hero = None
        if hero is not None:
            value['hero'] = hero
            value['hero_link'] = _hero_link(hero)
            value['hero_note'] = hero.note if (
                hero.note and (not hero.note_if or audience.holds(hero.note_if))) else ''
            names = ()
            if org is not None and any(changelog.CHIP_PLACEHOLDER in c for c in hero.chips):
                names = (SurveyHeader.objects
                         .filter(organization=org, is_canonical=True, published_version__isnull=True,
                                 deleted_at__isnull=True)
                         .annotate(live=Case(When(status='published', then=0), default=1,
                                             output_field=IntegerField()))
                         .order_by('live', '-created_at')
                         .values_list('name', flat=True)[:len(hero.chips)])
            value['hero_chips'] = changelog.render_chips(hero, names)
            return value
        value['card'] = card
        value['show_card'] = card is not None
        return value

    return {'whats_new': SimpleLazyObject(build)}


def support_chat(request):
    """Chatwoot widget config and, for a signed-in creator, the identity to hand it.

    The identifier is the primary key, not the email -- same reason as
    `_posthog_person`: an edited email would split one creator into two contacts.
    `identifier_hash` is what Chatwoot's identity validation checks; it is computed
    here so the HMAC token never leaves the server. `attributes` is what the agent
    sees next to the conversation (workspace, plan); the page and survey are added
    in the browser, where they are known.
    """
    token = getattr(settings, 'CHATWOOT_WEBSITE_TOKEN', '')
    if not token:
        return {'SUPPORT_CHAT': None}
    user = getattr(request, 'user', None)
    identity = None
    attributes = {}
    if user is not None and user.is_authenticated:
        identifier = str(user.pk)
        identity = {
            'identifier': identifier,
            'email': user.email or '',
            'name': user.get_full_name() or user.get_username(),
        }
        secret = getattr(settings, 'CHATWOOT_HMAC_TOKEN', '')
        if secret:
            identity['identifier_hash'] = hmac.new(
                secret.encode(), identifier.encode(), hashlib.sha256,
            ).hexdigest()
        org = getattr(request, 'active_org', None)
        if org is not None:
            from billing.entitlements import for_organization
            attributes = {'workspace': org.slug, 'plan': for_organization(org).plan}
    # `?support=1` (the help centre's "Still stuck?" link, openspec: help-site) opens
    # the chat on load -- for a signed-in creator only; anonymous visitors are ignored.
    open_on_load = identity is not None and request.GET.get('support') == '1'
    return {
        'SUPPORT_CHAT': {
            'base_url': settings.CHATWOOT_BASE_URL,
            'website_token': token,
            'identity': identity,
            'attributes': attributes,
            'open_on_load': open_on_load,
            'hide_label': str(_('Hide the chat button')),
        },
    }


def help_site(request):
    """Absolute help-centre URLs by registry key (openspec: help-site, #298).

    `HELP_URL.reference_layers` in a template; empty dict when HELP_SITE_URL is unset,
    so `{% if HELP_URL %}` is the switch for every help link at once.
    """
    from .help_links import help_urls
    return {'HELP_URL': help_urls()}


def email_verification(request):
    """The confirm-your-email dialog state (change login-grace-period, #487; the
    standing banner went in change onboarding-friction, #638).

    Lazy, like `whats_new`: only the dialog partial reads it, so no query runs
    on a page that does not render it; a session already known to be confirmed
    (`GracePeriodMiddleware.CONFIRMED_FLAG`) costs nothing either. Empty when
    there is nothing to say.
    """
    from django.utils.functional import SimpleLazyObject

    def build():
        from .email_verification import is_verified
        from .middleware import GracePeriodMiddleware
        user = getattr(request, 'user', None)
        if user is None or not user.is_authenticated:
            return {}
        session = getattr(request, 'session', None)
        if session is not None and session.get(GracePeriodMiddleware.CONFIRMED_FLAG):
            return {}
        path = getattr(request, 'path', '') or ''
        if path.startswith(GracePeriodMiddleware.SKIP_PREFIXES):
            return {}
        if is_verified(user):
            return {}
        return {'email': user.email}

    return {'email_confirmation': SimpleLazyObject(build)}


def marketing_page(request):
    """Language version of the marketing page being rendered (survey/marketing_locales.py).

    `page_lang` / `page_prefix` are set only on a translated version (`views.translated_page`
    and the translated homepages mark the request); `page_alternates` (hreflang) and
    `page_versions` (the navbar switcher) are lazy, so pages that never read them -- the
    editor, respondent pages -- pay nothing.
    """
    from django.utils.functional import SimpleLazyObject

    from . import marketing_locales as ml

    code = getattr(request, 'page_locale', None)

    def _page():
        match = getattr(request, 'resolver_match', None)
        url_name = getattr(request, 'page_url_name', None) or (match.url_name if match else None)
        english = getattr(request, 'page_english_path', None) or request.path
        kwargs = getattr(request, 'page_kwargs', None)
        if kwargs is None:
            kwargs = match.kwargs if match else {}
        return english, url_name, kwargs

    def _alternates():
        return [(lang, f'https://mapsurvey.org{path}') for lang, path in ml.alternates(*_page())]

    def _versions():
        current = code or 'en'
        versions = [(lang, path) for lang, path in ml.alternates(*_page()) if lang != 'x-default']
        if len(versions) < 2:
            return []
        return [{'code': lang, 'path': path, 'label': ml.label(lang), 'short': lang.upper(),
                 'current': lang == current} for lang, path in versions]

    context = {
        'page_alternates': SimpleLazyObject(_alternates),
        'page_versions': SimpleLazyObject(_versions),
    }
    if code:
        context['page_lang'] = code
        if getattr(request, 'page_english_path', '/') != '/':
            context['page_prefix'] = f'/{code}'
    return context


def limit_announcement(request):
    """The free-plan limit announcement (change free-plan-limit-announcement, #819).

    Lazy like `whats_new`: only `editor/editor_base.html` and `base.html` read it, and
    nothing runs until they do. It emits nothing: `limit_announcement_shown` is posted by
    the page when the modal actually opens, so a rendered-but-unseen page (a test client,
    a prefetch) never counts as shown.
    """
    from django.utils.functional import SimpleLazyObject

    def build():
        from . import limit_announcement as la
        from .changelog import RESPONDENT_PREFIXES
        from .models import CreatorPreferences
        empty = {'show': False}
        user = getattr(request, 'user', None)
        if user is None or not user.is_authenticated:
            return empty
        path = getattr(request, 'path', '') or ''
        if any(path.startswith(prefix) for prefix in RESPONDENT_PREFIXES):
            return empty
        org = getattr(request, 'active_org', None)
        if not la.in_audience(org):
            return empty
        prefs = (CreatorPreferences.objects.filter(user=user)
                 .values('limit_announcement_seen_at', 'limit_strip_closed_at').first()) or {}
        open_on_load = prefs.get('limit_announcement_seen_at') is None
        show_strip = prefs.get('limit_strip_closed_at') is None
        if not open_on_load and not show_strip:
            return empty
        over = la.surveys_over_limit(org)
        return {
            'show': True,
            'open_on_load': open_on_load,
            'show_strip': show_strip,
            'limit': la.limit(),
            'starts_on': la.starts_on(),
            'over': over[:la.MODAL_SURVEY_ROWS],
            'over_more': max(0, len(over) - la.MODAL_SURVEY_ROWS),
            'pro_url': la.pro_url(user, org),
            'org_id': org.pk,
        }

    return {'limit_announcement': SimpleLazyObject(build)}
