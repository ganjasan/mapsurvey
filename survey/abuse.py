"""Abuse-prevention helpers for the registration endpoint.

Two defenses are wired into AbuseProtectedRegistrationView (in survey/views.py):
  1. Per-IP rate limit (django-ratelimit invoked from view dispatch)
  2. Honeypot field (the `website` field added by RegistrationAbuseForm)

Cloudflare Turnstile was the third until change login-grace-period (#490): it
had been switched off in production on purpose and was removed. What an
unconfirmed account can do is bounded instead — publishing and invitations
wait for a confirmed address (survey/email_verification.py).

Every triggered defense writes one AbuseEvent row via log_abuse_event() and
emits one log line on the abuse logger. The audit table is queried by the
future Phase 3 anomaly dashboard.

The honeypot field name is hardcoded as "website" — it travels through three
layers (form, view, template) and a configurable name buys nothing real
(the upstream RegistrationForm has no `website` field, no collision risk).
The form lives here rather than in survey/forms.py because it is tightly
coupled to the rest of this module's logic.

See openspec/changes/add-registration-abuse-defenses/ for the full design.
"""

import logging

from django import forms
from django.conf import settings
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _
from django_registration.forms import RegistrationForm
from django_ratelimit.core import get_usage, is_ratelimited


HONEYPOT_FIELD_NAME = "website"


def client_ip(request):
    """Return the trusted client IP for `request`.

    Reads request.cf_ip (set by CloudflareIPMiddleware). Falls back to
    REMOTE_ADDR if for some reason the middleware did not run (e.g. a
    test that bypasses middleware).
    """
    return (
        getattr(request, "cf_ip", None)
        or request.META.get("REMOTE_ADDR", "")
    )


def ratelimit_key(group, request):
    """Adapter for django-ratelimit's `key` callable signature.

    django-ratelimit invokes the key callable as `keyfn(group, request)`.
    We just want the IP — delegate to client_ip(). Kept as a separate
    function so client_ip() stays usable everywhere else with the natural
    single-argument signature.
    """
    return client_ip(request)


def ratelimit_email_key(group, request):
    """Rate-limit key over the submitted email, for the resend endpoint.

    The per-IP limit alone does not protect a *victim*: an attacker rotating
    IPs could still hammer one inbox. Keying a second limit on the normalized
    target address caps how many activation emails any single address can
    receive per day, regardless of origin.

    Falls back to the IP when no email was submitted, so a malformed POST
    still consumes a bucket instead of bypassing the limit entirely.
    """
    email = (request.POST.get("email") or "").strip().lower()
    return email or client_ip(request)


def registration_limits(kind):
    """Return the (group, rate, retry_after, detail) tuples for one counter set.

    `kind` is "valid" or "invalid". The two sets use different django-ratelimit
    group names, so they are independent buckets in Redis sharing one key
    function (the client IP).
    """
    if kind == "invalid":
        return (
            ("registration_invalid_hour",
             f"{settings.REGISTRATION_INVALID_LIMIT_HOUR}/h", 3600, "invalid_hour"),
            ("registration_invalid_day",
             f"{settings.REGISTRATION_INVALID_LIMIT_DAY}/d", 86400, "invalid_day"),
        )
    return (
        ("registration_hour",
         f"{settings.REGISTRATION_RATE_LIMIT_HOUR}/h", 3600, "hour"),
        ("registration_day",
         f"{settings.REGISTRATION_RATE_LIMIT_DAY}/d", 86400, "day"),
    )


def check_limits(request, limits):
    """Return (retry_after, detail) if any of `limits` is already exhausted.

    `limits` is a sequence of (group, rate, retry_after, detail) tuples, as
    returned by `registration_limits()` or `demo_request_limits()`.

    Read-only: never advances a counter. Called before form processing so an
    already-limited IP is refused without the cost of validating the form or
    the network round-trip to Cloudflare.

    Uses get_usage() rather than is_ratelimited() because the two ask different
    questions. is_ratelimited() reports `count > limit`, which is correct when
    the same call also increments — the request being counted is the one that
    tips it over. Here the increment happens later, so the question is whether
    the budget is *already* spent: `count >= limit`. Using is_ratelimited() here
    would let through exactly one attempt more than configured.

    Fail-open: any cache-backend exception (Redis outage) is swallowed and
    treated as "not limited", so a Redis outage cannot stop legitimate
    visitors. The honeypot still applies.
    """
    for group, rate, retry_after, detail in limits:
        try:
            usage = get_usage(
                request=request,
                group=group,
                fn=None,
                key="survey.abuse.ratelimit_key",
                rate=rate,
                method="POST",
                increment=False,
            )
            limited = usage is not None and usage["count"] >= usage["limit"]
        except Exception:
            limited = False
        if limited:
            return retry_after, detail
    return None


