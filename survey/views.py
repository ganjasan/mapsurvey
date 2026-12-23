import re
import uuid as uuid_mod

from django.shortcuts import render, redirect, get_object_or_404
from django.template.loader import render_to_string
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import models
from django.db.models import Q, Prefetch, Count
from django.http import HttpResponse, HttpResponseForbidden, HttpResponseNotAllowed, HttpResponseBadRequest
from django.utils import translation
from django.utils.translation import override as lang_override
from django.utils.translation import gettext as _
from .models import SurveyHeader, SurveySession, SurveySection, Answer, Question, Story, SurveyCollaborator, SurveyMapLayer, LayerObject, SurveyImportJob
from .tasks import run_survey_import
from .models import FILE_INPUT_TYPES
from .marketing_locales import (
	CONTENT_PAGES, DEFAULT_HOME, HOME_LOCALES, TRANSLATED_PAGES, alternates as page_alternates,
	content_slugs, has_version, home_locale, listed_paths,
)
from . import stories
from .uploads import attach_upload, detach_unreferenced
from .respondent_language import activate_survey_language
from .layers import build_map_layers_metadata, layer_owner, layers_for, section_layer_ids, GEOMETRY_TEXT_FIELDS
from .permissions import (
    org_permission_required, survey_permission_required,
    get_effective_survey_role, get_org_membership, SURVEY_ROLE_RANK,
)
from datetime import datetime
from django import forms
from django.views.generic import UpdateView
from .forms import SurveySectionAnswerForm
from .visibility import respondent_entry_section
from . import product_events as pe
from . import invitations
from .events import (
    emit_event, build_session_start_metadata, store_utm_in_session,
    capture_signup_source, persist_signup_attribution,
)
from .demo import record_demo_open
from .topics import TOPICS
from .seo_landings import (
    SEO_LANDINGS, render_seo_landing, Crumb, HOME,
    build_breadcrumb_jsonld, build_story_collection_jsonld,
	page_crumbs,
)
from django.http import HttpResponseRedirect, HttpResponsePermanentRedirect, Http404
from django.utils import timezone
from django.urls import reverse, resolve, Resolver404
from django.core.serializers import serialize
import geojson
from django.contrib.gis.geos import GEOSGeometry
from survey.question_types import GEO_TYPES, geo_column, SPRAY_HARD_CEILING, SURFACE_RESPONDENT
from survey import budget as budget_rules
from django.contrib.gis.geos.error import GEOSException
import sys
from io import BytesIO
import json
from urllib.parse import urlparse
import math
import logging

from .access_control import check_survey_access, mark_indexing, mark_embeddable
from .redirects import completion_url, continue_url
from .embedding import framed_request, oembed_url, anonymously_openable, snippet_html, clamp_size, public_base_url, DEFAULT_WIDTH, DEFAULT_HEIGHT, MIN_HEIGHT
from .audit import audit
from .trash import trash_survey, restore_survey, purge_survey, purge_expired_surveys
from .services import surveys as svc_surveys
from .services.context import Actor
from . import other_option
from .versioning import resolve_version_scope
from . import export as data_export
import tempfile
from django.http import FileResponse
import hmac
from django.http import JsonResponse
from django.views.defaults import page_not_found
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from .serialization import (
    export_survey_to_zip,
    import_survey_from_zip,
    ImportError as SerializationImportError,
    ExportError,
    EXPORT_MODES,
)
from .abuse import (
    HONEYPOT_FIELD_NAME,
    RegistrationAbuseForm,
    ResendActivationForm,
    check_registration_limit,
    increment_registration_limit,
    log_abuse_event,
)
from .email_verification import is_verified, mark_verified, send_link
from .password_rules import password_checklist_rules
from django_ratelimit.core import is_ratelimited
from django.conf import settings as conf_settings
from django.http import HttpResponse

logger = logging.getLogger(__name__)


def choice_ids(values):
    """Posted choice identifiers, skipping anything that is not one.

    A creator who changes a question's type while respondents hold the page open
    leaves the stored `input_type` and the served widget disagreeing, so the POST
    can carry e.g. pipe-joined GeoJSON under a `choice` question's code. Parsing
    that with a bare `int()` took out 62 respondents' submissions in 26 minutes
    on 2026-08-24. A value nobody can read as a choice is stored as nothing --
    the way an unanswered question is -- never as a failed request.
    """
    ids = []
    for value in values:
        if value == '' or value is None:
            continue
        try:
            ids.append(int(value))
        except (TypeError, ValueError):
            continue
    return ids


class AsyncEmailRegistrationView(
    __import__('django_registration.backends.activation.views', fromlist=['RegistrationView']).RegistrationView
):
    """Override to send activation email as HTML in a background thread."""

    email_html_template = "django_registration/activation_email.html"

    def send_activation_email(self, user):
        import threading
        from django.core.mail import send_mail as _send_mail
        from django.template.loader import render_to_string
        from django.conf import settings as conf_settings

        activation_key = self.get_activation_key(user)
        context = self.get_email_context(activation_key)
        context["user"] = user
        subject = "".join(
            render_to_string(self.email_subject_template, context, self.request).splitlines()
        )
        text_body = render_to_string(self.email_body_template, context, self.request)
        html_body = render_to_string(self.email_html_template, context, self.request)

        threading.Thread(
            target=_send_mail,
            kwargs=dict(
                subject=subject,
                message=text_body,
                from_email=conf_settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                html_message=html_body,
            ),
            daemon=True,
        ).start()


class AbuseProtectedRegistrationView(AsyncEmailRegistrationView):
    """Registration view with two layered abuse defenses.

    Defenses fire in this order on POST:
      1. Honeypot — `website` field must be empty. Filled → silent
         fake-success redirect, no User created, no email sent.
      2. Rate limit — per-IP via django-ratelimit. The *check* runs in
         dispatch(), before form processing; the *counter* is advanced in
         post(), once form validity is known.

    Cloudflare Turnstile was a third step until change login-grace-period
    (#490); it had been off in production and was removed. A new account is
    held back instead: nothing goes live until its address is confirmed.

    The check/increment split is the correction of a shipped defect: the
    counter used to advance on every POST, so three password typos exhausted
    the 3/hour budget and locked a real person out (2026-08-17 — six POSTs,
    three 429s, no account). Validity is exactly the signal that separates a
    confused human from a bot, and it is not known until the form is
    validated. Form-invalid attempts now feed a separate, far looser counter.

    See `survey/abuse.py` for the helpers and openspec/changes/
    add-registration-abuse-defenses/ plus
    openspec/changes/registration-rate-limit-traps-humans/ for the design.
    """

    form_class = RegistrationAbuseForm

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["password_rules"] = password_checklist_rules()
        ctx["invitation"] = self._invitation()
        return ctx

    def get_initial(self):
        initial = super().get_initial()
        invitation = self._invitation()
        if invitation is not None and self.request.method == "GET":
            initial["email"] = invitation.email
        return initial

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        if self._invitation() is not None:
            form.drop_heard_from()
        return form

    def _invitation(self):
        """The parked workspace invitation this registration will accept, if any.

        The landing page parks the token in the session and links here with
        `?invite=<token>` as well (change invite-landing-journey, #512), so a lost
        session or another browser still carries it. The parameter is validated
        and parked on GET; a dead one is ignored and the page is plain
        registration. It takes no part in the honeypot, the rate limiter or the
        attribution capture.
        """
        from . import invitations

        if not hasattr(self, "_invitation_cache"):
            invitation = None
            if self.request.method == "GET":
                invitation = invitations.acceptable(self.request.GET.get("invite"))
                if invitation is not None:
                    invitations.remember(self.request, invitation)
            self._invitation_cache = invitation or invitations.pending(self.request)
        return self._invitation_cache

    def dispatch(self, request, *args, **kwargs):
        # Capture acquisition source when the register page is loaded directly
        # (e.g. an outreach link straight to /register/?utm_source=edu).
        if request.method == "GET":
            capture_signup_source(request)
        # Rate-limit CHECK on POST only — read-only, never advances a counter.
        # Running it here (before form processing) keeps an already-limited IP
        # from costing us a form validation or a Cloudflare round-trip. The
        # increment happens in post(), where validity is known.
        #
        # We call is_ratelimited imperatively rather than using @ratelimit so we
        # can log the AbuseEvent before responding with our own 429 instead of
        # django-ratelimit's default exception.
        #
        # Fail-open on a cache-backend outage lives in the helpers: a blind
        # limiter must not block signups. The honeypot still applies.
        if request.method == "POST":
            for kind in ("valid", "invalid"):
                hit = check_registration_limit(request, kind)
                if hit:
                    retry_after, detail = hit
                    log_abuse_event("ratelimit", request, detail)
                    return self.rate_limited_response(request, retry_after)
            if not conf_settings.REGISTRATION_SPLIT_RATE_LIMIT:
                # Kill switch: count every POST up front, as before this change.
                increment_registration_limit(request, "valid")
        return super().dispatch(request, *args, **kwargs)

    def rate_limited_response(self, request, retry_after):
        """Render the 429 page, keeping the machine-readable contract intact.

        Deliberately does not say which limit was hit, what the thresholds are,
        or how many attempts remain — that would let an attacker map the
        defense. It does link to sign-in and password reset, because a
        meaningful share of the people who hit this are returning users who
        forgot they already have an account.
        """
        resp = render(
            request,
            "registration/rate_limited.html",
            {"retry_after_minutes": max(1, round(retry_after / 60))},
            status=429,
        )
        resp["Retry-After"] = str(retry_after)
        return resp

    def post(self, request, *args, **kwargs):
        from django.urls import reverse

        # 1. Honeypot — checked from raw POST BEFORE form validation so a bot
        # filling the honeypot AND submitting other invalid fields still gets
        # the fake-success redirect (not a form-error 200 that fingerprints
        # the defense).
        if request.POST.get(HONEYPOT_FIELD_NAME, "").strip():
            log_abuse_event("honeypot", request, "filled")
            return redirect(reverse("django_registration_complete"))

        form = self.get_form()

        # 2. Rate-limit counter. Now — and only now — we know which bucket this
        # attempt belongs to. A form-invalid attempt is overwhelmingly a human
        # fighting the password validators, so it feeds the loose counter; a
        # well-formed one feeds the strict counter that actually gates account
        # creation. Under the kill switch dispatch() already counted it.
        if conf_settings.REGISTRATION_SPLIT_RATE_LIMIT:
            increment_registration_limit(
                request, "valid" if form.is_valid() else "invalid"
            )

        if not form.is_valid():
            return self.form_invalid(form)
        return self.form_valid(form)

    def create_inactive_user(self, form):
        """Upstream's hook name; the account it makes is ACTIVE (change login-grace-period).

        It signs in at once and has SIGN_IN_GRACE_HOURS to confirm the address
        (`survey/email_verification.py`); `is_active=False` is kept for bans.
        """
        from .email_verification import start_unverified

        new_user = form.save(commit=False)
        new_user.is_active = True
        new_user.save()
        start_unverified(new_user)
        self.send_activation_email(new_user)
        return new_user

    def register(self, form):
        # Attach the captured acquisition source (fail-open, never blocks the
        # signup), then sign the new account in: the mail is a banner in the
        # editor now, not a wall in front of it.
        from django.contrib.auth import login as auth_login

        # The `user_registered` receiver writes the attribution row and only
        # gets the request, so the self-reported answer rides on it (#810).
        self.request.signup_heard_from = form.heard_from_answer()
        user = super().register(form)
        persist_signup_attribution(user, self.request)
        auth_login(self.request, user, backend=DirectActivationView.AUTH_BACKEND)
        return user

    def get_success_url(self, user=None):
        return conf_settings.LOGIN_REDIRECT_URL


class DirectActivationView(
    __import__('django_registration.backends.activation.views', fromlist=['ActivationView']).ActivationView
):
    """Activation endpoint: GET shows a confirmation page, POST activates.

    GET must stay side-effect-free. Mail-security scanners (Microsoft
    Defender Safe Links — observed in prod on 2026-07-27 with a full Chrome
    UA from Azure IPs) follow emailed links with GET minutes before the
    human clicks. When activation happened on GET, the scanner consumed the
    one inactive->active transition and the human landed on a failure page;
    two users re-registered duplicate accounts that same day. Scanners do
    not submit forms, so the POST carries the activation.

    On successful POST the user is logged in and sent straight to the
    editor. Making them re-enter credentials they typed minutes earlier was
    the measured drop-off point: 24 accounts were active but had never
    logged in. See openspec/changes/activation-confirm-post/design.md.
    """

    AUTH_BACKEND = "survey.backends.EmailOrUsernameBackend"

    def get(self, request, *args, **kwargs):
        """Validate the key and show the confirm button. Never writes."""
        from django.contrib.auth import get_user_model
        from django_registration.backends.activation.forms import ActivationForm
        from django_registration.exceptions import ActivationError

        activation_key = request.GET.get("activation_key")
        if not activation_key:
            return self.activation_failure(ActivationError("Missing activation key."))
        try:
            form = ActivationForm(data={"activation_key": activation_key})
            if not form.is_valid():
                # Expired or tampered signature — no point rendering a
                # confirm button for a dead key.
                return render(
                    request, "django_registration/activation_failed.html", {"form": form}
                )
            # Valid key. cleaned_data holds the decoded username (upstream
            # ActivationForm swaps it in after signature verification).
            User = get_user_model()
            try:
                user = User.objects.get(
                    **{User.USERNAME_FIELD: form.cleaned_data["activation_key"]}
                )
            except User.DoesNotExist:
                return render(request, "django_registration/activation_failed.html", {})
            if not user.is_active:
                # Banned: the link is no way back in.
                return render(request, "django_registration/activation_failed.html", {})
            if is_verified(user):
                return self._already_active_redirect(request)
            return render(
                request,
                "django_registration/activation_confirm.html",
                {"activation_key": activation_key},
            )
        except Exception:
            return render(request, "django_registration/activation_failed.html", {})

    def post(self, request, *args, **kwargs):
        """Perform the activation the confirm form asked for, then sign in."""
        from django_registration.backends.activation.forms import ActivationForm
        from django_registration.exceptions import ActivationError

        try:
            form = ActivationForm(data={
                "activation_key": request.POST.get("activation_key", "")
            })
            if not form.is_valid():
                return render(
                    request, "django_registration/activation_failed.html", {"form": form}
                )
            try:
                activated_user = self.activate(form)
            except ActivationError as error:
                return self._activation_error_response(request, form, error)
            # Sign in only on the genuine inactive -> active transition. That
            # makes the key single-use as a credential: replaying it lands in
            # the already_activated branch, which does NOT sign anyone in.
            if not self._sign_in(request, activated_user):
                return render(request, "django_registration/activation_failed.html", {})
            # django-registration sends user_activated from form_valid(), which
            # this override bypasses by calling activate() directly. Without
            # this line the funnel's creator_activated_account never fired live
            # (found 2026-09-09: zero live events since the view shipped). Sent
            # only after a genuine transition -- the already_activated branch
            # raised above and correctly emits nothing -- and AFTER the sign-in:
            # `login()` flushes the session when another account was signed in,
            # which would lose what the receivers write into it (the workspace
            # an invited address joins, change invite-landing-journey, #512).
            from django_registration import signals as registration_signals
            registration_signals.user_activated.send(
                sender=self.__class__, user=activated_user, request=request,
            )
            return redirect(conf_settings.LOGIN_REDIRECT_URL)
        except Exception:
            return render(request, "django_registration/activation_failed.html", {})

    def get_user(self, username):
        """Upstream's lookup, judged on the CONFIRMED address, not `is_active`.

        Every account is active from registration on (change login-grace-period);
        a repeat is an already-confirmed address, and a banned account is no
        account as far as this link is concerned.
        """
        from django.contrib.auth import get_user_model
        from django_registration.exceptions import ActivationError

        User = get_user_model()
        user = User.objects.filter(**{User.USERNAME_FIELD: username}).first()
        if user is None or not user.is_active:
            raise ActivationError(self.BAD_USERNAME_MESSAGE, code="bad_username")
        if is_verified(user):
            raise ActivationError(self.ALREADY_ACTIVATED_MESSAGE, code="already_activated")
        return user

    def activate(self, form):
        user = self.get_user(form.cleaned_data["activation_key"])
        mark_verified(user)
        return user

    def _already_active_redirect(self, request):
        """Route a benign repeat (scanner-style pre-visit, re-opened link) onward."""
        if request.user.is_authenticated:
            return redirect(conf_settings.LOGIN_REDIRECT_URL)
        return redirect(f"{conf_settings.LOGIN_URL}?activated=1")

    def _activation_error_response(self, request, form, error):
        """Handle ActivationError from activate().

        `already_activated` with a still-valid key is not a real failure: mail
        scanners routinely pre-fetch links, so activation may already have
        happened before the human clicked. Route them onward rather than
        dead-ending on the failure page.

        We deliberately do NOT sign them in here. Auto-login on a replayable
        key would turn the activation link into a bearer token good for the
        whole ACCOUNT_ACTIVATION_DAYS window: anyone who later obtained the
        email (forward, shared inbox, history sync) could sign in as the user.
        Activation itself is safe to auto-login because it can only ever
        succeed once. See design.md Risks.
        """
        if getattr(error, "code", None) == "already_activated":
            return self._already_active_redirect(request)
        return render(
            request,
            "django_registration/activation_failed.html",
            {"form": form, "activation_error": {
                "message": getattr(error, "message", ""),
                "code": getattr(error, "code", ""),
            }},
        )

    def _sign_in(self, request, user):
        """Log the freshly activated `user` in; False for a missing or banned account."""
        from django.contrib.auth import login as auth_login

        if user is None or not user.is_active:
            return False
        # Explicit backend: login() normally reads user.backend, set by
        # authenticate() — which never runs on this path.
        auth_login(request, user, backend=self.AUTH_BACKEND)
        return True

    def activation_failure(self, error):
        return render(self.request, "django_registration/activation_failed.html", {})


