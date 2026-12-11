## Why

On 2026-12-10 free workspaces were told (#819) that from **12 January 2027** they see and export
only the first 50 responses of each survey. The owner's view (2026-12-11): that limit is the one
paywall the product needs. The feature gates added since October (API, operator entry, map styles,
Sites, budget-over-a-layer, Reports) and the 90-day Pro trial that was meant to soften them now get
between creators and the product more than they sell Pro. They go now; "in December everyone is
effectively on Pro, and that is fine". Issue #823.

Pro keeps what costs the team something or is a classic paid extra: the **owner's full support**
(building the survey, getting it to respondents, the final report), the **unbranded** survey and,
from 12 January, **every response** (separate change).

## What Changes

- **Free on every plan**: `api` (REST API, MCP server, personal tokens), `operator_entry`,
  `map_styles`, `sites`, `budget_map`, `reports`. Their registry entries list both plans, so every
  gate admits every workspace; the gates stay as the one seam a future plan rule changes.
- **Pro only**: `unbranded` and `pro_help`. `pro_help` is renamed by what it now is: "Our full
  support: building the survey, reaching respondents and the final report". The help page and plan
  cards drop "hands-on work is quoted separately".
- **BREAKING — the Pro trial is removed**: no offer, no claim endpoint, no start on first use, no
  counting, no trial band on Plan & billing, no trial offer on the help and refusal pages, no
  "trial started" / "trial ending" mail and no `notify_trials_ending` run, no TRIAL chip in the
  sidebar, no trial events, no `pro_trial.css`. `billing/trial.py` goes. The 46 live grants stop
  giving anything new; a survey whose badge was switched off under a live grant keeps it off until
  that grant's `expires_at` (owner decision, 2026-12-11) — the one thing a grant still does.
  The `EntitlementGrant` / `GrantAllowance` tables stay (read-only in the admin) and are dropped in
  a follow-up release, after no deployed code reads them.
- `Entitlements` loses `may()`, `trial` and `allowances`; `has(key)` answers every gate, `covers(key)`
  = `has(key)` or the key is held by a live grant (the badge rule above).
- **Pro marks**: `{% pro_badge %}` has two states, `plan` and `locked`, and is used only beside the
  badge switch and the support entry points; the marks beside *Enter a response*, the budget-layer
  source, the question-type picker and the API & connections heading go, and so does
  `{% pro_nav_mark %}` with the sidebar locks.
- **API**: `pro_required` loses its `trial` member; listings hide no workspace by plan
  (`hidden_by_plan` is always 0). Token pages lose the trial note.
- **Copy**: plan cards (Free lists the opened features from the registry; Pro lists only Pro-only
  features), `/pricing/` and its meta description, Plan & billing, the help centre
  (`how-to/upgrade-to-pro`, `reference/plans-and-billing` and the pages of the opened features),
  the What's new notes "Part of Pro · …" on two hero entries, vendor facts and landings that
  mention the trial. A What's new card announces the change.
- New and changed creator strings go into every offered catalog.

## Capabilities

### New Capabilities

(none)

### Modified Capabilities

- `plan-entitlements`: one plan answer (`has`), the registry lists the opened features for both
  plans, `covers` honours a live grant only for what it already holds, two-state Pro mark, no
  navigation mark.
- `pro-trial-allowances`: every requirement removed. `openspec archive` cannot rebuild a spec
  with no requirements, so the capability folder was deleted by hand at archive time.
- `api-pro-gate`: `api` is on every plan; the gate no longer counts or starts anything.
- `operator-entry`: open to editors of every workspace, no Pro mark.
- `survey-sites`: Sites are on every plan.
- `reports-pro`: writing a report is open on every plan.
- `map-style-library`: creating a workspace style is open on every plan.
- `made-with-badge`: the switch is enabled by the plan alone; no trial counting.
- `pro-help-channel`: the form is Pro only (no trial path); the service is renamed.
- `pricing`: the cards follow the new split.
- `workspace-navigation`: no TRIAL chip and no Pro locks in the sidebar.
- `data-upload`: one upload limit for every plan (50 MB / 100,000 features, what Pro had) — the
  one plan rule that lived outside the registry.

## Impact

- `billing/features.py`, `entitlements.py`, `gates.py`, `views.py`, `urls.py`, `tasks.py`,
  `events.py`, `admin.py`, `templatetags/billing_tags.py`, templates (`_trial_band`, `_trial_offer`,
  `email/trial_*`, `feature_required`, `org_billing`, `org_help`, `_pro_badge`, `_pro_nav_mark`);
  `billing/trial.py` and `management/commands/notify_trials_ending.py` deleted; `reclaim.sh`.
- `api/gates.py`, `api/views.py`, `api/templates/api/connections.html`, `api/v1/reports.py`,
  `mcp/protocol.py`; `reports/gate.py`, `reports/editor_views.py`.
- `survey/`: `editor_forms.py`, `services/{surveys,sites,questions}.py`, `site_views.py`,
  `site_translation_views.py`, `map_style_*views.py`, `operator_entry_views.py`, `app_nav.py`,
  `changelog_audience.py`, `agent_views.py`, templates (settings, Responses, question modal and
  picker, sidebar, plan cards, pricing, landings), `vendors.py`, `css/pro_trial.css`,
  `css/pro_badge.css`, changelog entries.
- Help centre pages; locale catalogs; `.claude/architecture/billing.md`, `billing/README.md`,
  `CLAUDE.md` billing paragraph.
- Tests: `billing/tests/test_trial_allowances.py` removed; billing, API, MCP and survey tests that
  exercised the trial or the opened gates rewritten.
- No migration in this change.
