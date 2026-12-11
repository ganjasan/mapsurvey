"""The one answer to "what may this organisation do".

`for_organization(org)` reads the organisation's current `Subscription` row,
the feature registry and -- for one leftover rule -- its live `EntitlementGrant`,
and nothing else: no PayPro, no network. Every gate in the product
(`require_feature`, `{% has_feature %}`, `api.gates`, `survey.ai.quota`) goes
through here, so a plan rule changes in exactly one place.

Two questions:
- `has(key)`: does the PLAN include the feature. Every gate asks this.
- `covers(key)`: is the feature in force -- the plan includes it, or a live
  grant of the retired Pro trial holds it. Only rendering a state set earlier
  asks this: a survey whose badge was switched off under a trial keeps it off
  until that trial's end (change open-features-drop-trial, owner 2026-12-11).
  Nothing is counted and no new use is allowed by a grant.

The access rule for a subscription is PayPro's own: Pro while
`now < current_period_end` in a status where the paid period still counts
(active, payment failed, suspended, terminated); not Pro once that date
passes, and not Pro at all after a refund, a chargeback or a finished
subscription. A grant is live while `starts_at <= now < expires_at` and not
revoked. No cron flips anything -- the comparison is made on every call.
"""
from dataclasses import dataclass
from typing import Optional

from django.utils import timezone

from .features import PLAN_FREE, PLAN_PRO, features_for_plan
from .models import (
    STATUS_ACTIVE, STATUS_PAST_DUE, GrantAllowance, Subscription,
)

STATE_NONE = 'none'            # never had a subscription
STATE_ACTIVE = 'active'
STATE_PAST_DUE = 'past_due'    # Pro, but PayPro is retrying a failed rebill
STATE_CANCELLING = 'cancelling'  # Pro until `until`, no renewal coming
STATE_LAPSED = 'lapsed'        # had Pro, period over or ended by refund/chargeback/finish


@dataclass(frozen=True)
class Entitlements:
    plan: str
    state: str
    until: Optional[object]
    features: frozenset
    subscription: Optional[Subscription] = None
    # Features a live grant of the retired trial still holds; read by `covers` only.
    held: frozenset = frozenset()

    @property
    def is_pro(self):
        return self.plan == PLAN_PRO

    def has(self, feature_key):
        """The plan includes the feature."""
        return feature_key in self.features

    def covers(self, feature_key):
        """The feature is in force: by plan, or held by a live grant of the retired
        trial. For honouring a state set earlier -- a survey unbranded under the
        trial stays unbranded until the trial ends."""
        return feature_key in self.features or feature_key in self.held


def free():
    """Entitlements of a workspace with no subscription, read from the registry on every call."""
    return Entitlements(PLAN_FREE, STATE_NONE, None, features_for_plan(PLAN_FREE))


def current_subscription(organization):
    if organization is None:
        return None
    return Subscription.objects.current().filter(organization=organization).order_by('-created_at').first()


def held_features(organization, now):
    """Features a live grant of the organisation holds, in one query."""
    return frozenset(GrantAllowance.objects.filter(
        grant__organization=organization, grant__revoked_at__isnull=True,
        grant__starts_at__lte=now, grant__expires_at__gt=now,
    ).values_list('feature', flat=True))


def for_organization(organization, now=None):
    """Entitlements of an organisation, cached on the instance for the request."""
    if organization is None:
        return free()
    cached = getattr(organization, '_entitlements', None)
    if cached is not None and now is None:
        return cached
    at = now or timezone.now()
    ent = _compute(current_subscription(organization), at, held_features(organization, at))
    if now is None:
        organization._entitlements = ent
    return ent


def forget(organization):
    """Drop the request-level cache, after a write that changes the answer."""
    if organization is not None and hasattr(organization, '_entitlements'):
        del organization._entitlements


def for_subscription(subscription, now=None):
    return _compute(subscription, now or timezone.now())


def _compute(sub, now, held=frozenset()):
    if sub is None:
        return Entitlements(PLAN_FREE, STATE_NONE, None, features_for_plan(PLAN_FREE), held=held)
    period_end = sub.current_period_end
    honoured = sub.period_honoured and period_end is not None and now < period_end
    if not honoured:
        return Entitlements(PLAN_FREE, STATE_LAPSED, None, features_for_plan(PLAN_FREE), sub, held)
    if sub.status == STATUS_ACTIVE:
        state = STATE_ACTIVE
    elif sub.status == STATUS_PAST_DUE:
        state = STATE_PAST_DUE
    else:  # suspended / terminated: paid up, nothing coming
        state = STATE_CANCELLING
    return Entitlements(sub.plan_code, state, period_end, features_for_plan(sub.plan_code), sub, held)


def has_feature(organization, feature_key):
    """The organisation's plan includes the feature."""
    return for_organization(organization).has(feature_key)