class ResendActivationView(AsyncEmailRegistrationView):
    """Re-send an activation email for an account that has not confirmed its address.

    Subclasses the registration view purely to reuse its activation-key
    generation and threaded HTML mail sending — it never registers anyone.

    Every POST ends at the same neutral confirmation page, whatever happened:
    email sent, address unknown, account already active, honeypot filled, or
    rate limit hit. That uniformity is the anti-enumeration property, so keep
    it if you touch this. Mail goes out only for an active, UNCONFIRMED account
    (change login-grace-period), at most RESEND_ACTIVATION_RATE_LIMIT_DAY times
    per address per day across every way a link is sent (`send_link`).

    See openspec/changes/activation-funnel-autologin/design.md (D3).
    """

    form_class = ResendActivationForm
    template_name = "django_registration/resend_activation_form.html"

    def get(self, request, *args, **kwargs):
        return render(request, self.template_name, {"form": ResendActivationForm()})

    def post(self, request, *args, **kwargs):
        from django.contrib.auth import get_user_model

        # 1. Honeypot — read raw, before validation (same rationale as
        # AbuseProtectedRegistrationView.post).
        if request.POST.get(HONEYPOT_FIELD_NAME, "").strip():
            log_abuse_event("honeypot", request, "resend_filled")
            return self._neutral_response(request)

        # 2. Per-IP hourly cap on a single attacker. The per-address daily cap
        # (how much mail one inbox can be made to receive even from rotating
        # IPs) lives in `send_link`, shared with every other way a link goes
        # out. Fail-open on cache errors, as with registration.
        try:
            limited = is_ratelimited(
                request=request, group="resend_activation_hour", fn=None,
                key="survey.abuse.ratelimit_key",
                rate=f"{conf_settings.RESEND_ACTIVATION_RATE_LIMIT_HOUR}/h",
                method="POST", increment=True,
            )
        except Exception:
            limited = False
        if limited:
            log_abuse_event("ratelimit", request, "resend_hour")
            # Neutral, not 429: a 429 here would confirm to an attacker
            # that they found a real throttle worth routing around, and
            # would differ from the response an ordinary user gets.
            return self._neutral_response(request)

        form = ResendActivationForm(data=request.POST)
        if not form.is_valid():
            return self._neutral_response(request)

        email = form.cleaned_data["email"]
        User = get_user_model()
        # Active and unconfirmed only: a banned account gets no link, and a
        # confirmed one needs none. Keys are stateless signed values, so
        # "re-issuing" is signing the username again.
        for user in User.objects.filter(email__iexact=email, is_active=True):
            if not is_verified(user):
                send_link(user, request, source="resend_form")
                break
        return self._neutral_response(request)

    def _neutral_response(self, request):
        return redirect("django_registration_resend_activation_done")


@login_required
@require_POST
def resend_own_confirmation(request):
    """The banner's / publish dialog's "Send the link again" (change login-grace-period).

    For the signed-in creator's own address, so nothing here can enumerate
    anyone. Shares the per-address daily cap with every other send. Answers
    JSON `{sent}` to a script, else returns to where the click came from.
    """
    sent = send_link(request.user, request, source="banner")
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return JsonResponse({"sent": sent})
    if sent:
        messages.success(request, _("We sent a new confirmation link to %(email)s.") % {"email": request.user.email})
    else:
        messages.info(request, _("We have already sent you a link today. Open the newest one, and check the spam folder."))
    from django.utils.http import url_has_allowed_host_and_scheme
    back = request.META.get("HTTP_REFERER") or ""
    if not url_has_allowed_host_and_scheme(back, allowed_hosts={request.get_host()},
                                           require_https=request.is_secure()):
        back = conf_settings.LOGIN_REDIRECT_URL
    return redirect(back)


def resolve_survey(survey_slug):
    """Resolve a survey from a URL slug that may be a UUID or a name.

    Lookup order:
    1. Try parsing as UUID → lookup by SurveyHeader.uuid
       - If it hits an archived version, return the canonical survey instead
    2. Fall back to name → lookup by SurveyHeader.name (canonical only)
    3. If name matches multiple surveys → raise Http404

    Returns SurveyHeader or raises Http404.
    """
    try:
        parsed_uuid = uuid_mod.UUID(str(survey_slug))
        survey = get_object_or_404(SurveyHeader, uuid=parsed_uuid, deleted_at__isnull=True)
        # If this is an archived version, return the canonical instead
        if not survey.is_canonical and survey.canonical_survey_id:
            canonical = survey.canonical_survey
            if canonical.is_trashed:
                raise Http404
            return canonical
        return survey
    except (ValueError, AttributeError):
        pass

    surveys = SurveyHeader.objects.filter(name=survey_slug, is_canonical=True, deleted_at__isnull=True)
    count = surveys.count()
    if count == 1:
        return surveys.first()
    if count > 1:
        raise Http404
    raise Http404

def survey_not_found(request, exception=None):
	"""handler404: give respondent 404s a body, everything else Django's.

	Under `/surveys/` a 404 is usually a person following a link an organizer
	gave them -- a draft that was never published, or a survey since removed.
	Django's default page tells them nothing. This one tells them what to do
	without saying which case applies: a draft, a deleted survey and a UUID that
	names nothing all land here and produce byte-identical responses, so the
	page cannot be used to test whether a survey exists.

	`noindex` is set here too rather than left to the middleware, because
	`resolve_survey` raises before any survey is in hand and the flag would
	otherwise distinguish the draft case from the unknown-UUID one by header.
	"""
	if not request.path.startswith('/surveys/'):
		return page_not_found(request, exception)
	response = render(request, 'survey_unavailable.html', status=404)
	response['X-Robots-Tag'] = 'noindex'
	return response


def publicly_visible_surveys():
	"""Surveys an anonymous visitor may be shown or sent to.

	The landing page and the sitemap are the only two places that make this
	decision, and when they made it separately they diverged: `sitemap_xml`
	filtered on `visibility` alone and so advertised 61 drafts to search
	engines as crawlable URLs, every one of them a hard 404. Both callers go
	through here now; a third one must too.

	`status='published'` rather than the landing page's older
	`exclude(status='draft')`: `closed` and `archived` surveys answer a request
	with "this survey is closed", which is a dead end from a search result and
	was 41 of the 140 entries the sitemap used to carry. Nothing renders them
	on the landing page either -- `landing.html` has no loop over `surveys` at
	all -- so this narrows a set that reaches no template today.
	"""
	return SurveyHeader.objects.filter(
		visibility__in=['demo', 'public'],
		status='published',
		is_canonical=True,
		published_version__isnull=True,
		deleted_at__isnull=True,
	)


def _render_home(request, home_path):
	"""The homepage body shared by `/` and its translated twins (`/de/`, `/ru/`).

	The caller's `lang_override` decides the language; `home_path` keeps the
	navbar brand and in-page anchors on the same language version.
	"""
	capture_signup_source(request)  # first-touch acquisition source for creator signups
	surveys = (
		publicly_visible_surveys()
		.select_related('organization')
		.annotate(session_count=Count('surveysession'))
		.order_by(
			models.Case(
				models.When(visibility='demo', then=0),
				models.When(is_archived=False, then=1),
				default=2,
				output_field=models.IntegerField(),
			)
		)
	)
	stories = Story.in_showcase_order(Story.objects.filter(is_published=True))
	from .vendors import VENDORS
	return render(request, 'landing.html', {
		'surveys': surveys,
		'stories': stories,
		'home_path': home_path,
		'page_lang': translation.get_language(),
		# The market guide card in "Who it's for" counts the same registry as the guide itself.
		'guide_vendor_count': len(VENDORS),
	})


@lang_override('en')
def index(request):
	return _render_home(request, '/')


_LINK_TAG = re.compile(r'<(?:a|form)\b[^>]*>')
_CONTENT_PREFIXES = ('/blog/', '/stories/')
_LINK_ATTR = re.compile(r'\b(href|action)="(/[^"?#]*)([^"]*)"')


def _localize_links(response, code):
	"""Point a translated page's internal links at the same language.

	Templates link with `{% url %}` and know nothing about languages, so the
	rewrite happens once, here: an `<a href>` / `<form action>` whose path has a
	version in `code` (survey/marketing_locales.py) gets the `/<code>` prefix;
	everything else -- the blog, sign-up, the editor -- keeps its English URL.
	Links that carry `hreflang` are the language switcher and stay as written.
	A redirect to a translated page (the demo-request steps) is localised too.
	"""
	paths = set(listed_paths(code)) | {DEFAULT_HOME.path}
	content = {}	# url name -> slugs with a version, read once per response and only if needed

	def has_content_version(path):
		# /blog/<slug>/ and /stories/<slug>/ are German one object at a time.
		try:
			match = resolve(path)
		except Resolver404:
			return False
		if match.url_name not in CONTENT_PAGES:
			return False
		if match.url_name not in content:
			content[match.url_name] = content_slugs(code, match.url_name)
		return match.kwargs.get('slug') in content[match.url_name]
	if response.has_header('Location'):
		location = response['Location']
		if location.startswith('/') and not location.startswith(f'/{code}/'):
			try:
				name = resolve(location.split('?')[0]).url_name
			except Resolver404:
				name = None
			if name in TRANSLATED_PAGES.get(code, ()) or has_content_version(location.split('?')[0]):
				response['Location'] = f'/{code}{location}'
		return response
	if response.status_code != 200 or 'text/html' not in response.get('Content-Type', ''):
		return response

	def attr(m):
		path = m.group(2)
		if path not in paths and not (path.startswith(_CONTENT_PREFIXES) and has_content_version(path)):
			return m.group(0)
		return f'{m.group(1)}="/{code}{path}{m.group(3)}"'

	def tag(m):
		return m.group(0) if 'hreflang=' in m.group(0) else _LINK_ATTR.sub(attr, m.group(0))

	response.content = _LINK_TAG.sub(tag, response.content.decode(response.charset)).encode(response.charset)
	return response


def _translated_home(request, code):
	"""A translated twin of the homepage (changes ru-landing-hreflang #248, german-landing-and-help).

	A URL of its own because crawlers send no Accept-Language and keep no
	cookie. The language comes from the URL alone: `override` resolves against
	the catalog on disk whether or not the code is in LANGUAGES (`ru` is
	deliberately not -- its creator catalog is incomplete).
	LocaleMiddleware writes Content-Language from the language active after the
	view returns -- the request's again once the override exits -- so set it here.
	"""
	request.page_locale = code
	request.page_english_path = DEFAULT_HOME.path
	with lang_override(code), stories.reading_in(code):
		response = _render_home(request, home_locale(code).path)
	response['Content-Language'] = code
	return _localize_links(response, code)


def translated_page(request, code, rest):
	"""`/<code>/<english path>`: a marketing page in another language (survey/marketing_locales.py).

	ONE route for every translated page: the English URL is resolved, its view
	runs under the language, and the links in what it rendered are pointed at
	the same language. A page that has no version in `code` is a 404 -- never
	English under a German URL, which would be a duplicate for search engines.
	"""
	english = '/' + rest
	if not english.endswith('/'):
		return HttpResponsePermanentRedirect(request.path + '/')
	try:
		match = resolve(english)
	except Resolver404:
		raise Http404
	if not has_version(code, match.url_name, match.kwargs):
		raise Http404
	request.page_locale = code
	request.page_url_name = match.url_name
	request.page_english_path = english
	request.page_kwargs = match.kwargs
	with lang_override(code), stories.reading_in(code):
		response = match.func(request, *match.args, **match.kwargs)
		if hasattr(response, 'render') and not response.is_rendered:
			response.render()
	response['Content-Language'] = code
	return _localize_links(response, code)


def index_ru(request):
	return _translated_home(request, 'ru')


def index_de(request):
	return _translated_home(request, 'de')

