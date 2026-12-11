# api-pro-gate Specification

## Purpose
The `api` Pro feature and where it is checked: at the resource, per request, on the organisation that owns the object — never at token issue — so a lapsed subscription stops access without revoking anything and renewal brings the same token back.
## Requirements
### Requirement: `api` is a Pro feature in the registry
`billing/features.py` SHALL define the feature `api` for `PLAN_FREE` and `PLAN_PRO`: the REST API,
the MCP server and personal tokens are available on every plan. No other column or flag SHALL
decide API entitlement.

#### Scenario: Registry
- **WHEN** `features_for_plan(PLAN_PRO)` and `features_for_plan(PLAN_FREE)` are read
- **THEN** `api` is in both

### Requirement: Pro is checked at the resource, per request, on the owning organisation
`require_pro_api(principal, organization)` SHALL consult
`billing.entitlements.for_organization(organization)` on every call: when the plan includes `api`
(`has("api")`) the call proceeds and nothing is counted; otherwise it SHALL raise
`403 {"error": "pro_required", "organization": <slug>, "upgrade_url": <billing page>}`. The
organisation SHALL be the one that owns the object the request is about (`survey.organization`),
never the token's user or binding. Token issuance and validation SHALL NOT depend on plan. MCP tool
calls reach this gate through `api.v1.deps`. Listings that hide workspaces (`pro_organizations`)
SHALL admit a workspace whose plan includes `api`.

#### Scenario: Free workspace survey
- **WHEN** a token is used on a survey owned by a Free workspace
- **THEN** the call succeeds within the token's role and scopes, and no grant or counter is written

#### Scenario: Free collaborator on a Pro survey
- **WHEN** a user whose own workspace is Free, but who is an editor collaborator on a Pro workspace's survey, uses their token on that survey
- **THEN** the call is allowed within the editor role

#### Scenario: Subscription lapses
- **WHEN** `current_period_end` passes between two calls with the same token
- **THEN** both calls succeed and the token row is unchanged

#### Scenario: Refusal envelope without a trial
- **WHEN** the registry is changed so that a plan lacks `api` and a token is used on that plan's survey
- **THEN** the response is `403 pro_required` naming the workspace and carrying no `trial` member

### Requirement: Mixed-workspace listings
`gates.pro_organizations(principal)` SHALL return the principal's organisations holding `api` and the count of those that do not, so a list endpoint can return `hidden_by_plan`. Minting a personal token SHALL be allowed on Free with a note on the page; `/api/v1/me` SHALL be allowed on Free.

#### Scenario: One Pro, two Free
- **WHEN** a member of one Pro and two Free workspaces calls `pro_organizations()`
- **THEN** the Pro workspace is returned and `hidden_by_plan == 2`

