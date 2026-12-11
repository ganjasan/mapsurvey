# plan-entitlements Specification

## Purpose
TBD - created by archiving change paywall-payproglobal. Update Purpose after archive.
## Requirements
### Requirement: Entitlements come from one function over stored subscriptions
`billing.entitlements.for_organization(org)` SHALL return the organisation's plan (`free` or
`pro`), state, `until` and the set of features its plan enables, computed solely from the
organisation's current `Subscription` row, its live `EntitlementGrant` rows and the feature
registry. `has(key)` SHALL answer from the plan alone and SHALL be what every gate asks.
`covers(key)` SHALL be true when `has(key)` is, or when a live grant (not revoked, `starts_at <= now
< expires_at`) holds an allowance row for `key`; it SHALL be read only where a state set earlier is
rendered. No PayPro API or network call SHALL occur, and nothing SHALL be counted.

#### Scenario: Organisation without subscription
- **WHEN** an organisation has no `Subscription` and no grant
- **THEN** plan is `free`, state `none`, `until` is `None`, `has('api')` is true and `has('unbranded')` is false

#### Scenario: Active Pro
- **WHEN** the current subscription is `active` with `current_period_end` in the future
- **THEN** plan is `pro`, state `active`, and features contains `unbranded` and `api`

#### Scenario: A live grant keeps a badge off
- **WHEN** a Free organisation holds a live grant with an `unbranded` allowance row
- **THEN** `has('unbranded')` is false and `covers('unbranded')` is true; after `expires_at` `covers('unbranded')` is false

### Requirement: Access survives suspension and termination until the paid period ends
The organisation SHALL be Pro while `now < current_period_end` in states `active`, `past_due`,
`suspended` and `terminated`, and SHALL NOT be Pro in states `finished`, `refunded`,
`charged_back`, or once `current_period_end` has passed in any state.

#### Scenario: Cancelled but paid up
- **WHEN** status is `terminated` and `current_period_end` is 10 days ahead
- **THEN** plan is `pro` with state `cancelling` and `until` equal to the period end

#### Scenario: Period elapsed
- **WHEN** status is `suspended` and `current_period_end` was yesterday
- **THEN** plan is `free` with state `lapsed`

#### Scenario: Refunded
- **WHEN** status is `refunded` even with a future `current_period_end` stored earlier
- **THEN** plan is `free`

### Requirement: Features are declared in a registry, not in columns
Plan capabilities SHALL be declared in `billing/features.py` as named entries mapping a feature
key to the plans that include it and a human label. Adding a feature SHALL require only a new
registry entry. The registry SHALL contain `unbranded` for plan `pro` only, and `api`,
`operator_entry`, `map_styles`, `sites`, `budget_map` and `reports` for plans `free` and `pro`.
Hands-on help is the Project, sold after a conversation, and SHALL NOT be a registry feature. The
registry SHALL hold no trial allowances.

#### Scenario: Registry drives the feature set
- **WHEN** a new key `custom_domain` is added to the registry for plan `pro`
- **THEN** `for_organization(pro_org).features` contains `custom_domain` without any migration or model change

#### Scenario: Opened features are on the free plan
- **WHEN** `features_for_plan('free')` is read
- **THEN** it contains `api`, `operator_entry`, `map_styles`, `sites`, `budget_map` and `reports`, and not `unbranded`

#### Scenario: Pro adds only the unbranded survey
- **WHEN** `features_for_plan('pro') - features_for_plan('free')` is read
- **THEN** it is exactly `{'unbranded'}`

### Requirement: Views and templates gate on features through shared helpers
A view decorator `require_feature(key)` SHALL return HTTP 403 with an upgrade hint for
authenticated members of an organisation whose plan lacks `key` (`has(key)` false), and a template
tag `{% has_feature org "key" as var %}` SHALL expose `covers(key)` to templates, which render
states set earlier. Controls that offer a new use SHALL be decided by `has`. The refusal page SHALL
say nothing about a trial.

#### Scenario: Decorator blocks a Free organisation
- **WHEN** a member of a Free organisation requests a view decorated with `require_feature("unbranded")`
- **THEN** the response is HTTP 403, its body links to the billing page and contains no "trial"

#### Scenario: Decorator admits an opened feature
- **WHEN** a member of a Free organisation requests a view decorated with `require_feature("operator_entry")`
- **THEN** the view runs

#### Scenario: Template tag on a Pro organisation
- **WHEN** a template evaluates `has_feature` for a Pro organisation and `unbranded`
- **THEN** the variable is true

### Requirement: The AI quota seam reads entitlements
`survey.ai.quota.check_quota(organization, kind)` SHALL obtain `for_organization(organization)`
and SHALL return without raising for every plan in this change; it SHALL be the only place a
future generation limit is enforced.

#### Scenario: Free organisation generates
- **WHEN** `check_quota` is called for a Free organisation
- **THEN** it returns `None` and the entitlement lookup was performed

### Requirement: Lapsing is observed once
A nightly task SHALL find subscriptions whose entitlement turned `free` since the previous run,
emit `plan_lapsed` once per subscription, and send one "your Pro plan has ended" email to the
organisation's owners. Running the task twice SHALL NOT repeat either.

#### Scenario: Lapse detected
- **WHEN** the task runs the day after a suspended subscription's period end
- **THEN** `plan_lapsed` is emitted, one email per owner is sent, and `lapse_notified_at` is set

#### Scenario: Idempotent rerun
- **WHEN** the task runs again
- **THEN** nothing is emitted or sent for that subscription

### Requirement: Pro controls carry one mark from the registry
A template tag `{% pro_badge org "key" %}` SHALL render the one Pro mark next to a control gated on
a Pro-only registry feature, in one of two states: `plan` (the plan includes the feature) → a quiet
"Pro"; `locked` (otherwise) → a lock and "Pro" linking to the workspace's Plan & billing. An unknown
key SHALL raise under `DEBUG` and render nothing in production. The badge switch in survey settings
and the support entry points (help menu, account menu, the support page heading) SHALL use it; no
control of a feature on the free plan SHALL carry a Pro mark, and no template SHALL hand-write a
Pro label next to a gated control.

#### Scenario: Two states
- **WHEN** the tag is rendered for `unbranded` on a Pro workspace and on a Free one
- **THEN** it renders "Pro" and a locked "Pro" linking to Plan & billing respectively

#### Scenario: No mark on opened features
- **WHEN** Responses, the question modal, the question-type picker and the API & connections page render for a Free workspace
- **THEN** none carries a `data-pro-state` mark