@org_permission_required('viewer')
def editor(request):
	org = request.active_org
	membership = get_org_membership(request.user, org)
	org_role = membership.role if membership else None

	# The workspace this account has just joined through an invitation (change
	# invite-landing-journey, #512): the mark is read ONCE, and only counts when
	# it names the active workspace. That render shows the "You've joined"
	# banner and stays on the dashboard whatever the survey count -- the
	# invitee asked for the team, not for "How do you want to start?".
	joined_id = invitations.take_joined(request)
	joined_org = org if org is not None and joined_id == org.id else None

	org_has_surveys = SurveyHeader.objects.filter(
		organization=org, is_canonical=True, deleted_at__isnull=True,
	).exists()

	# A creator whose org has no surveys has nothing to do on the dashboard —
	# and 47% of registrations never make it past that empty screen. Send them
	# to the start page (the ways to begin, change first-survey-onboarding)
	# rather than straight into one of them. Viewers are exempt: they cannot
	# create, so the start page would be a dead end for them.
	if (org_role in ('owner', 'admin', 'editor')
			and joined_org is None
			and request.GET.get('dashboard') != '1'
			and not org_has_surveys):
		return redirect(reverse('editor_survey_start') + '?welcome=1')

	if org_role in ('owner', 'admin'):
		# Owner/admin see all surveys in the org
		survey_list = SurveyHeader.objects.filter(organization=org)
	elif org_role == 'editor':
		# Editor sees own surveys + surveys where they are a collaborator
		collaborated_survey_ids = SurveyCollaborator.objects.filter(
			user=request.user,
		).values_list('survey_id', flat=True)
		survey_list = SurveyHeader.objects.filter(
			Q(organization=org) & (
				Q(created_by=request.user) | Q(id__in=collaborated_survey_ids)
			)
		).distinct()
	else:
		# Viewer sees all surveys (read-only)
		survey_list = SurveyHeader.objects.filter(organization=org)

	# Exclude draft copies and archived versions from dashboard
	survey_list = survey_list.filter(is_canonical=True, published_version__isnull=True)

	# Trash section: same scope, trashed only; dashboard itself hides trashed below.
	# The layer/object counts feed the Delete-forever dialog — a creator who
	# uploaded a 4,000-object layer should read that before the last confirmation,
	# not after. One aggregate for the whole list, not a query per row.
	trashed_surveys = list(
		survey_list.filter(deleted_at__isnull=False).annotate(
			layer_count=Count('map_layers', distinct=True),
			layer_object_count=Count('map_layers__items', distinct=True),
		).order_by('-deleted_at')
	)
	survey_list = survey_list.filter(deleted_at__isnull=True)

	# Prefetch archived versions for version-aware download dropdown
	archived_versions_prefetch = Prefetch(
		'versions',
		queryset=SurveyHeader.objects.filter(is_canonical=False).order_by('-version_number'),
		to_attr='prefetched_archived_versions',
	)
	survey_list = survey_list.prefetch_related(archived_versions_prefetch)

	show_archived = request.GET.get('show_archived') == '1'
	if not show_archived:
		survey_list = survey_list.exclude(status='archived')

	# Tags (change data-tags): `?tag=<slug>` narrows the list; every card shows its tags.
	from data.models import Tag
	tag_filter = request.GET.get('tag') or ''
	workspace_tags = list(Tag.objects.filter(organization=org, surveys__isnull=False).distinct().order_by('name')) \
		if org is not None else []
	if tag_filter:
		survey_list = survey_list.filter(tags__slug=tag_filter, tags__organization=org)
	survey_list = survey_list.prefetch_related('tags')

	# The survey's report (`survey.report`) feeds the "Results live" card chip — avoid N+1
	survey_list = survey_list.prefetch_related('reports')

	# Counts span the whole version family: publish_draft() moves sessions onto
	# archived headers, so a per-header Count would collapse to ~0 right after
	# publishing. The card's "responses" is family_completion_counts' total --
	# non-empty, non-deleted sessions (spec responses-empty-sessions).
	survey_list = list(survey_list)

	# Completion KPIs for every card in a fixed number of queries (#362): the
	# same family-wide numbers get_overview() reports, without running the
	# Responses service — and its per-session issue scan — once per survey.
	from .analytics import family_completion_counts
	from .comments import unseen_by_survey
	completion = family_completion_counts(survey_list)
	comment_counts = unseen_by_survey(request.user, survey_list)
	# Which families ask for files decides whether the export dialog offers
	# "Include attached files" for that card — one query, like the counts above.
	family_ids = [s.id for s in survey_list]
	families_with_files = set()
	for header_id, canonical_id in (
			Question.objects
			.filter(input_type__in=FILE_INPUT_TYPES)
			.filter(Q(survey_section__survey_header_id__in=family_ids)
					| Q(survey_section__survey_header__canonical_survey_id__in=family_ids))
			.values_list('survey_section__survey_header_id',
						 'survey_section__survey_header__canonical_survey_id')):
		families_with_files.add(canonical_id or header_id)
	# "Unpublished changes" badge: which surveys have a draft copy — one query.
	with_drafts = set(
		SurveyHeader.objects
		.filter(published_version_id__in=family_ids)
		.values_list('published_version_id', flat=True)
	)
	surveys_with_kpi = []
	for survey in survey_list:
		survey.has_unpublished_changes = survey.id in with_drafts
		survey.has_files = survey.id in families_with_files
		total, completed = completion[survey.id]
		survey.session_count = total
		survey.completed_count = completed
		survey.completion_rate = round(completed / total * 100) if total else 0
		survey.open_comments, survey.unseen_comments = comment_counts.get(survey.id, (0, 0))
		surveys_with_kpi.append(survey)

	import_jobs = import_jobs_for(request.user, org) if org_role in ('owner', 'admin', 'editor') else []
	context = {
		"survey_headers": surveys_with_kpi,
		"workspace_tags": workspace_tags,
		"tag_filter": tag_filter,
		"org_role": org_role,
		"joined_org": joined_org,
		# An editor sees own and collaborated surveys only; in a workspace that
		# HAS surveys an empty list needs to say so, not "create your first one".
		"editor_sees_none": org_role == 'editor' and org_has_surveys and not surveys_with_kpi,
		"show_archived": show_archived,
		"trashed_surveys": trashed_surveys,
		"import_jobs": import_jobs,
		"import_jobs_open": any(j.is_open for j in import_jobs),
		"ogr_available": data_export.OGR_AVAILABLE,
	}
	return render(request, "editor.html", context)


# ISO 639-1 language names in their native form
LANGUAGE_NAMES = {
	'en': 'English',
	'ru': 'Русский',
	'ky': 'Кыргызча',
	'uz': "O'zbekcha",
	'tg': 'Тоҷикӣ',
	'kk': 'Қазақша',
	'de': 'Deutsch',
	'fr': 'Français',
	'es': 'Español',
	'it': 'Italiano',
	'pt': 'Português',
	'zh': '中文',
	'ja': '日本語',
	'ko': '한국어',
	'ar': 'العربية',
	'hi': 'हिन्दी',
	'pl': 'Polski',
	'uk': 'Українська',
	'nl': 'Nederlands',
	'sv': 'Svenska',
	'fi': 'Suomi',
	'no': 'Norsk',
	'da': 'Dansk',
	'cs': 'Čeština',
	'tr': 'Türkçe',
	'he': 'עברית',
	'th': 'ไทย',
	'vi': 'Tiếng Việt',
	'az': 'Azərbaycanca',
	'ka': 'ქართული',
	'hy': 'Հայերեն',
	'mn': 'Монгол',
}


def survey_language_select(request, survey_slug):
	"""Display language selection screen for multilingual surveys."""
	survey = resolve_survey(survey_slug)

	# Capture UTM params on GET (before language choice redirect)
	if request.method == 'GET':
		store_utm_in_session(request)

	access_response = check_survey_access(request, survey)
	if access_response is not None:
		return access_response

	if not survey.is_multilingual():
		# Single-language survey - redirect directly to first section
		return redirect('survey', survey_slug=str(survey.uuid))

	# Same dead end as the entry view (#776): no language leads anywhere.
	has_sections = survey.surveysection_set.exists()
	entry_section = respondent_entry_section(survey) if has_sections else None
	if has_sections and entry_section is None:
		return _no_public_pages(request, survey)

	if request.method == 'POST':
		selected_language = request.POST.get('language')
		if selected_language and selected_language in survey.available_languages:
			# Activate Django i18n language. Deliberately NOT written to a
			# site-wide Django language key: since Django 4.0 the session is not
			# consulted at all (`get_language_from_request` reads URL prefix,
			# LANGUAGE_COOKIE_NAME, then Accept-Language), so the old
			# `session['_language']` write did nothing -- and once a real
			# language cookie exists for creators, a respondent picking a survey
			# language must not reach across and re-language the editor.
			# `session['survey_language']` below is ours and IS read, further down.
			translation.activate(selected_language)

			# Create or update survey session with selected language
			if request.session.get('survey_session_id'):
				del request.session['survey_session_id']

			survey_session = SurveySession(survey=survey, language=selected_language,
			                              opened_by_kind=session_kind_for(request, survey))
			survey_session.save()
			request.session['survey_session_id'] = survey_session.id
			request.session['survey_language'] = selected_language
			emit_event(survey_session, 'session_start', build_session_start_metadata(request))
			record_demo_open(survey_session, request)

			# Redirect to the first section the public link shows
			if entry_section is not None:
				return redirect('section', survey_slug=str(survey.uuid), section_name=entry_section.name)
			return redirect(completion_url(survey, framed=framed_request(request)))

	# Build language list with native names
	languages = []
	for lang_code in survey.available_languages:
		languages.append({
			'code': lang_code,
			'name': LANGUAGE_NAMES.get(lang_code, lang_code)
		})

	context = {
		'survey': survey,
		'languages': languages,
	}
	return render(request, 'survey_language_select.html', context)


def survey_header(request, survey_slug):
	if request.session.get('survey_session_id'):
		del request.session['survey_session_id']
	if request.session.get('survey_language'):
		del request.session['survey_language']
	request.session.pop('utm_params', None)

	survey = resolve_survey(survey_slug)

	# Capture UTM params before redirect (they'd be lost otherwise)
	store_utm_in_session(request)

	access_response = check_survey_access(request, survey)
	if access_response is not None:
		return access_response

	# The first section the public link shows, not the head row: an operators-only
	# head redirected here forever (#776). Asked before the language picker, which
	# would otherwise lead to the same dead end.
	has_sections = survey.surveysection_set.exists()
	entry_section = respondent_entry_section(survey) if has_sections else None
	if has_sections and entry_section is None:
		return _no_public_pages(request, survey)

	# Redirect to language selection for multilingual surveys
	if survey.is_multilingual():
		return redirect('survey_language_select', survey_slug=str(survey.uuid))

	if entry_section is None:
		return HttpResponseRedirect(completion_url(survey, framed=framed_request(request)))
	return redirect('section', survey_slug=str(survey.uuid), section_name=entry_section.name)


def _no_public_pages(request, survey):
	"""Every section is hidden on the public link (change audience-entry-loop).

	A calm 200 instead of a redirect, and no session: the respondent has nothing
	to answer. A collaborator is told why, because the editor is the only place
	it can be fixed."""
	request.survey_noindex = True
	is_collaborator = bool(
		request.user.is_authenticated and get_effective_survey_role(request.user, survey)
	)
	return render(request, 'survey_no_public_pages.html', {
		'survey': survey,
		'is_collaborator': is_collaborator,
	})


def _session_visibility(session_survey, survey_session_id, surface=SURFACE_RESPONDENT):
	"""Visibility map for a session's current stored answers."""
	from .visibility import compute_visibility, answers_by_code_for_session
	session = SurveySession.objects.filter(pk=survey_session_id).first()
	answers = answers_by_code_for_session(session) if session else {}
	return compute_visibility(session_survey, answers, surface=surface)


def _visible_chain_position(vmap, section):
	"""(section_current, section_total) over the visible chain; None if hidden."""
	chain_ids = [s.id for s in vmap.visible_sections]
	if section.id not in chain_ids:
		return None, len(chain_ids)
	return chain_ids.index(section.id) + 1, len(chain_ids)


def geo_answer_features(question, q_answers):
	"""A geo question's stored answers as the GeoJSON features the map restores
	(`existing_geo_answers`): geometry plus the sub-answers as `{code: [values]}`.
	Also what the paper check's map page lists as rows (change paper-photo-entry)."""
	features = []
	for answer in q_answers:
		geometry = answer.geometry
		if geometry is None:
			continue
		feature = {
			'type': 'Feature',
			'geometry': json.loads(geometry.geojson),
			'properties': {'question_id': question.code},
		}
		child_answers = Answer.objects.filter(parent_answer_id=answer).select_related('question')
		for child in child_answers:
			sub_q = child.question
			if child.upload_id:
				# The token round-trips: the popup widget resolves it
				# back to the uploaded state on revisit.
				feature['properties'][sub_q.code] = [str(child.upload_id)]
			elif sub_q.input_type in ('choice', 'multichoice', 'rating', 'thumbs', 'ranking'):
				# By type, not by which columns are set: a choice answer with a
				# write-in carries both codes and text (spec other-option-write-in).
				if child.selected_choices:
					feature['properties'][sub_q.code] = [str(c) for c in child.selected_choices]
				_other = child.other_text()
				if _other is not None:
					feature['properties'][other_option.field_name(sub_q.code)] = [_other]
			elif child.text is not None:
				feature['properties'][sub_q.code] = [child.text]
			elif child.numeric is not None:
				feature['properties'][sub_q.code] = [str(child.numeric)]
		features.append(feature)
	return features