def increment_limits(request, limits):
    """Advance every counter in `limits` by one. Called once validity is known.

    Split from check_limits() deliberately: checking early is correct (it is
    cheap and short-circuits), but counting early is what turned three password
    typos into an hour-long lockout. Validity is the signal that separates a
    confused human from a bot, and it is not available until the form has been
    validated.
    """
    for group, rate, _retry_after, _detail in limits:
        try:
            is_ratelimited(
                request=request,
                group=group,
                fn=None,
                key="survey.abuse.ratelimit_key",
                rate=rate,
                method="POST",
                increment=True,
            )
        except Exception:
            pass


def check_registration_limit(request, kind):
    """`check_limits` over the registration counters of `kind` ("valid"/"invalid")."""
    return check_limits(request, registration_limits(kind))


def increment_registration_limit(request, kind):
    """`increment_limits` over the registration counters of `kind`."""
    increment_limits(request, registration_limits(kind))


def demo_request_limits():
    """Per-IP budget for step one of `/demo/` (change request-demo-form).

    Looser than registration on purpose: a lost lead costs more than a spam
    row. Step two is keyed by an
    unguessable UUID and only ever updates one row, so it is not limited.
    """
    return (
        ("demo_request_hour",
         f"{settings.DEMO_REQUEST_LIMIT_HOUR}/h", 3600, "demo_hour"),
        ("demo_request_day",
         f"{settings.DEMO_REQUEST_LIMIT_DAY}/d", 86400, "demo_day"),
    )


def log_abuse_event_noreq(defense, detail="", ip=None, user_agent=""):
    """`log_abuse_event` for callers that have no request — the content-review
    decision helpers and the Celery notice task. Same single write path, same
    swallowed DB failure, same log line; `ip` is null unless the caller knows it.
    """
    from .models import AbuseEvent

    logger = logging.getLogger(f"abuse.{defense}")
    try:
        AbuseEvent.objects.create(
            defense=defense,
            ip=ip or None,
            user_agent=(user_agent or "")[:1024],
            detail=detail,
        )
    except Exception:
        logger.exception("Failed to persist AbuseEvent for defense=%s", defense)
    logger.warning("%s triggered ip=%s detail=%s", defense, ip, detail)


def log_abuse_event(defense, request, detail=""):
    """Persist one AbuseEvent row and emit one log line on the abuse logger.

    Single write path for all defenses — keeps schema consistency and makes
    the future anomaly dashboard a one-line query. The model is imported
    lazily so this module stays importable from settings/middleware code.

    DB failures during AbuseEvent.create() are swallowed: the defense response
    (302/429/form re-render) must reach the client even if the audit log
    write fails, otherwise a DB outage would fingerprint our defenses by
    surfacing 500s where bots otherwise see fake-success.
    """
    from .models import AbuseEvent

    ip = client_ip(request)
    user_agent = request.META.get("HTTP_USER_AGENT", "")[:1024]
    logger = logging.getLogger(f"abuse.{defense}")
    try:
        AbuseEvent.objects.create(
            defense=defense,
            ip=ip or None,
            user_agent=user_agent,
            detail=detail,
        )
    except Exception:
        logger.exception("Failed to persist AbuseEvent for defense=%s", defense)
    logger.warning(
        "%s triggered ip=%s detail=%s ua=%r",
        defense, ip, detail, user_agent[:120],
    )


