from django import template

from ..entitlements import for_organization
from ..features import FEATURES, PLAN_FREE, PLAN_LABELS

register = template.Library()


@register.simple_tag
def has_feature(organization, feature_key):
    """`{% has_feature survey.organization "unbranded" as unbranded %}`

    Answers "is the feature in force" (`Entitlements.covers`): the plan
    includes it, or a live grant of the retired Pro trial holds it. Its callers
    render a state set earlier (the badge on a survey switched off under the
    trial). A template that needs the PLAN reads `{% entitlements_for org as
    ent %}` and `ent.is_pro` / `ent.has`; whether a NEW use is allowed is
    decided by views and forms, not templates."""
    if organization is None:
        return False
    return for_organization(organization).covers(feature_key)


@register.inclusion_tag('billing/_pro_badge.html')
def pro_badge(organization, feature_key, link=True):
    """`{% pro_badge org "unbranded" %}` -- THE Pro mark next to a control of a
    Pro-only feature: `plan` (the plan includes it, a quiet "Pro") or `locked`
    (a lock and "Pro" to Plan & billing). Features on the free plan carry no
    mark. An unknown key is a programming error: it raises under DEBUG and
    renders nothing in production."""
    if feature_key not in FEATURES:
        from django.conf import settings
        if settings.DEBUG:
            raise template.TemplateSyntaxError(f'pro_badge: unknown feature {feature_key!r}')
        return {'state': None}
    if organization is None or PLAN_FREE in FEATURES[feature_key].plans:
        return {'state': None}
    state = 'plan' if for_organization(organization).has(feature_key) else 'locked'
    return {'state': state, 'org': organization, 'link': link}


@register.simple_tag
def entitlements_for(organization):
    return for_organization(organization)


@register.simple_tag
def ppg_products_configured():
    """True when PayPro products are configured -- the switch for every Upgrade control."""
    from ..checkout import products_configured
    return products_configured()


@register.simple_tag
def plan_label(plan_code):
    return PLAN_LABELS.get(plan_code, plan_code)


@register.simple_tag
def plan_feature_labels(plan_code, only=False):
    """Labels of every feature a plan unlocks, in registry order -- the plan cards'
    bullets. `only=True` keeps the features no other plan has (the Pro card lists
    what Pro adds, the Free card what every plan has)."""
    return [f.label for f in FEATURES.values()
            if plan_code in f.plans and (not only or len(f.plans) == 1)]


@register.simple_tag
def feature_label(feature_key):
    f = FEATURES.get(feature_key)
    return f.label if f else feature_key


@register.simple_tag
def plan_price(key):
    """A plan's price as the cards print it ("$49"), from `survey.plans` (change ai-readability).

    An unknown key raises: a typo in the partial must fail the page's tests, not print nothing.
    """
    from survey import plans
    return plans.usd(plans.FIGURES[key])