def _build_section_context(request, survey, session_survey, section, selected_language, section_current, section_total, vmap=None, session_id=None, entry=False, prefill=None, questions_filter=None):
	"""Build template context for a survey section (used by both GET and POST→next).

	``session_id`` defaults to the respondent cookie's; the operator entry form
	passes its own (it never touches the cookie) together with ``entry=True`` and
	a map computed for the operator surface (change operator-entry).

	``prefill`` (change paper-photo-entry) is a dict in the shape of ``initial``
	below — what a photographed sheet was read as — used for every question that
	has no Answer row yet; a saved section's rows always win. ``questions_filter``
	(same change) keeps only the named codes: the review of a photographed page
	shows the questions printed on THAT page, whatever else the section holds."""
	from .visibility import popup_rules_for_client, client_rule
	if session_id is None:
		session_id = request.session['survey_session_id']
	if vmap is None:
		vmap = _session_visibility(session_survey, session_id)
	surface = vmap.surface

	# Questions conditioned on a controller in THIS section stay in the DOM (the
	# client shows/hides them live); questions hidden by anything else — an
	# earlier section's answer, a hidden controller — are excluded server-side
	# and materialise on the next render if answers change (design D5).
	#
	# Groups (change question-groups): a member is kept when each thing hiding it —
	# its group's rule, its own rule — is either satisfied or a same-section rule
	# the client toggles. Rule keys are inserted group first, then members, the
	# order conditional_visibility.js applies them in.
	from .groups import groups_for
	from .visibility import group_rule_key, walk
	all_questions = list(section.questions())
	same_section_codes = {q.code for q in all_questions}
	client_rules = {}
	questions = []
	group_ok = {}

	def _client_side(rule, key):
		return bool(rule) and rule.get('question_code') in same_section_codes and key not in vmap.broken

	for kind, item in walk(all_questions, groups_for(section)):
		rule = item.visibility_rule if isinstance(item.visibility_rule, dict) else None
		if (kind, item.id) in vmap.audience_hidden:
			# Not for this surface (spec question-audience): never in the DOM,
			# not even for a client rule to reveal.
			if kind == 'group':
				group_ok[item.id] = False
			continue
		if kind == 'group':
			if _client_side(rule, ('group', item.id)):
				client_rules[group_rule_key(item)] = client_rule(rule)
				group_ok[item.id] = True
			else:
				group_ok[item.id] = vmap.is_group_visible(item.id)
			continue
		q = item
		if q.group_id and not group_ok.get(q.group_id, True):
			continue
		if _client_side(rule, ('question', q.id)):
			client_rules[q.code] = client_rule(rule)
			questions.append(q)
		elif vmap.question_own.get(q.id, vmap.is_question_visible(q.id)):
			questions.append(q)
	if questions_filter is not None:
		questions = [q for q in questions if q.code in questions_filter]

	# Query existing answers for this session and section
	existing_answers = Answer.objects.filter(
		survey_session_id=session_id,
		question__in=questions,
		parent_answer_id__isnull=True,
	).select_related('question')

	# Build initial dict for scalar fields and geo GeoJSON for geo fields
	initial = {}
	existing_geo_answers = {}
	answers_by_question = {}
	for answer in existing_answers:
		q = answer.question
		answers_by_question.setdefault(q.code, []).append(answer)

	for question in questions:
		q_answers = answers_by_question.get(question.code, [])
		if not q_answers:
			continue

		if question.input_type in GEO_TYPES:
			features = geo_answer_features(question, q_answers)
			if features:
				existing_geo_answers[question.code] = features
		else:
			answer = q_answers[0]
			if question.input_type in ('text', 'text_line', 'datetime'):
				if answer.text is not None:
					initial[question.code] = answer.text
			elif question.input_type == 'number':
				if answer.numeric is not None:
					initial[question.code] = answer.numeric
			elif question.input_type in ('choice', 'rating', 'thumbs'):
				if answer.selected_choices:
					initial[question.code] = str(answer.selected_choices[0])
					_other = answer.other_text()
					if _other is not None:
						initial[other_option.field_name(question.code)] = _other
				elif answer.numeric is not None:
					initial[question.code] = str(int(answer.numeric))
			elif question.input_type == 'multichoice':
				if answer.selected_choices:
					initial[question.code] = [str(c) for c in answer.selected_choices]
					_other = answer.other_text()
					if _other is not None:
						initial[other_option.field_name(question.code)] = _other
			elif question.input_type == 'ranking':
				# Order matters here, unlike multichoice: this list is the answer.
				if answer.selected_choices:
					initial[question.code] = [str(c) for c in answer.selected_choices]
			elif question.input_type == 'budget':
				# The widget reads {item code: amount} back (change budget-question).
				if answer.allocation:
					initial[question.code] = dict((answer.allocation or {}).get('items') or {})
			elif question.input_type in FILE_INPUT_TYPES:
				# All tokens for the question; the widget resolves each to the
				# uploaded state (thumbnail + signed link) at render time.
				tokens = [str(x.upload_id) for x in q_answers if x.upload_id]
				if tokens:
					initial[question.code] = tokens
			elif question.input_type == 'range':
				if answer.numeric is not None:
					# The slider takes an int; the choice-based styles are radios
					# and need the string form to match one of their choices.
					# Same stored value either way — only the shape differs.
					resolved_style = SurveySectionAnswerForm.resolve_display_style(
						question, section.survey_header.get_default_rating_display_style()
					)
					if resolved_style in SurveySectionAnswerForm.CHOICE_BASED_STYLES:
						initial[question.code] = str(int(answer.numeric))
					else:
						initial[question.code] = int(answer.numeric)

	if prefill:
		# Only questions without a stored answer; the write-in companion follows its question.
		geo_codes = {q.code for q in questions if q.input_type in GEO_TYPES}
		for key, value in prefill.items():
			code = other_option.base_code(key)
			if code in answers_by_question:
				continue
			if code in geo_codes:
				# Marks read off a photographed map (change paper-photo-entry, item 4):
				# features in the shape the map restores, never a form field.
				if isinstance(value, list) and value:
					existing_geo_answers.setdefault(code, value)
				continue
			initial.setdefault(key, value)

	form = SurveySectionAnswerForm(initial=initial, section=section, question=None, survey_session_id=session_id, language=selected_language, questions_override=questions, surface=surface)

	# Popup forms render through the section's own card partial, never as_p(): as_p() dropped
	# the creator's hint and the rating styles (#320).
	subquestions_forms = {}
	popup_rules = {}
	for question in questions:
		subquestion_form = SurveySectionAnswerForm(initial={}, section=section, question=question, survey_session_id=session_id, language=selected_language, surface=surface)
		subquestions_forms[question.code] = render_to_string('partials/question_fields.html', {'form': subquestion_form})
		# Pop-up rules (spec conditional-visibility, sub-questions): every
		# sub-question stays in the pop-up HTML; the client toggles them per
		# feature and the POST discards what is hidden anyway.
		popup_rules.update(popup_rules_for_client(question))

	# Answers about layer objects (spec object-answers): {question_code: {object_key:
	# {sub_code: [values]}}} — the popup prefill and the answered ✓ on revisit.
	existing_object_answers = _existing_object_answers(questions, session_id)

	section_title = section.get_translated_title(selected_language)
	section_subheading = section.get_translated_subheading(selected_language)

	return {
		'form': form,
		'subquestions_forms': subquestions_forms,
		'existing_geo_answers': existing_geo_answers,
		'existing_object_answers': existing_object_answers,
		'survey': survey,
		'section': section,
		'section_title': section_title,
		'section_subheading': section_subheading,
		'selected_language': selected_language,
		'section_current': section_current,
		'section_total': section_total,
		# Layers on this section's map = the placements covering it (spec map-layer-placement).
		# The shell loads every layer of the survey once; this list says which ones this
		# section shows, and the panel's "On this map" legend lists them.
		'visible_layers_json': json.dumps(visible_ids := section_layer_ids(section)),
		'on_this_map': _on_this_map(section.survey_header, visible_ids, section),
		'visibility_rules_json': json.dumps(client_rules),
		'popup_visibility_rules_json': json.dumps(popup_rules),
		'entry': entry,
	}


def _on_this_map(survey, layer_ids, section=None):
	"""The panel's "On this map" legend (spec map-layer-placement "The map's legend comes from
	placements"): the section's placed layers in stacking order, each with the name, colour and
	legend rows the map draws with — from the same metadata builder, so a private field never
	becomes a legend label. A layer that a Map-only Objects question of `section` already lists
	as its own legend row is left out, so one layer is one row."""
	if not layer_ids:
		return []
	own_rows = _layers_with_question_legend_row(section) if section is not None else set()
	metas = {m['id']: m for m in build_map_layers_metadata(survey)}
	return [metas[pk] for pk in layer_ids if pk in metas and pk not in own_rows]


def _layers_with_question_legend_row(section):
	"""Layers a Map-only (`panel_mode='legend'`) Objects question of this section draws a legend
	row for: its name, count, answered counter and a switch wired to the layer
	(layer_objects.html). Questions that only show (no sub-question) are hidden and draw nothing,
	so `section.questions()` already leaves them out. A question under a visibility rule, its
	own or its group's, keeps the placement row too: when the rule hides it, the layer would
	otherwise have no row at all."""
	return set(section.questions().filter(
		input_type='layer_objects', panel_mode='legend', layer__isnull=False,
		visibility_rule__isnull=True,
	).filter(Q(group__isnull=True) | Q(group__visibility_rule__isnull=True)).values_list('layer_id', flat=True))


# Moved to survey/layers.py (shared with the Responses tab); kept under the old
# name so the respondent shell's call site does not change.
_build_map_layers_metadata = build_map_layers_metadata



def _spray_cloud(geometry, max_dots=None):
	"""Normalise a posted spray cloud (spec spraycan-question): a MultiPoint (a
	lone Point is accepted as a one-dot cloud) whose coordinates are finite WGS
	84 pairs, snapped to a one-metre grid with duplicates dropped
	(survey/spray.py), truncated to the creator's `max_dots` when set, else to
	SPRAY_HARD_CEILING (abuse backstop, not a product limit). Returns None when
	the chunk is not a usable cloud — the caller skips it, exactly as it skips
	an unreadable polygon chunk, so nothing is stored.
	"""
	from survey import spray
	limit = max_dots if isinstance(max_dots, int) and max_dots > 0 else SPRAY_HARD_CEILING
	if geometry.geom_type == 'Point':
		coords = [geometry.coords]
	elif geometry.geom_type == 'MultiPoint':
		coords = list(geometry.coords)
	else:
		return None
	dots = spray.normalize_dots(coords, limit)
	if not dots:
		return None
	return spray.cloud_from_dots(dots)


def _add_shell_context(ctx, survey, section):
	"""Initial map state and layers of the full respondent page (the respondent
	section view and the operator entry form share it)."""
	# Full page render — add initial map state for the shell
	head_section = section
	# Walk back to head for initial map state
	while head_section.prev_section:
		head_section = head_section.prev_section

	# Survey-level defaults take priority, then head section, then Berlin fallback
	if survey.start_map_postion:
		ctx['initial_map_lat'] = survey.start_map_postion.y
		ctx['initial_map_lng'] = survey.start_map_postion.x
	elif head_section.start_map_postion:
		ctx['initial_map_lat'] = head_section.start_map_postion.y
		ctx['initial_map_lng'] = head_section.start_map_postion.x
	else:
		ctx['initial_map_lat'] = 52.52
		ctx['initial_map_lng'] = 13.405

	if survey.start_map_zoom is not None:
		ctx['initial_map_zoom'] = survey.start_map_zoom
	elif head_section.start_map_zoom is not None:
		ctx['initial_map_zoom'] = head_section.start_map_zoom
	else:
		ctx['initial_map_zoom'] = 12

	ctx['initial_use_geolocation'] = survey.use_geolocation
	ctx['map_layers'] = _build_map_layers_metadata(survey)
	return ctx


def study_area_meta(section, language=None):
	"""What the respondent map needs about a section's effective study area (changes
	map-layers-study-area, section-study-area): the gated outline URL, fog, the refusal rule and
	its message in the page language, and the bounds to open on. None when the section uses no
	area (its choice, a survey without one, a mapless section) or layers are switched off. The
	section partial carries it (`#section-data[data-study-area]`), so every render of a section —
	respondent, operator entry, Live preview — has the area it will enforce."""
	from django.conf import settings as django_settings
	from django.urls import reverse
	if not django_settings.MAP_REFERENCE_LAYERS:
		return None
	from .services import study_area as svc_area
	kind, area = svc_area.effective(section)
	if area is None:
		return None
	survey = section.survey_header
	language = language or translation.get_language()
	primary = (survey.available_languages or ['en'])[0]
	url = reverse('survey_study_area_geojson', kwargs={'survey_slug': str(survey.uuid)})
	# `v` changes with the outline, so the page notices a new area and the cache never serves an old one.
	version = int(area.updated_at.timestamp())
	url += f'?section={section.pk}&v={version}' if kind == svc_area.KIND_OWN else f'?v={version}'
	return {
		'url': url,
		'fog': area.fog,
		'refuse_outside': area.refuse_outside,
		'message': svc_area.message_for(area, language, [primary]) if area.refuse_outside else '',
		'bounds': list(area.geometry.extent),
	}


def number_value(question, raw):
	"""A posted number as a float, or None when it is not a number or falls outside a
	number question's Min / Max (spec number-question-bounds)."""
	try:
		value = float(str(raw).strip())
	except (TypeError, ValueError):
		return None
	if value != value or value in (float('inf'), float('-inf')):
		return None
	if question.input_type == 'number':
		vs = question.validation_settings or {}
		low, high = vs.get('min_value'), vs.get('max_value')
		if isinstance(low, (int, float)) and not isinstance(low, bool) and value < low:
			return None
		if isinstance(high, (int, float)) and not isinstance(high, bool) and value > high:
			return None
	return value


