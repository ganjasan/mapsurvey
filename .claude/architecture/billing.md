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
and wait for the webhook. Features are the registry in `billing/features.py` (`unbranded` is the
only Pro-only one); gate with `require_feature` / `{% has_feature org "key" as x %}`, never a column.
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
paywall. Every feature but `unbranded` is on BOTH plans (`EVERY_PLAN` in
`billing/features.py`); their gates stay (`require_feature`, `api.gates`, `reports.gate`, the sites,
map-style, budget and operator-entry checks all ask `Entitlements.has`) so a future plan rule is one
registry line. **The Pro trial is gone** — no claim, no counting, no mails, no `billing/trial.py`.
Its `EntitlementGrant`/`GrantAllowance` rows stay read-only for one release: a live grant only makes
`Entitlements.covers(key)` true, which keeps a badge switched off under it off until `expires_at`.
Nothing creates a grant; a follow-up drops the tables. **Every Pro-only control carries
`{% pro_badge org "key" %}`** (`billing/_pro_badge.html`, `css/pro_badge.css`, violet `--pro`
tokens — teal is for actions): `plan` or `locked`; it renders nothing for a feature on the free
plan; never hand-write a Pro label. The sidebar carries no Pro marks.

**Free, Pro and Project (change `free-pro-project-plans`, #827, owner 2026-12-11)**: the
planning-firm playbook of epic #801. **Free** wins the project (every feature, 50 responses per
survey); **Pro** ($49/$490, PayPro, unchanged) is running surveys yourselves: every response and
`unbranded`, NO hands-on help; **Project** (from $1,500) is run with the team: free demo from the
tender, the engagement, the final report, and the workspace + data handed to the client. Project
is sold after a conversation and is NOT a plan code: the workspace gets Pro by hand (comped
`Subscription`, like the academic programme). `pro_help` was deleted from the registry; the form at
`/org/<slug>/help/` ("Run a project with us", `ProHelpRequest`, event `pro_help_requested` kept)
is open to every member of every workspace and sits in every menu below a free "Suggest an idea
or report a bug" (`billing/_help_entries.html`), with no Pro mark. Every price figure (Pro and
Project) lives in `survey/plans.py` only (change ai-readability, #837): the cards render it with
`{% plan_price %}`, and the JSON-LD, `/llms.txt` and `/pricing.md` read the same module. The cards, `/pricing/`, landings and help pages
describe Free with no date; the 12 January 2027 date stays in the announcement, Terms and the
free-plan-limit help page. Academic work: Pro free under the programme; non-profits: Pro at a price by agreement, from $0.
The webhook still owns `Subscription`. **Two questions on `Entitlements`**: `has(key)` = the PLAN
includes it (every gate, plan cards, `is_pro`, lapse task); `covers(key)` = `has` or held by a live
grant — what `{% has_feature %}` answers. Nothing is counted anywhere.

