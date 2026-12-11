## MODIFIED Requirements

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
- **THEN** plan is `free`, state `none`, `until` is `None`, `has('api')` is true and `has('unbranded')` and `has('pro_help')` are false

#### Scenario: Active Pro
- **WHEN** the current subscription is `active` with `current_period_end` in the future
- **THEN** plan is `pro`, state `active`, and features contains `unbranded`, `pro_help` and `api`

#### Scenario: A live grant keeps a badge off
- **WHEN** a Free organisation holds a live grant with an `unbranded` allowance row
- **THEN** `has('unbranded')` is false and `covers('unbranded')` is true; after `expires_at` `covers('unbranded')` is false

### Requirement: Features are declared in a registry, not in columns
Plan capabilities SHALL be declared in `billing/features.py` as named entries mapping a feature
key to the plans that include it and a human label. Adding a feature SHALL require only a new
registry entry. The registry SHALL contain `unbranded` and `pro_help` for plan `pro` only, and
`api`, `operator_entry`, `map_styles`, `sites`, `budget_map` and `reports` for plans `free` and
`pro`. The registry SHALL hold no trial allowances.

#### Scenario: Registry drives the feature set
- **WHEN** a new key `custom_domain` is added to the registry for plan `pro`
- **THEN** `for_organization(pro_org).features` contains `custom_domain` without any migration or model change

#### Scenario: Opened features are on the free plan
- **WHEN** `features_for_plan('free')` is read
- **THEN** it contains `api`, `operator_entry`, `map_styles`, `sites`, `budget_map` and `reports`, and neither `unbranded` nor `pro_help`

### Requirement: Views and templates gate on features through shared helpers
A view decorator `require_feature(key)` SHALL return HTTP 403 with an upgrade hint for
authenticated members of an organisation whose plan lacks `key` (`has(key)` false), and a template
tag `{% has_feature org "key" as var %}` SHALL expose `covers(key)` to templates, which render
states set earlier. Controls that offer a new use SHALL be decided by `has`. The refusal page SHALL
say nothing about a trial.

#### Scenario: Decorator blocks a Free organisation
- **WHEN** a member of a Free organisation requests a view decorated with `require_feature("pro_help")`
- **THEN** the response is HTTP 403, its body links to the billing page and contains no "trial"

#### Scenario: Decorator admits an opened feature
- **WHEN** a member of a Free organisation requests a view decorated with `require_feature("operator_entry")`
- **THEN** the view runs

#### Scenario: Template tag on a Pro organisation
- **WHEN** a template evaluates `has_feature` for a Pro organisation and `unbranded`
- **THEN** the variable is true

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

## REMOVED Requirements

### Requirement: Navigation carries a lock, not a Pro label
**Reason**: Every navigation item now leads to a feature on the free plan; `{% pro_nav_mark %}` is deleted.
**Migration**: None.