def save_section_answers(post, survey_session, session_survey, section, surface=SURFACE_RESPONDENT, only_questions=None):
	"""Store one section POST on ``survey_session`` and return the final visibility map.

	The ONE answer writer for a section, shared by the respondent page and the
	operator entry form (change operator-entry, D2): visibility under the submitted
	state, replace the section's answers by type, purge abandoned branches, replace
	object answers. Events, the shared-map sync and navigation are the caller's —
	an operator session gets none of the first two.

	``only_questions`` (change paper-photo-entry): a set of codes — the review of a
	photographed page posts the questions printed on that page, and a section that
	spans two pages must keep the other page's answers. Only the named questions are
	replaced; everything else in the section is left as stored.
	"""
	section_questions = section.questions()
	if only_questions is not None:
		section_questions = [q for q in section_questions if q.code in only_questions]

	# Visibility under the SUBMITTED state: stored answers overlaid with the
	# controller values in this POST. A value posted for a question hidden
	# under this state (stale DOM, back-navigation, tampering) is discarded
	# below — the server never trusts the client's idea of what was visible.
	from .visibility import compute_visibility, answers_by_code_for_session, CONTROLLER_TYPES
	submitted_answers = answers_by_code_for_session(survey_session)
	for q in section_questions:
		if q.input_type in CONTROLLER_TYPES:
			# `choice_ids`, not a bare `int()`: a controller whose posted value
			# cannot be read as a choice contributes nothing to visibility
			# rather than 500ing the submission. See its docstring.
			posted = choice_ids(post.getlist(q.code))
			if posted:
				submitted_answers[q.code] = posted
			else:
				submitted_answers.pop(q.code, None)
	vmap_post = compute_visibility(session_survey, submitted_answers, surface=surface)

	# Delete existing answers for this session and section before saving new ones
	section_question_ids = [q.id for q in section_questions]
	Answer.objects.filter(
		survey_session=survey_session,
		question_id__in=section_question_ids,
		parent_answer_id__isnull=True,
	).delete()

	# Map answers outside the study area (change map-layers-study-area): refused here as well as in
	# the browser when the creator switched the rule on; None when nothing is refused.
	from .study_area_guard import for_section as study_area_guard
	area_guard = study_area_guard(section)

	for question in section_questions:
		if not vmap_post.is_question_visible(question.id):
			continue
		result = post.getlist(question.code)
		# An unanswered control still posts its name with an empty value —
		# the dropdown's placeholder option is the case that surfaced this.
		# Without the filter a blank ride-along becomes a stored answer.
		# Whitespace-only counts as blank too: "   " used to become a
		# top-level answer and made an abandoned session look answered
		# (spec responses-empty-sessions).
		result = [v for v in result if v.strip() != '']

		if (result != []):
			# Storage dispatches on input_type ONLY. It used to branch on
			# whether `choices` was non-empty first, so a stale choices list
			# left over from a type switch routed a point question's GeoJSON
			# into int() — an unhandled 500 on every submit of the section.
			if question.input_type in GEO_TYPES:
				geostr_list = [g for g in result[0].split('|') if g != '']
				is_spray = question.input_type == 'spraycan'
				# The UI enforces max_features; this clamp only keeps a
				# tampered or scripted POST within bounds. The section
				# POST has no error-render path (required is client-side
				# too), so excess features are discarded, not rejected.
				max_features = (question.validation_settings or {}).get('max_features')
				if is_spray:
					# One cloud per respondent (spec spraycan-question).
					geostr_list = geostr_list[:1]
				elif isinstance(max_features, int) and max_features > 0:
					geostr_list = geostr_list[:max_features]
				for geostr in geostr_list:
					if geostr != '':
						answer = Answer(survey_session=survey_session, question=question)

						# A chunk that is not a GeoJSON Feature skips itself, never
						# the section: the POST has no error-render path, so a raise
						# here cost one respondent 42 consecutive 500s (2026-09-07).
						# Narrow catch — a database error in save() must still surface.
						try:
							gj = geojson.loads(geostr)
							geometry = geojson.dumps(gj['geometry'])
							resultToSave = GEOSGeometry(geometry)
						except (ValueError, KeyError, TypeError, GEOSException):
							logger.warning(
								"Skipping unreadable geometry chunk for %s: %r",
								question.code, geostr[:40])
							continue

						if is_spray:
							resultToSave = _spray_cloud(
								resultToSave, (question.validation_settings or {}).get('max_dots'))
							if resultToSave is None:
								logger.warning(
									"Skipping unusable spray cloud for %s", question.code)
								continue
							if area_guard is not None:
								resultToSave = area_guard.clip_cloud(resultToSave)
								if resultToSave is None:
									continue
						elif area_guard is not None and not area_guard.accepts(resultToSave):
							area_guard.refuse(question.code)
							continue
						setattr(answer, geo_column(question.input_type), resultToSave)

						answer.save()

						#сохранить properties как ответы наследники
						properties = gj['properties'];
						# Pop-up rules are decided per feature from ITS choice
						# sub-answers (spec conditional-visibility, sub-questions):
						# a value posted for a hidden follow-up is dropped here,
						# never stored — the client's disabled inputs are not trusted.
						popup_vis = _popup_visibility_for(question, properties, surface=surface)
						for key, value in properties.items():
							if key != 'question_id' and not other_option.is_other_field(key):
								sub_question = Question.objects.get(Q(survey_section=section) & Q(code=key))
								if not popup_vis.is_question_visible(sub_question.id):
									continue
								sub_answer = Answer(survey_session=survey_session, question=sub_question, parent_answer_id = answer)
								first = value[0] if value else None
								if sub_question.input_type in ('text', 'text_line', 'datetime'):
									if first:
										sub_answer.text = first
								elif sub_question.input_type in ('number', 'range'):
									if first:
										sub_answer.numeric = number_value(sub_question, first)
								elif sub_question.input_type in ('choice', 'multichoice', 'rating', 'thumbs'):
									sub_answer.selected_choices = [int(v) for v in value if v]
									_raw = properties.get(other_option.field_name(key)) or []
									_text = other_option.other_text(sub_question, sub_answer.selected_choices, _raw[0] if _raw else '')
									if _text is not None:
										sub_answer.text = _text
								elif sub_question.input_type in FILE_INPUT_TYPES:
									# The popup carries async-upload tokens as ordinary
									# property values — one per file. Each becomes its
									# own child Answer; foreign or stale tokens skip
									# their answer, never the feature.
									from .uploads import max_files_for as _mff
									for token in [v for v in value if v][:_mff(sub_question)]:
										upload = attach_upload(survey_session, sub_question, token)
										if upload is None:
											continue
										extra = Answer(survey_session=survey_session,
										               question=sub_question,
										               parent_answer_id=answer,
										               upload=upload)
										extra.save()
									continue
								sub_answer.save()

			elif question.input_type in ('text', 'text_line', 'datetime'):
				# datetime keeps its raw datetime-local string; that is the
				# form prepopulation and analytics read back from `text`.
				answer = Answer(survey_session=survey_session, question=question)
				answer.text = result[0].strip()
				answer.save()

			elif question.input_type in ('number', 'range'):
				# A value outside a number question's Min / Max never reaches the
				# database (spec number-question-bounds): the input refuses it, so
				# only a tampered or scripted POST gets here — stored as nothing.
				value = number_value(question, result[0])
				if value is not None:
					answer = Answer(survey_session=survey_session, question=question)
					answer.numeric = value
					answer.save()

			elif question.input_type == 'ranking':
				# The submitted order is the DOM order of the widget's hidden
				# inputs. Store it only when it is a permutation of the
				# question's items: every item exactly once, nothing else.
				# An invalid ranking cannot be produced by the widget, so it
				# is tampering or a bug — stored as nothing, the way an
				# unanswered question is, rather than as a half-order.
				submitted = [r for r in result if r != '']
				defined = [str(c["code"]) for c in (question.choices or [])]
				if sorted(submitted) == sorted(defined) and defined:
					answer = Answer(survey_session=survey_session, question=question)
					answer.selected_choices = [int(r) for r in submitted]
					answer.save()

			elif question.input_type in ('choice', 'multichoice', 'rating', 'thumbs'):
				# Same tolerance as the visibility pre-pass above: a value the
				# stored type cannot read is dropped, not raised on.
				selected = choice_ids(result)
				if selected:
					answer = Answer(survey_session=survey_session, question=question)
					answer.selected_choices = selected
					_text = other_option.other_text(question, selected, post.get(other_option.field_name(question.code)))
					if _text is not None:
						answer.text = _text
					answer.save()

			elif question.input_type in FILE_INPUT_TYPES:
				# The form posts async-upload tokens, never bytes — one
				# hidden input per file, several files per question. Tokens
				# that are not this session's for this question are skipped;
				# the creator's per-question cap clamps the rest, like
				# max_features does for geo.
				from .uploads import max_files_for
				for token in result[:max_files_for(question)]:
					upload = attach_upload(survey_session, question, token)
					if upload is not None:
						answer = Answer(survey_session=survey_session, question=question)
						answer.upload = upload
						answer.save()

			# html/image collect nothing; any other type stores nothing.

		if question.input_type == 'budget':
			# Split posts one amount input per item (`<code>__<item>`), so
			# `result` is empty for it; Projects posts ticked codes under the
			# question's own name. One parser judges both (survey/budget.py).
			allocation = budget_rules.parse_submission(question, post)
			if allocation is not None:
				Answer.objects.create(survey_session=survey_session, question=question, allocation=allocation)

	# A replaced or dropped file: its upload no longer has an Answer after the
	# rewrite above, so it goes back to attached=False for orphan reclamation.
	# Budget groups (change budget-question): the marks of a group's priced geo
	# questions are admitted in stored order until the group's budget is spent;
	# the rest are dropped — the widget never posts them, so only a tampered
	# POST reaches this.
	_enforce_group_budgets(survey_session, section, section_questions, vmap_post)

	detach_unreferenced(survey_session, section_question_ids)

	# Abandoned-branch cleanup: with the new answers stored, purge answers to
	# questions now hidden anywhere in the survey (changing "Area 7" to
	# "Area 4" removes what was collected inside the Area 7 section). Geo
	# parents cascade to their sub-answers.
	vmap_final = compute_visibility(session_survey, answers_by_code_for_session(survey_session), surface=surface)
	hidden_question_ids = [qid for qid, visible in vmap_final.question_visible.items() if not visible]
	if hidden_question_ids:
		Answer.objects.filter(
			survey_session=survey_session,
			question_id__in=hidden_question_ids,
			parent_answer_id__isnull=True,
		).delete()


	# Answers about layer objects (spec object-answers). They live on the
	# sub-questions of an Objects-on-the-map question, keyed by the object,
	# so the top-level delete above never touched them: replace them here,
	# per visible block, from the `obj__<key>__<code>` fields.
	for question in section_questions:
		if question.input_type != 'layer_objects':
			continue
		Answer.objects.filter(
			survey_session=survey_session,
			question__parent_question_id=question,
			layer_object__isnull=False,
		).delete()
		if not vmap_post.is_question_visible(question.id) or not question.layer_id:
			continue
		_save_object_answers(post, survey_session, question, surface=surface)
	# Required questions unanswered (change responses-required-unanswered): every
	# answer surface writes through here, forward and Back, so the stored state
	# follows every section submit.
	from . import required_state
	required_state.refresh(survey_session, vmap=vmap_final)
	if area_guard is not None:
		area_guard.finish(section.survey_header)
	return vmap_final


def _enforce_group_budgets(survey_session, section, section_questions, vmap):
	from .groups import groups_for
	posted = {q.id for q in section_questions}
	for group in groups_for(section):
		if not group.budget or not vmap.is_group_visible(group.id):
			continue
		spend = budget_rules.GroupSpend(group)
		members = [q for q in group.members() if q.input_type in GEO_TYPES and q.id in posted]
		if not members:
			continue
		rows = (Answer.objects
		        .filter(survey_session=survey_session, question__in=members, parent_answer_id__isnull=True)
		        .order_by('id'))
		for answer in rows:
			if not spend.admit(answer.question_id, answer.geometry):
				answer.delete()


def survey_section(request, survey_slug, section_name):

	survey = resolve_survey(survey_slug)

	access_response = check_survey_access(request, survey)
	if access_response is not None:
		return access_response

	# `session['survey_language']` is one site-wide value: a pick made for
	# another survey survives a direct section link (only the entry view clears
	# it), and an Arabic-only survey then rendered in English, left-to-right
	# (#865). It counts only when this survey offers it; surveys that name no
	# languages keep honouring it, as before.
	selected_language = request.session.get('survey_language')
	offered = survey.available_languages or []
	if offered and selected_language not in offered:
		selected_language = None

	# For multilingual surveys, redirect to language selection if no language chosen
	if survey.is_multilingual() and not selected_language:
		return redirect('survey_language_select', survey_slug=str(survey.uuid))

	# A single-language survey never shows the language picker, so default to
	# its one language (otherwise content would fall back).
	if not selected_language and survey.available_languages:
		selected_language = survey.available_languages[0]
		request.session['survey_language'] = selected_language

	# Activate Django i18n so {% trans %} renders in the selected language
	if selected_language:
		translation.activate(selected_language)

	# The session cookie is one site-wide value, so it may name a session from a
	# *different* survey (respondent moved between surveys via direct section
	# links — the entry view that clears it is easy to bypass), a session the
	# creator soft-deleted, or a hard-deleted row. Honour it only when the
	# session is usable for this survey; anything else falls back to the
	# first-visit path. Trusting it blindly made the section lookup below raise
	# an unhandled DoesNotExist — a 500 on a respondent URL.
	survey_session = None
	cookie_session_id = request.session.get('survey_session_id')
	if cookie_session_id:
		candidate = SurveySession.objects.select_related('survey').filter(pk=cookie_session_id).first()
		if candidate is not None and not candidate.is_deleted and (
			candidate.survey_id == survey.id
			or candidate.survey.canonical_survey_id == survey.id
		):
			survey_session = candidate
	if survey_session is None:
		survey_session = SurveySession(survey=survey, language=selected_language,
		                              opened_by_kind=session_kind_for(request, survey))
		survey_session.save()
		request.session['survey_session_id'] = survey_session.id
		emit_event(survey_session, 'session_start', build_session_start_metadata(request))
		record_demo_open(survey_session, request)

	# Version routing: use the session's survey for section lookup
	# (may be an archived version if respondent started before a new version was published)
	session_survey = survey_session.survey

	section = SurveySection.objects.filter(survey_header=session_survey, name=section_name).first()
	if section is None:
		# A stale or hand-edited link — the session is already scoped to this
		# survey, so the name simply doesn't exist here. Restart at the entry
		# point (which resolves the real head section) instead of a 500.
		request.session.pop('survey_session_id', None)
		return redirect('survey', survey_slug=str(survey.uuid))

	# Visibility for this session's stored answers; progress counts the visible
	# chain only (kill switch off → the chain is the full linked list).
	vmap = _session_visibility(session_survey, survey_session.id)

	# A hidden section must not render, even by direct URL — same exit as an
	# unknown section name, but the session survives (only the URL was wrong).
	if request.method != 'POST' and not vmap.is_section_visible(section.id):
		return redirect('survey', survey_slug=str(survey.uuid))

	section_current, section_total = _visible_chain_position(vmap, section)
	if section_current is None:
		# POST to a hidden section (stale tab): treat like the direct-URL case.
		return redirect('survey', survey_slug=str(survey.uuid))

	if request.method == 'POST':
		form = SurveySectionAnswerForm(initial=request.POST, section=section, question=None, survey_session_id=request.session['survey_session_id'], language=selected_language)

		survey_session = SurveySession.objects.get(pk=request.session['survey_session_id'])
		section_questions = section.questions()
		vmap_final = save_section_answers(request.POST, survey_session, session_survey, section)

		emit_event(survey_session, 'section_submit', {
			'section_name': section.name, 'section_index': section_current,
		})
		survey_session.touch()

		# Shared map (spec shared-map-layer): this session's marks become
		# objects of every layer sourced from a geo question of this section.
		# Runs last, after the answers are safe; it never raises.
		from .layers import sync_question_layers_for_session
		sync_question_layers_for_session(survey_session, section_questions)

		# Navigation walks the visible chain under the just-saved answers.
		chain = vmap_final.visible_sections
		chain_ids = [s.id for s in chain]
		if section.id in chain_ids:
			pos = chain_ids.index(section.id)
		else:
			# The just-submitted section went hidden (its own controller changed
			# on this very submit). Fall back to the nearest visible ancestor.
			pos = 0
			s = section
			while s.prev_section:
				s = s.prev_section
				if s.id in chain_ids:
					pos = chain_ids.index(s.id)
					break
		next_visible = chain[pos + 1] if pos + 1 < len(chain) else None
		prev_visible = chain[pos - 1] if pos > 0 else None
		section_total = len(chain)

		nav_direction = request.POST.get('nav_direction', 'forward')
		is_htmx = request.headers.get('HX-Request') == 'true'

		if is_htmx:
			if nav_direction == 'back' and prev_visible:
				prev_current = chain_ids.index(prev_visible.id) + 1
				# HTMX swaps the partial without a GET, so emit the view here —
				# otherwise only the head section (initial GET) ever records a view.
				emit_event(survey_session, 'section_view', {
					'section_name': prev_visible.name, 'section_index': prev_current,
				})
				prev_ctx = _build_section_context(request, survey, session_survey, prev_visible, selected_language, prev_current, section_total, vmap=vmap_final)
				return render(request, 'partials/survey_section_partial.html', prev_ctx)

			if next_visible:
				next_current = chain_ids.index(next_visible.id) + 1
				# HTMX swaps the partial without a GET — emit the view for the
				# section actually shown, so downstream sections aren't stuck at 0 views.
				emit_event(survey_session, 'section_view', {
					'section_name': next_visible.name, 'section_index': next_current,
				})
				next_ctx = _build_section_context(request, survey, session_survey, next_visible, selected_language, next_current, section_total, vmap=vmap_final)
				return render(request, 'partials/survey_section_partial.html', next_ctx)
			else:
				response = HttpResponse()
				response['HX-Redirect'] = completion_url(survey, framed=framed_request(request))
				return response

		if nav_direction == 'back' and prev_visible:
			return HttpResponseRedirect("../" + prev_visible.name)

		if next_visible:
			next_page = "../" + next_visible.name
		else:
			next_page = completion_url(survey, framed=framed_request(request))
		return HttpResponseRedirect(next_page)

	else:
		is_htmx = request.headers.get('HX-Request') == 'true'

		# Emit section_view event
		try:
			_sess = SurveySession.objects.get(pk=request.session['survey_session_id'])
			emit_event(_sess, 'section_view', {
				'section_name': section.name, 'section_index': section_current,
			})
		except SurveySession.DoesNotExist:
			pass

		ctx = _build_section_context(request, survey, session_survey, section, selected_language, section_current, section_total, vmap=vmap)

		if is_htmx:
			return render(request, 'partials/survey_section_partial.html', ctx)

		_add_shell_context(ctx, survey, section)
		# oEmbed discovery (change embed-surveys): only for a survey the
		# endpoint would describe, so a platform never embeds a 404.
		ctx['oembed_url'] = oembed_url(request, survey) if anonymously_openable(survey) else ''

		return render(request, 'survey_section.html', ctx)

def _get_version_surveys(survey, version_param):
	"""Resolve which survey(s) to export (export.version_parts)."""
	return data_export.version_parts(survey, version_param)


def session_kind_for(request, survey):
	"""`SurveySession.opened_by_kind` for a session created by this request.

	Only the signed-in user's relation to the survey is consulted -- ownership and
	the collaborator/org role -- never anything about an anonymous visitor. An
	owner in a private window is therefore `external`, and that is correct: it is
	an anonymous session, indistinguishable from a respondent by design.
	"""
	user = getattr(request, 'user', None)
	if user is None or not user.is_authenticated:
		return SurveySession.OPENED_BY_EXTERNAL
	if survey.created_by_id == user.pk:
		return SurveySession.OPENED_BY_OWNER
	try:
		if get_effective_survey_role(user, survey):
			return SurveySession.OPENED_BY_COLLABORATOR
	except Exception:
		pass
	return SurveySession.OPENED_BY_EXTERNAL


@login_required
def download_data(request, survey_slug):
	survey = resolve_survey(survey_slug)

	# Authorization, not just authentication: this export carries respondent
	# geometry and free text, so being signed in is not enough -- the caller needs
	# a role on this survey. `survey_permission_required` cannot be used here
	# because it looks the survey up by UUID, and this route accepts a name too.
	#
	# Every denial is a 404, including "no role" and "wrong org". A 403 would
	# confirm that a UUID names a real survey, which is exactly the fact the
	# removed public listing used to hand out.
	role = get_effective_survey_role(request.user, survey)
	if SURVEY_ROLE_RANK.get(role, -1) < SURVEY_ROLE_RANK['viewer']:
		logger.warning(
			"Denied survey export: user=%s survey=%s role=%s",
			request.user.pk, survey.uuid, role,
		)
		raise Http404

	# The format catalogue (spec responses-export-formats). No `format` is the
	# legacy GeoJSON+CSV archive, unchanged for every old link and script.
	fmt = request.GET.get('format') or 'zip'
	refusal = data_export.check_format(fmt)
	if refusal:
		return HttpResponseBadRequest(refusal)

	# Checked once, on the survey the URL names, before the family is expanded:
	# a SurveyCollaborator holds a row on the canonical survey, not on each
	# archived version header, so re-checking per version would deny them their
	# own history. The work is export.export_response, shared with the API.
	response = data_export.export_response(
		survey, fmt,
		version=request.GET.get('version'),
		include_all=request.GET.get('include_all') == '1',
		completed_only=request.GET.get('completed_only') == '1',
		include_files=request.GET.get('files') == '1',
	)
	# After the build: a failed export is not an export (#806).
	pe.emit(pe.DATA_EXPORTED, request.user.pk, {'survey_id': str(survey.id), 'format': fmt})
	return response