class RegistrationAbuseForm(RegistrationForm):
    """Adds a hidden honeypot `website` field to the upstream RegistrationForm.

    The form's only job is to render the field in the HTML — the actual
    honeypot check lives in the view, which inspects request.POST directly
    BEFORE form validation. That way a bot submitting both a filled
    honeypot AND invalid form data (e.g. password mismatch) still gets the
    fake-success redirect rather than a form-error 200 that would
    fingerprint the defense.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields[HONEYPOT_FIELD_NAME] = forms.CharField(
            required=False,
            widget=forms.TextInput(attrs={
                "tabindex": "-1",
                "autocomplete": "off",
                "aria-hidden": "true",
            }),
            label="",
        )
        # Django's stock username help text is "Required. 150 characters or
        # fewer. Letters, digits and @/./+/-/_ only." — it leads with a ceiling
        # no human input approaches and buries the part that can actually
        # reject a submission. Help text should name the wall someone can walk
        # into, not the one they cannot reach.
        for name in ("username", get_user_model().USERNAME_FIELD):
            if name in self.fields:
                self.fields[name].help_text = _(
                    "Letters, digits and @ . + - _ only. No spaces."
                )
        # The live checklist rendered under the password field carries the
        # rules now; the stock paragraph duplicated them as unstyled prose.
        for name in ("password1", "password2"):
            if name in self.fields:
                self.fields[name].help_text = ""
        # "How did you hear about Mapsurvey?" (change signup-heard-from, #810):
        # optional, so a blank answer never costs a sign-up, but not labelled
        # optional (change signup-heard-from-no-optional-mark: the word invited
        # skipping). The detail is in
        # the HTML for no-JS visitors; the template shows it only for `other`
        # and clean() keeps it only then. The view removes both for invited
        # sign-ups (`drop_heard_from`).
        from .events import HEARD_FROM_CHOICES, HEARD_FROM_DETAIL_MAX
        self.fields["heard_from"] = forms.ChoiceField(
            required=False,
            label=_("How did you hear about Mapsurvey?"),
            choices=[("", _("Choose an option"))] + list(HEARD_FROM_CHOICES),
        )
        self.fields["heard_from_detail"] = forms.CharField(
            required=False,
            label=_("Where did you hear about it?"),
            # No server max_length: a longer paste is cut in clean(), never
            # an error on a field nobody had to fill.
            widget=forms.TextInput(attrs={"maxlength": HEARD_FROM_DETAIL_MAX}),
        )
        # Age and terms confirmation (change dpga-readiness): self-declared,
        # nothing stored beyond the account itself. Label is rendered with a
        # link to /terms/ by the template.
        self.fields["accept_terms"] = forms.BooleanField(
            required=True,
            label=_("I am 16 or older and accept the Terms of use"),
            error_messages={"required": _("Please confirm you are 16 or older and accept the Terms of use.")},
        )
        self.email_taken = False

    def clean_email(self):
        """One account per address (change one-account-per-email, #639).

        The upstream form checks the username only, so a member who forgot their
        account registered the same address again and landed in an empty
        workspace. Banned accounts count too. `email_taken` lets the template put
        the sign-in and reset links under the error, which itself is escaped text.
        """
        email = self.cleaned_data.get("email")
        if email and get_user_model().objects.filter(email__iexact=email).exists():
            self.email_taken = True
            raise forms.ValidationError(
                _("An account with this email already exists."), code="email_taken")
        return email

    def clean(self):
        cleaned = super().clean() or self.cleaned_data
        if "heard_from" in self.fields:
            from .events import HEARD_FROM_DETAIL_MAX
            if cleaned.get("heard_from") == "other":
                cleaned["heard_from_detail"] = (
                    cleaned.get("heard_from_detail") or "")[:HEARD_FROM_DETAIL_MAX]
            else:
                cleaned["heard_from_detail"] = ""
        return cleaned

    def heard_from_answer(self):
        """(choice, detail) for `persist_signup_attribution`; blanks when not asked."""
        if "heard_from" not in self.fields:
            return ("", "")
        data = getattr(self, "cleaned_data", {})
        return (data.get("heard_from") or "", data.get("heard_from_detail") or "")

    def drop_heard_from(self):
        """An invited sign-up is not asked: the invitation is the answer."""
        self.fields.pop("heard_from", None)
        self.fields.pop("heard_from_detail", None)


class ResendActivationForm(forms.Form):
    """Single email field plus the same hidden honeypot as registration.

    As with RegistrationAbuseForm, the honeypot check itself lives in the
    view (read from request.POST before validation) so a bot that fills the
    honeypot AND submits a malformed email still gets the neutral response
    rather than a form-error page that would fingerprint the defense.
    """

    email = forms.EmailField(
        label="Email address",
        widget=forms.EmailInput(attrs={"autocomplete": "email", "autofocus": True}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields[HONEYPOT_FIELD_NAME] = forms.CharField(
            required=False,
            widget=forms.TextInput(attrs={
                "tabindex": "-1",
                "autocomplete": "off",
                "aria-hidden": "true",
            }),
            label="",
        )
