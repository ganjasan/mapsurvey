"""The feature registry: what a plan unlocks.

One entry per plan capability. Adding a feature is adding a line here and gating
the code with `require_feature` / `{% has_feature %}` -- never a column on
`Organization`, which would make the entitlement writable apart from the
subscription that justifies it. Keys are stable strings used in templates and
PostHog properties; rename nothing, retire by deleting.
"""
from dataclasses import dataclass

from django.utils.translation import gettext_lazy as _

PLAN_FREE = 'free'
PLAN_PRO = 'pro'

PLAN_LABELS = {
    PLAN_FREE: _('Free'),
    PLAN_PRO: _('Pro'),
}


# Since change open-features-drop-trial (#823, owner 2026-12-11) the free-plan response
# limit is the paywall: every feature but `unbranded` and `pro_help` is on both plans. The
# entries and their gates stay so a future plan rule is one line here.
EVERY_PLAN = frozenset({PLAN_FREE, PLAN_PRO})


@dataclass(frozen=True)
class Feature:
    key: str
    plans: frozenset
    label: str


FEATURES = {
    # The "Made with Mapsurvey" badge finally honours SurveyHeader.show_branding
    # -- only for organisations that hold this.
    'unbranded': Feature('unbranded', frozenset({PLAN_PRO}),
                         _('Remove "Made with Mapsurvey" from your surveys')),
    # The request form through which a Pro organisation asks the team for help. Since
    # change open-features-drop-trial (owner, 2026-12-11) it is the owner's full support:
    # building the survey, getting it to respondents and the final report.
    'pro_help': Feature('pro_help', frozenset({PLAN_PRO}),
                        _('Our full support: building the survey, reaching respondents and the final report')),
    # Programmatic access (change auth-core, #379): the REST API, the MCP server
    # and what personal tokens or OAuth grants can reach. Checked at the
    # resource per request on the organisation that owns the object -- never
    # at token issue -- so a lapsed subscription stops access without
    # revoking anything and renewal brings the same token back.
    'api': Feature('api', EVERY_PLAN,
                   _('REST API, MCP server and personal access tokens')),
    # The operator entry form (change operator-entry, #355): a workspace member
    # enters answers on someone's behalf -- paper sheets, assisted interviews,
    # field work. Checked on every entry request on the survey's organisation;
    # sessions entered while Pro stay when the subscription lapses.
    'operator_entry': Feature('operator_entry', EVERY_PLAN,
                              _('Enter responses for others: paper forms, interviews, field work')),
    # The map style library (change map-styles-library, #542; epic #545): creating a
    # workspace style — duplicating a preset, the editor and import — needs the feature.
    # Using a style that already exists, preset or the workspace's own, never does:
    # a plan change must not change the map a live survey's respondents see.
    'map_styles': Feature('map_styles', EVERY_PLAN,
                          _('Your own map styles')),
    # Sites (change landing-core, #576; epic #348): a workspace's public page for an
    # engagement. Creating, editing and publishing need the feature; the public page never
    # checks the plan, so a published site stays online whatever happens (printed QR codes).
    'sites': Feature('sites', EVERY_PLAN,
                     _('Sites for your engagements')),
    # A budget question whose items are a reference layer's objects (change
    # budget-question, #447). Checked where the question is SAVED; respondents
    # never meet the gate, so a published survey keeps collecting after a lapse.
    # Split and Projects from a typed list, and budget GROUPS over priced map
    # questions, are free on every plan (owner decision 2026-11-10).
    'budget_map': Feature('budget_map', EVERY_PLAN,
                          _('Budget questions over a reference layer')),
    # Reports (change reports-pro, #709). WRITING a report is gated (`reports.gate.use`);
    # reading never is — a published
    # report of a workspace without the feature is served as a frozen snapshot, never a 404.
    'reports': Feature('reports', EVERY_PLAN,
                       _('Reports: tell what a survey found, as a page, a PDF or an embed')),
}


def features_for_plan(plan_code):
    return frozenset(key for key, f in FEATURES.items() if plan_code in f.plans)