# The export machinery lives in survey/export.py; these names stay importable
# from here for the tests and callers that grew up with them.
_sanitize_filename = data_export._sanitize_filename
_upload_archive_path = data_export._upload_archive_path
_format_datetime_cell = data_export._format_datetime_cell
_answer_cell = data_export._answer_cell
EXPORT_VALUE_TYPES = data_export.EXPORT_VALUE_TYPES
EXPORT_GEOMETRY_TYPES = data_export.EXPORT_GEOMETRY_TYPES
EXPORT_DISPLAY_ONLY_TYPES = data_export.EXPORT_DISPLAY_ONLY_TYPES
EXPORT_NO_COLUMN = data_export.EXPORT_NO_COLUMN


def _export_survey_data(zip, survey, prefix='', excluded_session_ids=None):
	"""Legacy entry point: one version straight into an open ZipFile."""
	bundle = data_export.collect(survey, [(survey, prefix)], excluded_session_ids or set())
	data_export.write_legacy_zip(bundle, zip)


@survey_permission_required('viewer')
def export_survey(request, survey_uuid):
	"""Export survey to ZIP archive with specified mode."""
	mode = request.GET.get('mode', 'structure')

	if mode not in EXPORT_MODES:
		messages.error(request, f"Invalid export mode '{mode}'")
		return redirect('editor')

	survey = request.survey
	pe.emit(pe.DATA_EXPORTED, request.user.pk, {'survey_id': str(survey.id), 'format': mode})

	try:
		in_memory = BytesIO()
		warnings = export_survey_to_zip(survey, in_memory, mode)

		# Show warnings as messages
		for warning in warnings:
			messages.warning(request, warning)

		response = HttpResponse(content_type="application/zip")
		response["Content-Disposition"] = f"attachment; filename=survey_{_sanitize_filename(survey.name)}_{mode}.zip"

		in_memory.seek(0)
		response.write(in_memory.read())

		return response

	except ExportError as e:
		messages.error(request, str(e))
		return redirect('editor')


@org_permission_required('editor')
def import_survey(request):
	"""Start a ZIP import as a job (change layer-memory-diet, stage 3).

	The archive is stored on the private media tier and imported by the Celery
	worker; this request returns at once and the dashboard card shows the
	outcome. Importing inline held the web worker for 17 s and ~100 MB on a
	layer-heavy archive and hit client timeouts on 2026-09-16.
	"""
	if request.method != 'POST':
		return redirect('editor')

	if 'file' not in request.FILES:
		messages.error(request, "No file uploaded")
		return redirect('editor')

	uploaded_file = request.FILES['file']
	job = SurveyImportJob.objects.create(
		user=request.user,
		organization=request.active_org,
		original_name=(uploaded_file.name or 'archive.zip')[:255],
		file=uploaded_file,
	)
	run_survey_import.delay(job.pk)
	messages.info(request, f"Importing “{job.original_name}” — the survey will appear on this page when it is ready.")
	return redirect('editor')


IMPORT_JOB_CARD_HOURS = 24


def import_jobs_for(user, organization):
	"""The import cards a creator sees on the dashboard: every open job plus
	those finished in the last day, newest first, until dismissed."""
	from datetime import timedelta
	since = timezone.now() - timedelta(hours=IMPORT_JOB_CARD_HOURS)
	return list(
		SurveyImportJob.objects
		.filter(user=user, organization=organization)
		.filter(Q(status__in=('queued', 'running')) | Q(finished_at__gte=since))
		.select_related('survey')[:5]
	)


def _render_import_jobs(request):
	jobs = import_jobs_for(request.user, request.active_org)
	return render(request, 'editor/partials/import_jobs.html', {
		'import_jobs': jobs,
		'import_jobs_open': any(j.is_open for j in jobs),
	})


@org_permission_required('editor')
def editor_import_jobs(request):
	"""The polled import-jobs fragment."""
	return _render_import_jobs(request)


@org_permission_required('editor')
def editor_import_job_dismiss(request, job_id):
	"""Drop a finished job's card. An open job cannot be dismissed — its
	outcome is still on its way."""
	if request.method != 'POST':
		return HttpResponseNotAllowed(['POST'])
	job = get_object_or_404(SurveyImportJob, pk=job_id, user=request.user)
	if job.is_open:
		return HttpResponseBadRequest('This import is still running.')
	job.delete()
	return _render_import_jobs(request)


STORIES_CRUMB = Crumb("Stories", "/stories/")


def stories_index(request):
	"""Public stories hub at /stories/ — card grid of published stories, newest first."""
	from .topics import by_slug
	published = Story.objects.filter(is_published=True)
	# Change story-topics: ?topic=<slug> filters the grid; the canonical stays /stories/, so
	# the filter cannot mint indexable duplicates. Only topics some story carries are offered.
	used = {slug for story in published.only('topics') for slug in (story.topics or [])}
	topic_chips = [t for t in TOPICS if t.slug in used]
	active = by_slug(request.GET.get('topic', ''))
	if active and active.slug not in used:
		active = None
	if active:
		published = published.filter(topics__contains=[active.slug])
	stories = list(Story.in_showcase_order(published))
	breadcrumbs = page_crumbs(request, (HOME, STORIES_CRUMB))
	context = {
		'stories': stories,
		'topic_chips': topic_chips,
		'active_topic': active,
		'breadcrumb_jsonld': build_breadcrumb_jsonld(breadcrumbs),
		'collection_jsonld': build_story_collection_jsonld(request, stories) if stories else "",
	}
	return render(request, 'stories_index.html', context)


def story_detail(request, slug):
	from django.utils.html import strip_tags
	from .stories import render_body
	from .topics import chips_for
	try:
		story = Story.objects.select_related('survey').prefetch_related('images').get(slug=slug)
	except Story.DoesNotExist:
		raise Http404
	# Change story-draft-publishing: a draft is visible to staff only, for a check on production.
	if not story.is_published and not (request.user.is_authenticated and request.user.is_staff):
		raise Http404
	excerpt = " ".join(strip_tags(story.summary or story.body or "").split())
	meta_description = (excerpt[:155].rstrip() + "…") if len(excerpt) > 155 else (excerpt or story.title)
	prefix = f"/{request.page_locale}" if getattr(request, 'page_locale', None) else ""
	breadcrumbs = page_crumbs(request, (HOME, STORIES_CRUMB)) + (
		Crumb(story.title, f"{prefix}/stories/{story.slug}/"),)
	context = {
		'story': story,
		'is_draft_preview': not story.is_published,
		'body_html': render_body(story),
		'canonical': f"https://mapsurvey.org{prefix}/stories/{story.slug}/",
		'topic_chips': chips_for(story),
		'meta_description': meta_description,
		'breadcrumb_jsonld': build_breadcrumb_jsonld(breadcrumbs),
	}
	return render(request, 'story_detail.html', context)


def public_results(request, slug):
	"""A report's public, read-only page at /r/<slug>/ (the view lives in `reports.views`)."""
	from reports.views import report_page
	return report_page(request, slug)


@survey_permission_required('owner')
def delete_survey(request, survey_uuid):
	"""Move a survey to trash (soft-delete); recoverable for 30 days."""
	if request.method != 'POST':
		messages.error(request, "Invalid request method")
		return redirect('editor')

	survey = request.survey
	svc_surveys.trash(Actor.from_request(request), survey)
	messages.success(request, f"Survey '{survey.name}' moved to Trash. You can restore it within {SurveyHeader.TRASH_RETENTION_DAYS} days.")

	return redirect('editor')


@survey_permission_required('owner', allow_trashed=True)
def restore_survey_view(request, survey_uuid):
	"""Restore a survey from trash to its exact pre-trash state."""
	if request.method != 'POST':
		messages.error(request, "Invalid request method")
		return redirect('editor')

	survey = request.survey
	if not survey.is_trashed:
		messages.error(request, "Survey is not in Trash")
		return redirect('editor')

	restore_survey(survey)
	audit(request, 'survey_restore', survey)
	messages.success(request, f"Survey '{survey.name}' restored")

	return redirect('editor')


@csrf_exempt
@require_POST
def internal_purge_trash(request):
	"""Run auto-purge of expired trashed surveys; driven by an external cron.

	Authenticated with the PURGE_TASK_TOKEN shared secret (empty token
	disables the endpoint). See survey-deletion-safety spec, survey-trash.
	"""
	token = conf_settings.PURGE_TASK_TOKEN
	provided = request.headers.get('Authorization', '')
	if provided.startswith('Bearer '):
		provided = provided[len('Bearer '):]
	if not token or not hmac.compare_digest(provided, token):
		return HttpResponseForbidden()

	run = purge_expired_surveys()
	# 500 when a survey could not be purged, so the cron's own failure count
	# carries the signal; the body names how many of each either way.
	status = 500 if run.failed else 200
	return JsonResponse({'purged': run.purged, 'failed': run.failed}, status=status)


@survey_permission_required('owner', allow_trashed=True)
def purge_survey_view(request, survey_uuid):
	"""Permanently delete a trashed survey, its data and media files."""
	if request.method != 'POST':
		messages.error(request, "Invalid request method")
		return redirect('editor')

	survey = request.survey
	if not survey.is_trashed:
		messages.error(request, "Only surveys in Trash can be deleted forever")
		return redirect('editor')

	name = survey.name
	audit(request, 'survey_purge', survey)
	purge_survey(survey)
	messages.success(request, f"Survey '{name}' deleted forever")

	return redirect('editor')


def survey_password_gate(request, survey_slug):
	survey = resolve_survey(survey_slug)
	# The only respondent view that does not go through check_survey_access --
	# it *is* the denial. Flag it directly so the gate for an unpublished survey
	# is not indexable either.
	mark_indexing(request, survey)
	activate_survey_language(request, survey)
	error = None

	if request.method == 'POST':
		password = request.POST.get('password', '')
		if survey.check_password(password):
			request.session[f'survey_password_{survey.id}'] = True
			# Also grant test access if in testing state
			if survey.status == 'testing':
				request.session[f'test_access_{survey.id}'] = True
			return redirect('survey', survey_slug=str(survey.uuid))
		else:
			error = True

	return render(request, 'survey_password.html', {
		'survey': survey,
		'error': error,
	})


OBJECT_FIELD_PREFIX = 'obj__'


def _popup_visibility_for(parent, values_by_code, surface=SURFACE_RESPONDENT):
	"""Pop-up verdict for one feature/object from its posted values
	({sub code: [raw strings]}). Only choice-type siblings can control a rule,
	and a value that is not a choice id counts as unanswered (`choice_ids`)."""
	from .visibility import popup_visibility, CONTROLLER_TYPES
	answers = {}
	for sub in parent.subQuestions():
		if sub.input_type in CONTROLLER_TYPES:
			raw = values_by_code.get(sub.code) or []
			posted = choice_ids(raw if isinstance(raw, (list, tuple)) else [raw])
			if posted:
				answers[sub.code] = posted
	return popup_visibility(parent, answers, surface=surface)


def _parse_object_fields(post):
	"""`obj__<key>__<code>` → {key: {code: [non-empty values]}}. Keys and codes
	are matched against the database afterwards; anything else is dropped."""
	parsed = {}
	for name in post.keys():
		if not name.startswith(OBJECT_FIELD_PREFIX):
			continue
		rest = name[len(OBJECT_FIELD_PREFIX):]
		if '__' not in rest:
			continue
		key, code = rest.rsplit('__', 1)
		values = [v for v in post.getlist(name) if v.strip() != '']
		if not key or not code or not values:
			continue
		parsed.setdefault(key, {})[code] = values
	return parsed


def _save_object_answers(post, survey_session, question, surface=SURFACE_RESPONDENT):
	"""Store the posted sub-answers of one Objects-on-the-map question.

	Unknown object keys and unknown sub-question codes are ignored, never
	raised on — the same tolerance the geo sub-answer path applies. One row
	per (session, sub-question, object); the caller has already cleared the
	previous rows for this question."""
	parsed = _parse_object_fields(post)
	if not parsed:
		return 0
	objects = {o.key: o for o in LayerObject.objects.filter(layer_id=question.layer_id, key__in=list(parsed.keys()))}
	sub_questions = {q.code: q for q in Question.objects.filter(parent_question_id=question)}
	saved = 0
	for key, by_code in parsed.items():
		obj = objects.get(key)
		if obj is None:
			continue
		# Same per-object verdict the geo path takes per feature.
		popup_vis = _popup_visibility_for(question, by_code, surface=surface)
		for code, values in by_code.items():
			if other_option.is_other_field(code):
				continue   # read beside its option below
			sub_q = sub_questions.get(code)
			if sub_q is None or not popup_vis.is_question_visible(sub_q.id):
				continue
			answer = Answer(survey_session=survey_session, question=sub_q, layer_object=obj)
			first = values[0].strip()
			if sub_q.input_type in ('text', 'text_line', 'datetime'):
				answer.text = first
			elif sub_q.input_type in ('number', 'range'):
				try:
					answer.numeric = float(first)
				except ValueError:
					continue
			elif sub_q.input_type in ('choice', 'multichoice', 'rating', 'thumbs'):
				selected = choice_ids(values)
				if not selected:
					continue
				answer.selected_choices = selected
				_raw = by_code.get(other_option.field_name(code)) or []
				_text = other_option.other_text(sub_q, selected, _raw[0] if _raw else '')
				if _text is not None:
					answer.text = _text
			elif sub_q.input_type == 'ranking':
				defined = [str(c["code"]) for c in (sub_q.choices or [])]
				if sorted(values) != sorted(defined) or not defined:
					continue
				answer.selected_choices = [int(v) for v in values]
			else:
				# Files and display blocks are not object sub-answers in this change.
				continue
			answer.save()
			saved += 1
	return saved


def _existing_object_answers(questions, session_id):
	"""{question_code: {object_key: {sub_code: [values]}}} for the session."""
	out = {}
	for question in questions:
		if question.input_type != 'layer_objects':
			continue
		rows = (Answer.objects
		        .filter(survey_session_id=session_id, question__parent_question_id=question, layer_object__isnull=False)
		        .select_related('question', 'layer_object'))
		by_key = {}
		for a in rows:
			q = a.question
			if q.input_type in ('choice', 'multichoice', 'rating', 'thumbs', 'ranking'):
				# By type, not by column: a write-in row holds codes AND text.
				if not a.selected_choices:
					continue
				values = [str(c) for c in a.selected_choices]
				_other = a.other_text()
				if _other is not None:
					by_key.setdefault(a.layer_object.key, {})[other_option.field_name(q.code)] = [_other]
			elif a.text is not None:
				values = [a.text]
			elif a.numeric is not None:
				values = [str(a.numeric)]
			else:
				continue
			by_key.setdefault(a.layer_object.key, {})[q.code] = values
		out[question.code] = by_key
	return out


