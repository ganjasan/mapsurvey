# Billing (PayPro Global) and plans

Moved verbatim from `CLAUDE.md` (change `claude-md-diet`). `CLAUDE.md` keeps the one-line rules; this file keeps the detail. Update it in the PR that changes the behaviour.

**Billing — Pro on PayPro Global (`billing/`, change `paywall-payproglobal`, #268)**: PayPro is the
Merchant of Record; we own the checkout link out (`billing/checkout.py`, the ONLY place a PayPro URL
is built, with `x-org_id/x-user_id/x-plan/x-nonce` and `ipn-domain`), the webhook in
(`POST /billing/ipn/` → `billing/ipn.py`: verify source IP + SHA256 `SIGNATURE` + MD5 `HASH` over the
RAW strings, store once in `BillingEvent`, apply the state machine to `Subscription`) and the
entitlement (`billing.entitlements.for_organization(org)` — Pro while `now < current_period_end` in
active/past_due/suspended/terminated, never after refund/chargeback/finish). **One grant path**: only
the webhook view writes `Subscription.status`/`current_period_end`; the return page polls, the
billing-page API actions (`billing/ppg.py`, shown only when `PPG_API_SECRET_KEY` is set) ask PayPro
and wait for the webhook. Features are the registry in `billing/features.py` (`unbranded`,
`pro_help`); gate with `require_feature` / `{% has_feature org "key" as x %}`, never a column.
`survey/ai/quota.py::check_quota` reads the same entitlement. `PPG_PRODUCTS` empty = nothing sold
(rollback). Test-mode webhooks are applied only where `PPG_ACCEPT_TEST_IPN` is true (previews). The
badge partial and `public_results.html` honour `show_branding` only under `unbranded`; the settings
form disables the switch otherwise. Setup checklist, env vars and the PayPro email:
`billing/README.md`. Reference digest of PayPro's docs lives outside the repo (local skill
`payproglobal`). Tests: `./run_tests.sh billing` — one module per capability, `billing/tests/test_<capability>.py` ↔
the spec of the same name (the rule proposed for `survey` in #273); payload and subscription
builders in `billing/tests/helpers.py`.

**Plans since change `open-features-drop-trial` (#823, owner 2026-12-11)**: the free-plan response
limit (50 per survey from 12 January 2027, `survey/limit_announcement.py` and its follow-up) is the
paywall. Every feature but `unbranded` and `pro_help` is on BOTH plans (`EVERY_PLAN` in
`billing/features.py`); their gates stay (`require_feature`, `api.gates`, `reports.gate`, the sites,
map-style, budget and operator-entry checks all ask `Entitlements.has`) so a future plan rule is one
registry line. `pro_help` is the owner's full support (building the survey, reaching respondents,
the final report). **The Pro trial is gone** — no claim, no counting, no mails, no `billing/trial.py`.
Its `EntitlementGrant`/`GrantAllowance` rows stay read-only for one release: a live grant only makes
`Entitlements.covers(key)` true, which keeps a badge switched off under it off until `expires_at`.
Nothing creates a grant; a follow-up drops the tables. **Every Pro-only control carries
`{% pro_badge org "key" %}`** (`billing/_pro_badge.html`, `css/pro_badge.css`, violet `--pro`
tokens — teal is for actions): `plan` or `locked`; it renders nothing for a feature on the free
plan; never hand-write a Pro label. The sidebar carries no Pro marks.
`pro_help` is "Our full support: building the survey, reaching respondents and the final report",
listed in every menu below a free "Suggest an idea or report a bug" (`billing/_help_entries.html`).
The webhook still owns `Subscription`. **Two questions on `Entitlements`**: `has(key)` = the PLAN
includes it (every gate, plan cards, `is_pro`, lapse task); `covers(key)` = `has` or held by a live
grant — what `{% has_feature %}` answers. Nothing is counted anywhere.

