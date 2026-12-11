## Context

Every plan decision goes through `billing.entitlements.for_organization(org)` and the registry in
`billing/features.py` (change paywall-payproglobal). Since October a second source fed it: the Pro
trial (`EntitlementGrant` + `GrantAllowance`, `billing/trial.py`), with `may()` (plan, remainder or
startable), `use()` (start + count), `covers()` (plan or held by a live grant), a four-state
`{% pro_badge %}`, a sidebar `{% pro_nav_mark %}`, a trial band and offer, two mails and a daily run.

Production on 2026-12-11: 46 trial grants, all live (90 days, the oldest from late October);
`unbranded` used 9 times under them, `pro_help` never.

## Goals / Non-Goals

**Goals:** every feature but `unbranded` and `pro_help` usable by every workspace from the deploy;
no trial anywhere in the product; Pro described as support + unbranded + (from 12 January) every
response; less code, not a switched-off copy of the old code.

**Non-Goals:** the 50-response limit (its own change); dropping the grant tables (next release);
changing PayPro products, prices or webhooks.

## Decisions

### D1. Open features by plan, keep the gates

The six features stay in the registry with `plans = {free, pro}`. Every gate (`require_feature`,
`api.gates.require_pro_api`, `reports.gate`, the sites, map-style, budget and operator-entry checks)
then admits every workspace without a code change, and the one place a future rule changes stays
the registry line. *Alternative*: delete the entries and every gate. Rejected: ~20 call sites,
the reports "frozen without the feature" path and the API `pro_required` envelope would all go in
a change whose point is a pricing decision, and the next re-gate would rebuild them.

### D2. Delete the trial, keep its tables one release

`billing/trial.py`, the claim view and URL, trial templates, mails, tasks, the management command
and its line in `reclaim.sh`, the trial events, `pro_trial.css` and the `trial_available`
changelog predicate are deleted. Call sites that asked `trial.may(org, key)` ask
`for_organization(org).has(key)`; those that called `trial.use(...)` drop the call (the plan
covers the use, nothing is counted). `EntitlementGrant` / `GrantAllowance` stay as models, read-only
in the admin, because the pre-deploy migration runs while the old code still serves (a dropped
table under live code is an outage window); a follow-up drops them.

### D3. What a live grant still does

Owner decision: badges already switched off under a live trial stay off until the grant expires.
`Entitlements.covers(key)` = `has(key)` or `key` is held by a live grant; it is read only where a
state set earlier is rendered (the badge, `{% has_feature %}`). `may()`, `allowances`, `trial` and
every counter go. A held `pro_help` therefore does nothing (the form asks `has`). One query per
request on a Free workspace, as today.

### D4. One Pro mark, two states

`{% pro_badge %}` renders `plan` (quiet "Pro") or `locked` (lock + "Pro" to Plan & billing). It
stays only next to the badge switch and the support entry points. The marks beside opened
features are removed from their templates; `{% pro_nav_mark %}`, its partial and the sidebar
`feature` field go. The sidebar plan chip is `PRO` or nothing.

### D5. Copy follows the registry

Plan cards: the Free card adds the labels of registry features on the free plan; the Pro card lists
"every response" plus the features only Pro has (`plan_feature_labels 'pro' only=True`). The
`pro_help` label becomes "Our full support: building the survey, reaching respondents and the
final report" — owner, 2026-12-11, which supersedes the pro-trial-auto rule that a report is never
promised. The "Done for you" card stays: it is a separate, quoted service.

## Risks / Trade-offs

- [A creator mid-trial sees the TRIAL chip and band vanish] → a What's new card says why: the
  features are now free.
- [Nine surveys regain the badge when their grant expires, up to late January] → owner's decision;
  the trial's own end would have done the same.
- [`pro_required` can still be raised for `unbranded`-less paths?] → no API path checks anything
  but `api`, now free; the envelope stays for a future gate.
- [Dead tables for one release] → named in the follow-up task.

## Migration Plan

Deploy; no migration. Rollback is a revert. Follow-up issue: drop `EntitlementGrant` and
`GrantAllowance` once this release is live.