def _gated_layer(request, survey_slug, layer_id, with_geojson=True):
	"""Resolve a layer under the survey's own access rules, or 404.

	Shared by the GeoJSON endpoint and the per-object card endpoint so the two
	can never disagree on who may read a layer. Any access denial collapses to
	404: a fetch() consumer can't follow the password/closed redirects the page
	views return, and a bare 404 keeps drafts indistinguishable from
	nonexistent surveys.
	"""
	from django.conf import settings as django_settings
	if not django_settings.MAP_REFERENCE_LAYERS:
		raise Http404
	survey = resolve_survey(survey_slug)
	# Collaborators (viewer and up) read layers on the Responses tab in every
	# survey status -- a closed survey is exactly where responses get read.
	# The bypass lives here, not in check_survey_access: that module also
	# guards the respondent pages, and letting a viewer *answer* a draft or a
	# closed survey is a separate decision.
	role = get_effective_survey_role(request.user, survey)
	is_collaborator = SURVEY_ROLE_RANK.get(role, -1) >= SURVEY_ROLE_RANK['viewer']
	if not is_collaborator and check_survey_access(request, survey) is not None:
		raise Http404
	# Versions and draft copies borrow the canonical survey's layers.
	qs = SurveyMapLayer.objects if with_geojson else SurveyMapLayer.objects.defer(*GEOMETRY_TEXT_FIELDS)
	# Datasets linked "From Data" (change data-links) resolve like the survey's own.
	layer = get_object_or_404(qs.filter(pk__in=layers_for(survey).values('pk')), pk=layer_id)
	layer.gated_survey = survey
	# `question` layers answer differently to the creator (every mark, every
	# status) and to a respondent (other people's visible marks only); the two
	# endpoints read this instead of re-deriving the role.
	layer.collaborator_access = is_collaborator
	return layer


def survey_layer_object(request, survey_slug, layer_id, key):
	"""One object's card: what the popup shows beyond the list-level fields.

	Description and attachments are deliberately NOT in the layer GeoJSON — a
	300-object layer must not ship 300 rich-text bodies to render a list. The
	description passes the creator-HTML coercer on the way out as well as on
	the way in, so an imported file's markup can never reach a respondent raw.
	"""
	from .layer_assets import object_card_payload
	layer = _gated_layer(request, survey_slug, layer_id, with_geojson=False)
	if layer.source == 'question' and not layer.collaborator_access:
		# A respondent may open only what their layer collection contains —
		# never a pending/hidden mark, a rejected session's, or their own.
		from .layers import visible_objects
		obj = get_object_or_404(visible_objects(layer, request.session.get('survey_session_id')), key=key)
	else:
		obj = get_object_or_404(LayerObject, layer=layer, key=key)
		from data.links import survey_view
		view = survey_view(layer.gated_survey, layer.pk)
		if view is not None:
			from data.dataviews import matches
			if not matches(view, obj.properties):
				raise Http404
	from data.links import card_field_names
	payload = object_card_payload(obj, only=card_field_names(layer.gated_survey, layer.pk))
	# What other respondents see is decided by the SUB-QUESTIONS that share
	# their answers, whatever the layer's source (spec shared-map-layer).
	from .layers import shared_kinds
	from .object_stats import shared_map_tallies, shared_map_comments
	kinds = shared_kinds(layer)
	if layer.source == 'question':
		payload['status'] = obj.status
	if kinds['tallies']:
		t = shared_map_tallies(layer).get(obj.key, {})
		payload['tallies'] = {'up': t.get('up', 0), 'down': t.get('down', 0),
		                      'comments': t.get('comments', 0)}
	if kinds['comments'] or layer.collaborator_access:
		payload['comments'] = shared_map_comments(obj)
	volatile = layer.source == 'question' or kinds['tallies'] or kinds['comments']
	response = JsonResponse(payload)
	response['Cache-Control'] = 'private, no-store' if volatile else 'private, max-age=300'
	return response


def survey_layer_geojson(request, survey_slug, layer_id):
	"""Serve a reference layer's GeoJSON under the survey's own access rules.

	Never a raw storage URL: the S3 media bucket is public-read, and a draft
	survey's layer must be as invisible as the draft itself. Any access denial
	collapses to 404 — a fetch() consumer can't follow the password/closed
	redirects the page views return, and a bare 404 keeps drafts
	indistinguishable from nonexistent surveys.
	"""
	layer = _gated_layer(request, survey_slug, layer_id)
	# A view of a linked dataset (change data-views): only its objects, only its fields.
	from data.links import survey_view
	view = survey_view(layer.gated_survey, layer.pk)
	if view is not None:
		from data.dataviews import geojson_response
		return geojson_response(request, view)

	if layer.source == 'question' and not layer.collaborator_access:
		# Other people's marks, computed per request (spec shared-map-layer):
		# "not mine" is per session and tallies move with every reaction, so
		# nothing here may be stored by a shared cache. The ETag hashes the
		# body — it differs per session and changes with the tallies.
		import hashlib
		from .layers import build_question_layer_geojson
		body = build_question_layer_geojson(layer, request.session.get('survey_session_id'))
		etag = '"layer-%s-%s"' % (layer.pk, hashlib.md5(body.encode('utf-8')).hexdigest()[:16])
		if request.headers.get('If-None-Match') == etag:
			response = HttpResponse(status=304)
		else:
			response = HttpResponse(body, content_type='application/geo+json')
		response['ETag'] = etag
		response['Cache-Control'] = 'private, no-store'
		return response

	from .layers import shared_kinds, attach_tallies
	if shared_kinds(layer)['tallies'] and not layer.collaborator_access:
		# An uploaded layer whose objects carry shared 👍/👎: the counts move
		# with every answer, so the cached collection is served with them
		# attached per request, uncached — exactly like a marks layer.
		from .object_stats import shared_map_tallies
		body = json.dumps(attach_tallies(json.loads(layer.geojson), shared_map_tallies(layer)),
		                  ensure_ascii=False, separators=(',', ':'))
		response = HttpResponse(body, content_type='application/geo+json')
		response['Cache-Control'] = 'private, no-store'
		return response
	return cached_geojson_response(request, layer)


def cached_geojson_response(request, layer):
	"""A layer's stored collection, as the gated endpoint and the REST API
	(change rest-api-v1) serve it: an ETag on the last rebuild and the stored
	gzip bytes passed through to a client that accepts them."""
	etag = '"layer-%s-%s"' % (layer.pk, layer.updated_at.strftime('%Y%m%d%H%M%S%f'))
	if request.headers.get('If-None-Match') == etag:
		response = HttpResponse(status=304)
	elif layer.geojson_gz and 'gzip' in request.headers.get('Accept-Encoding', ''):
		# The stored bytes ARE the response (change layer-memory-diet): no
		# decompression in the worker, a third of the bytes on the wire. Every
		# browser and fetch() takes gzip; a client that does not gets the text.
		response = HttpResponse(bytes(layer.geojson_gz), content_type='application/geo+json')
		response['Content-Encoding'] = 'gzip'
	else:
		response = HttpResponse(layer.geojson, content_type='application/geo+json')
	response['ETag'] = etag
	response['Cache-Control'] = 'private, max-age=300'
	response['Vary'] = 'Accept-Encoding'
	return response


def survey_thanks(request, survey_slug):
	survey = resolve_survey(survey_slug)

	# Allow access if user just completed the survey (has active session)
	has_active_session = 'survey_session_id' in request.session
	if not has_active_session:
		access_response = check_survey_access(request, survey)
		if access_response:
			return access_response
	else:
		# Skipping access control also skips its framing mark; a respondent
		# who just finished inside an embed must see the thanks page there.
		mark_embeddable(request, survey)

	# Emit survey_complete event before clearing session
	session_id = request.session.get('survey_session_id')
	if session_id:
		try:
			_sess = SurveySession.objects.get(pk=session_id)
			emit_event(_sess, 'survey_complete')
			_sess.mark_completed()
		except SurveySession.DoesNotExist:
			pass

	lang = activate_survey_language(request, survey)
	request.session.pop('survey_language', None)
	request.session.pop('survey_session_id', None)

	thanks_html = resolve_thanks_html(survey.thanks_html, lang)

	return render(request, 'survey_thanks.html', {
		'survey': survey,
		'thanks_html': thanks_html,
		'lang': lang or 'en',
		# A framed respondent is sent here instead of to redirect_url, with
		# `next` naming it (change embed-surveys); only the survey's own
		# redirect is ever offered, so a forged `next` draws nothing.
		'continue_url': continue_url(survey, request.GET.get('next')),
	})


# Creator-authored WYSIWYG HTML (thanks page, Formatted Text block) is sanitized in
# survey.html_sanitize; the thanks-era names are kept here as aliases so existing
# call sites and tests read unchanged.
from .html_sanitize import (  # noqa: E402
	sanitize_creator_html,
	CREATOR_HTML_ALLOWED_TAGS as THANKS_HTML_ALLOWED_TAGS,
	CREATOR_HTML_ALLOWED_ATTRS as THANKS_HTML_ALLOWED_ATTRS,
	CREATOR_VIDEO_HOSTS as THANKS_VIDEO_HOSTS,
)

sanitize_thanks_html = sanitize_creator_html


def resolve_thanks_html(thanks_html, lang):
	"""Resolve thanks_html content by language.

	Accepts a dict keyed by language code or a plain string.
	Fallback chain: requested lang → "en" → first available → None.
	"""
	if not thanks_html:
		return None
	if isinstance(thanks_html, str):
		return thanks_html
	if isinstance(thanks_html, dict):
		if lang and lang in thanks_html:
			return thanks_html[lang]
		if 'en' in thanks_html:
			return thanks_html['en']
		if thanks_html:
			return next(iter(thanks_html.values()))
	return None


@lang_override('en')
def trust_page(request):
	return render(request, 'trust.html')


# Bump only when the text of terms.html changes: the page shows this as its
# "Last updated" date, and the DPGA application links the page as evidence.
TERMS_UPDATED = datetime(2026, 12, 10).date()


def terms_page(request):
	"""Terms of use + Acceptable use & safety policy (change dpga-readiness)."""
	return render(request, 'terms.html', {'terms_updated': TERMS_UPDATED})


def for_educators(request):
	"""Public "Mapsurvey for classrooms" landing page (SEO + coursework acquisition, H1).

	First-touch source capture so a search/referral -> educators -> register flow is
	attributed (Phase-1). The page's CTAs also carry utm_source=edu.
	"""
	return render_seo_landing(request, 'for_educators')


def maptionnaire_alternative(request):
	"""Public "free, open-source Maptionnaire alternative" comparison page.

	Targets the validated "Maptionnaire alternative" search intent (how Jaakko
	found us). First-touch source capture; CTAs carry utm_source=comparison.
	"""
	return render_seo_landing(request, 'maptionnaire_alternative')


def for_planners(request):
	"""Public "Mapsurvey for urban planners & community engagement" landing page.

	The core participatory-planning market (Maptionnaire's turf). First-touch
	source capture; CTAs carry utm_source=planners.
	"""
	return render_seo_landing(request, 'for_planners')


def for_researchers(request):
	"""Public "Mapsurvey for participatory & spatial research" landing page.

	PPGIS / participatory research + citizen science. First-touch source capture;
	CTAs carry utm_source=researchers.
	"""
	return render_seo_landing(request, 'for_researchers')


def for_government(request):
	"""Public landing page: the open-source community engagement platform for
	local government. Audience page (councils / public agencies) that also owns
	the "community engagement platform" positioning. utm_source=government."""
	return render_seo_landing(request, 'for_government')


def community_engagement_platform(request):
	"""Public product landing page owning the "community engagement platform" head term.

	Product/category framing (cross-audience: councils, NGOs, consultancies, universities,
	transport agencies) — distinct from the audience page /for-government/, which scopes the
	same term to local government. First-touch source capture; CTAs carry
	utm_source=engagement_platform."""
	return render_seo_landing(request, 'community_engagement_platform')


def public_consultation_software(request):
	"""Public product landing page owning the "public consultation software" term.

	Consultation-workflow framing (statutory consultation, planning applications,
	infrastructure) — audience wider than government. First-touch source capture; CTAs carry
	utm_source=consultation_software."""
	return render_seo_landing(request, 'public_consultation_software')


def civic_engagement(request):
	"""Public category page owning the "civic engagement" cluster (civic engagement /
	civic involvement / civic participation — the largest measured keyword gap).

	Middle-funnel semantic anchor: explains map-based civic engagement and funnels down
	to the product pages. CTAs carry utm_source=civic_engagement."""
	return render_seo_landing(request, 'civic_engagement')


def citizen_engagement_platform(request):
	"""Public category page owning the "citizen engagement platform" head term (#252).

	The local-government BUYER's page: procurement questions (free plan vs trial, price for a
	small jurisdiction, data ownership, uptime), compared against Go Vocal and Citizen Space.
	The community page is the category/product, the civic page the methods; the three
	cross-link so they do not cannibalise. CTAs carry utm_source=citizen_engagement."""
	return render_seo_landing(request, 'citizen_engagement_platform')


def participatory_budgeting(request):
	"""Public use-case page for map-based participatory budgeting.

	Honest scope: location input for PB programmes (where residents want investment),
	explicitly not a budget-allocation module. CTAs carry utm_source=participatory_budgeting."""
	return render_seo_landing(request, 'participatory_budgeting')


def for_consultants(request):
	"""Public audience page for engagement & planning consultancies.

	Leads with per-project economics (no per-project fees), GeoJSON deliverables, and
	open-source self-hosting. CTAs carry utm_source=consultants."""
	return render_seo_landing(request, 'for_consultants')


def social_pinpoint_alternative(request):
	"""Public "open-source Social Pinpoint alternative" comparison page.

	Claims restricted to the verified dossier (docs/marketing/competitors/openpoint.md in the private ops repo).
	CTAs carry utm_source=comparison / utm_medium=social_pinpoint_alt."""
	return render_seo_landing(request, 'social_pinpoint_alternative')


def metroquest_alternative(request):
	"""Public "MetroQuest alternative" page for customers of the MetroQuest product.

	Migration framing: MetroQuest was acquired by Social Pinpoint (Open Point) in July 2023.
	Table cells come from survey/vendors.py. CTAs carry utm_source=comparison /
	utm_medium=metroquest_alt."""
	return render_seo_landing(request, 'metroquest_alternative')


def participatory_mapping_tools(request):
	"""The market guide (change market-guide-landscape-hub, #259): a buyer's guide to map-based
	survey and engagement tools, the hub above every /alternatives/ page. Vendor facts, categories
	and criteria come from survey/vendors.py."""
	return render_seo_landing(request, 'participatory_mapping_tools')


def alternatives_index(request):
	"""/alternatives/ was the breadcrumb parent of the comparison pages for a year without a page
	behind it; the market guide is that page."""
	from django.shortcuts import redirect
	return redirect('participatory_mapping_tools', permanent=True)


def services(request):
	"""Public "Expert help" service page: optional paid help with survey design
	and getting real responses, on top of the free self-serve platform. Targets
	the verified gap where teams build+publish but collect ~0 responses.
	utm_source=services."""
	capture_signup_source(request)
	return render(request, 'services.html')


def pricing(request):
	"""`/pricing/` -- Free, Pro and Project, from `partials/_plan_cards.html` (change
	pricing-page, #433; free-pro-project-plans, #827). `/pro/` stays the questionnaire and is linked from here."""
	capture_signup_source(request)
	return render(request, 'pricing.html')


def pro_early_access(request):
	"""`/pro/` — asks which paid capabilities matter, and never quotes a price.

	This is a research instrument wearing a product page. A price table would
	close the conversation (click or leave, and we learn nothing about why),
	which is the opposite of what we need before deciding what Pro even is.

	Deliberately open to anonymous visitors: a municipality that arrived on
	`for_government` from search and never registered is exactly the answer a
	login wall would drop, and it is the one we are missing most.
	"""
	from .pro_interest import (
		BUDGET_SHAPE_CHOICES, CAPABILITY_GROUPS, SEGMENT_CHOICES,
		ProInterestForm, emit_pro_interest,
	)

	capture_signup_source(request)
	submitted = False
	if request.method == 'POST':
		form = ProInterestForm(request.POST)
		if form.is_valid():
			interest = form.save(user=request.user)
			# After the row is safely stored: analytics that can lose an answer
			# is worse than no analytics. emit_pro_interest never raises.
			emit_pro_interest(request, interest)
			submitted = True
			form = ProInterestForm(initial=_pro_initial(request))
	else:
		form = ProInterestForm(initial=_pro_initial(request))
	return render(request, 'pro.html', {
		'form': form,
		'submitted': submitted,
		'capability_groups': CAPABILITY_GROUPS,
		'segment_choices': SEGMENT_CHOICES,
		'budget_shape_choices': BUDGET_SHAPE_CHOICES,
		# Resolved here rather than in the template: an unbound form's value()
		# is None, and `{% if key in None %}` raises rather than rendering
		# false, which would take the whole page down on a plain GET.
		'selected_capabilities': list(form['capabilities'].value() or []),
	})


def _pro_initial(request):
	"""Pre-fill what we already know. A named answer beats an anonymous one."""
	if request.user.is_authenticated and request.user.email:
		return {'email': request.user.email}
	return {}


# Moved to survey.embedding (change embed-surveys): the snippet and oEmbed need the same answer.
_public_base_url = public_base_url


def robots_txt(request):
	if conf_settings.IS_PREVIEW:
		# A pull-request preview is never indexed (change ai-readability, #837); every response
		# also carries X-Robots-Tag from PreviewNoindexMiddleware.
		return HttpResponse("User-agent: *\nDisallow: /\n", content_type="text/plain")
	lines = [
		"User-agent: *",
		"Allow: /surveys/",
		"Allow: /stories/",
		"Allow: /services/",
		"Allow: /pricing/",
		"Allow: /llms.txt",
		"Allow: /pricing.md",
		"Allow: /r/",
	]
	# Translated homepages (survey.marketing_locales.py).
	lines += [f"Allow: {loc.path}" for loc in HOME_LOCALES if loc.path != '/']
	# SEO landing pages — derived from the single-source registry
	# (survey/seo_landings.py) so a new landing can't silently miss the allow-list.
	for landing in SEO_LANDINGS:
		lines.append(f"Allow: {landing.path}")
	lines += [
		"Disallow: /admin/",
		"Disallow: /editor/",
		"Disallow: /accounts/",
		"",
		f"Sitemap: {_public_base_url(request)}/sitemap.xml",
	]
	return HttpResponse("\n".join(lines), content_type="text/plain")


def llms_txt(request):
	"""`/llms.txt`: the facts an AI agent needs, as plain text (change ai-readability, #837)."""
	from .llms import llms_txt as build
	return HttpResponse(build(_public_base_url(request)), content_type="text/plain; charset=utf-8")


def pricing_md(request):
	"""`/pricing.md`: the three plans as Markdown, from survey/plans.py (change ai-readability)."""
	from .llms import pricing_md as build
	return HttpResponse(build(_public_base_url(request)), content_type="text/markdown; charset=utf-8")


def sitemap_xml(request):
	base = _public_base_url(request)
	# Only surveys that actually open for an anonymous visitor. Before this,
	# 108 of the 140 entries here were 404s, duplicates or dead ends.
	surveys = publicly_visible_surveys()
	# Every language version of a page is an entry of its own and carries the
	# same hreflang set as the pages' <head> (survey/marketing_locales.py);
	# Google wants it reciprocal on every entry.
	def versions(english_path, url_name, hints='', kwargs=None):
		alts = page_alternates(english_path, url_name, kwargs)
		links = ''.join(
			f'<xhtml:link rel="alternate" hreflang="{lang}" href="{base}{path}"/>'
			for lang, path in alts
		) if len(alts) > 2 else ''
		return [f"  <url><loc>{base}{path}</loc>{hints}{links}</url>"
				for lang, path in alts if lang != 'x-default']

	urls = versions(DEFAULT_HOME.path, 'index')
	urls += versions('/services/', 'services')
	urls += versions('/pricing/', 'pricing')
	# /pro/ is the noindex questionnaire behind /pricing/, not a page to list (change ai-readability).
	# SEO landing pages with crawl hints — from the single-source registry.
	for landing in SEO_LANDINGS:
		urls += versions(
			landing.path, landing.url_name,
			f"<lastmod>{landing.lastmod}</lastmod>"
			f"<changefreq>{landing.changefreq}</changefreq>"
			f"<priority>{landing.priority}</priority>",
		)
	urls += versions('/trust/', 'trust_page')
	urls += versions('/terms/', 'terms_page')
	# `/surveys/` itself is not listed: it now redirects to `/`, and a sitemap
	# should not advertise a redirect. Individual `/surveys/<uuid>/` entries below
	# are still listed.
	# Stories hub + published stories
	urls += versions('/stories/', 'stories_index')
	for story in Story.objects.filter(is_published=True).order_by('-published_date'):
		lastmod = f"<lastmod>{story.published_date.date().isoformat()}</lastmod>" if story.published_date else ""
		urls += versions(f"/stories/{story.slug}/", 'story_detail', lastmod, {'slug': story.slug})
	# Blog + published articles, and the public changelog (change public-blog-and-changelog).
	from . import blog, changelog
	# The index lists stories too, so its lastmod is the newest of both.
	newest = max([a.updated or a.date for a in blog.published()]
				 + [i.date for i in blog.feed_items('stories') if i.date], default=None)
	urls += versions('/blog/', 'blog_index', f"<lastmod>{newest.isoformat()}</lastmod>" if newest else "")
	for article in blog.published():
		urls += versions(article.url, 'blog_post',
						 f"<lastmod>{(article.updated or article.date).isoformat()}</lastmod>",
						 {'slug': article.slug})
	latest_entry = changelog.latest()
	urls.append(f"  <url><loc>{base}/changelog/</loc>"
				+ (f"<lastmod>{latest_entry.date}</lastmod>" if latest_entry else "") + "</url>")
	for survey in surveys:
		urls.append(f"  <url><loc>{base}/surveys/{survey.uuid}/</loc></url>")
	# Public (indexable) results pages; unlisted pages are excluded.
	from reports.models import Report
	for page in Report.objects.filter(is_published=True, visibility='public'):
		urls.append(f"  <url><loc>{base}/r/{page.slug}/</loc></url>")
	# Sites (change landing-core): public, published and not held for review.
	from .models import Site
	for site in (Site.objects.filter(is_published=True, visibility='public')
					.exclude(content_reviews__status='pending').only('slug')):
		urls.append(f"  <url><loc>{base}/p/{site.slug}/</loc></url>")
	xml = (
		'<?xml version="1.0" encoding="UTF-8"?>\n'
		'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
		'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
		+ "\n".join(urls)
		+ "\n</urlset>"
	)
	return HttpResponse(xml, content_type="application/xml")

def _upload_entry_session(request, survey):
	"""The operator-entered session an upload names in `entry_session`, or None.

	Only for a signed-in user with the editor role on the survey and the Pro
	feature, and only for a session of the survey's family that an operator
	entered (change operator-entry) — the same gate as the entry form itself."""
	raw = request.POST.get('entry_session')
	if not raw or not request.user.is_authenticated or survey is None:
		return None
	from billing.entitlements import for_organization
	from .versioning import family_ids
	role = get_effective_survey_role(request.user, survey)
	if SURVEY_ROLE_RANK.get(role, -1) < SURVEY_ROLE_RANK['editor']:
		return None
	# The feature in force for the workspace (plan); uploads count nothing.
	if not for_organization(survey.organization).covers('operator_entry'):
		return None
	try:
		pk = int(raw)
	except (TypeError, ValueError):
		return None
	return (SurveySession.objects.select_related('survey')
	        .filter(pk=pk, survey_id__in=family_ids(survey), is_deleted=False)
	        .exclude(source=SurveySession.SOURCE_ONLINE).first())


@require_POST
def survey_upload(request, survey_slug):
	"""Async respondent file upload — the only route that accepts file bytes.

	Forms and geo-popup properties carry the returned token, never the file;
	the section POST resolves tokens to Upload rows and attaches them. Bytes
	must arrive before submit because a popup answer exists client-side long
	before the section is posted.

	Anonymous by nature, so layered like registration: a real survey_session
	for THIS survey, the named question must be a file type in it, per-type
	allow-lists with magic-byte checks, a size cap, per-session count/byte
	caps, and an IP rate limit (fail-open on Redis outage, the established
	posture).
	"""
	from django.conf import settings as conf_settings
	from .models import Upload
	from .uploads import UploadRejected, check_session_caps, validate_upload

	if not getattr(conf_settings, 'FILE_UPLOAD_QUESTIONS', False):
		raise Http404

	survey = resolve_survey(survey_slug)
	entry_session = _upload_entry_session(request, survey)
	access_response = None if entry_session else check_survey_access(request, survey)
	if access_response is not None:
		raise Http404
	activate_survey_language(request, survey)  # rejection messages are shown to the respondent

	session_id = request.session.get('survey_session_id')
	survey_session = entry_session or (SurveySession.objects.filter(
		id=session_id, survey=survey, is_deleted=False,
	).first() if session_id else None)
	if survey_session is None and request.user.is_authenticated:
		# The editor's Live Preview frames the respondent page without a
		# respondent session — and on mobile the preview IS how creators test.
		# A collaborator gets one lazily-created session per survey, tagged so
		# it is visible (and trashable) in Responses like any other row.
		role = get_effective_survey_role(request.user, survey)
		if SURVEY_ROLE_RANK.get(role, -1) >= SURVEY_ROLE_RANK['viewer']:
			survey_session = (
				SurveySession.objects
				.filter(survey=survey, is_deleted=False, tags__contains=['editor-preview'])
				.first()
			) or SurveySession.objects.create(
				survey=survey, tags=['editor-preview'], opened_by_kind=SurveySession.OPENED_BY_PREVIEW,
			)
	if survey_session is None:
		# A real respondent lands here when cookies are blocked or the page
		# outlived its session — "reload" is the action that actually helps.
		return JsonResponse({'error': 'no_session',
		                     'message': _('Please reload the survey page and try again.')}, status=403)

	question = Question.objects.filter(
		# An entered sheet may sit on an archived version (change operator-entry).
		survey_section__survey_header=entry_session.survey if entry_session else survey,
		code=request.POST.get('question', ''),
		input_type__in=FILE_INPUT_TYPES,
	).first()
	if question is None:
		return JsonResponse({'error': 'unknown_question',
		                     'message': _('This question does not accept files.')}, status=400)

	# The per-IP ceiling is for anonymous respondents, whose sessions cost
	# nothing to create. An operator entering paper forms already passed
	# _upload_entry_session (editor role, Pro operator_entry, a non-online
	# session), so the limit would only stall a batch of scans (#528).
	if entry_session is None and is_ratelimited(
			request, group='survey_upload', key='ip',
			rate='60/h', method=['POST'], increment=True):
		return JsonResponse({'error': 'rate_limited',
		                     'message': _('Too many uploads, try again later.')}, status=429)

	uploaded = request.FILES.get('file')
	if uploaded is None:
		return JsonResponse({'error': 'no_file', 'message': _('No file received.')}, status=400)

	try:
		check_session_caps(survey_session)
		content_type = validate_upload(question, uploaded)
	except UploadRejected as rejection:
		return JsonResponse({'error': rejection.code, 'message': str(rejection.message)}, status=400)

	# The stored name is sanitized by Django's storage; the original stays on
	# the row for humans (responses table, ZIP) and is always rendered as text.
	upload = Upload.objects.create(
		session=survey_session,
		question=question,
		file=uploaded,
		original_name=uploaded.name[:255],
		content_type=content_type,
		size=uploaded.size,
	)
	return JsonResponse({'token': str(upload.token),
	                     'name': upload.original_name,
	                     'size': upload.size})


# ---------------------------------------------------------------------------
# Embedding (change embed-surveys, #284)
# ---------------------------------------------------------------------------

_EMBED_JS_CACHE = {}


def embed_js(request):
	"""Serve `embed.js` at a path that never changes.

	Creators paste the snippet once and never update it, so the script cannot
	live behind the content-hashed static URL. The source still sits in
	`survey/assets/js/embed.js` (collected like any asset); this view reads it
	through the staticfiles finders, caches it per process and serves it with
	a short public max-age so Cloudflare keeps it close.
	"""
	from django.contrib.staticfiles import finders
	body = _EMBED_JS_CACHE.get('body')
	if body is None or conf_settings.DEBUG:
		path = finders.find('js/embed.js')
		if not path:
			raise Http404
		with open(path, 'rb') as handle:
			body = handle.read()
		_EMBED_JS_CACHE['body'] = body
	response = HttpResponse(body, content_type='application/javascript; charset=utf-8')
	response['Cache-Control'] = 'public, max-age=3600'
	return response


def _report_oembed(request, slug, block_id):
	"""oEmbed of a report or of one block (change reports-embed): only a report anyone can open."""
	from reports import embed as report_embed
	from reports.models import Report
	report = Report.objects.filter(slug=slug, is_published=True).first()
	if report is None or not report_embed.embeddable(report):
		raise Http404
	height = report_embed.BLOCK_HEIGHT if block_id else report_embed.REPORT_HEIGHT
	response = JsonResponse({
		'version': '1.0', 'type': 'rich', 'title': report.title, 'provider_name': 'Mapsurvey',
		'provider_url': public_base_url(request) + '/',
		'html': report_embed.snippet(public_base_url(request), report, int(block_id) if block_id else None,
		                             with_script=False),
		'width': DEFAULT_WIDTH, 'height': height, 'cache_age': 3600,
	})
	response['Access-Control-Allow-Origin'] = '*'
	return response


def oembed(request):
	"""oEmbed provider for survey links (https://oembed.com).

	A pasted survey link becomes the embedded survey on platforms that do
	oEmbed discovery (the entry page carries the `<link rel="alternate"
	type="application/json+oembed">`). Only a survey an anonymous visitor could
	open is described; everything else is a bare 404 that names nothing, so
	the endpoint reveals no more than the entry page does. XML is 501: nothing
	we care about asks for it.
	"""
	if request.GET.get('format', 'json').lower() != 'json':
		return HttpResponse('XML is not supported', status=501, content_type='text/plain')
	target = request.GET.get('url', '')
	parsed = urlparse(target)
	if parsed.scheme not in ('http', 'https') or parsed.netloc.lower() != request.get_host().lower():
		raise Http404
	report_match = re.match(r'^/r/([-a-zA-Z0-9_]+)/(?:block/(\d+)/)?$', parsed.path)
	if report_match:
		return _report_oembed(request, report_match.group(1), report_match.group(2))
	match = re.match(r'^/surveys/([0-9a-fA-F-]{36})/?$', parsed.path)
	if not match:
		raise Http404
	survey = resolve_survey(match.group(1))
	if not anonymously_openable(survey):
		raise Http404
	width = clamp_size(request.GET.get('maxwidth'), DEFAULT_WIDTH, 200)
	height = clamp_size(request.GET.get('maxheight'), DEFAULT_HEIGHT, MIN_HEIGHT)
	payload = {
		'version': '1.0',
		'type': 'rich',
		'title': survey.name,
		'provider_name': 'Mapsurvey',
		'provider_url': public_base_url(request) + '/',
		'html': snippet_html(request, survey, width=width, height=height, with_script=False),
		'width': width,
		'height': height,
		'cache_age': 3600,
	}
	response = JsonResponse(payload)
	response['Access-Control-Allow-Origin'] = '*'
	return response
