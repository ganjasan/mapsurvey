# pro-help-channel Specification

## Purpose
TBD - created by archiving change paywall-payproglobal. Update Purpose after archive.
## Requirements
### Requirement: The form is a Pro feature; Free organisations see the offer
`/org/<slug>/help/` SHALL render the request form for members of organisations whose plan includes
`pro_help`. For members of other organisations it SHALL render the service description with, for
the owner or an admin, an Upgrade link to Plan & billing, and for other members an "ask your
organisation owner" note; it SHALL say nothing about a trial. It SHALL reject POSTs from
organisations whose plan lacks `pro_help` with HTTP 403 and store nothing.

#### Scenario: Pro member opens the page
- **WHEN** an editor of a Pro organisation opens `/org/<slug>/help/`
- **THEN** the request form is rendered

#### Scenario: Free owner opens the page
- **WHEN** the owner of a Free organisation opens the page
- **THEN** the service description and the Upgrade link are rendered, no form, and no "trial"

#### Scenario: Free POST
- **WHEN** a member of a Free organisation POSTs to the page
- **THEN** the response is HTTP 403 and nothing is stored

### Requirement: A request records what is needed to act on it
The form SHALL collect `kind` (consulting / analysis / report / other), an optional survey of the
organisation, a message (required, max 5000 characters) and a preferred contact (email prefilled
from the user, editable), and SHALL store a `ProHelpRequest` with organisation, requesting user,
these fields and `created_at`.

#### Scenario: Valid submission
- **WHEN** a Pro member submits kind `report`, survey X and a message
- **THEN** a `ProHelpRequest` row exists with those values and the page confirms receipt

#### Scenario: Survey from another organisation
- **WHEN** the submitted survey id belongs to a different organisation
- **THEN** validation fails and nothing is stored

### Requirement: Requests reach the team and the requester is acknowledged
On submission the system SHALL send, outside the request cycle, one email to `CONTACT_EMAIL`
containing the organisation, requester, kind, survey, message and an admin link, and one
confirmation email to the preferred contact. A failed send SHALL be retried and SHALL not lose
the stored request.

#### Scenario: Mail sent
- **WHEN** a request is stored
- **THEN** a task is enqueued that sends the two emails

#### Scenario: Transport failure
- **WHEN** the mail backend raises
- **THEN** the task retries and the `ProHelpRequest` row remains

### Requirement: Requests are measured
Storing a request SHALL emit the PostHog event `pro_help_requested` with `org_id`, `kind` and
whether a survey was attached, keyed on the requester.

#### Scenario: Event emitted
- **WHEN** a request is stored
- **THEN** `pro_help_requested` is emitted once

### Requirement: The service is named by what the creator gets, beside free support
The `pro_help` feature label SHALL be "Our full support: building the survey, reaching respondents
and the final report" (one registry string, `billing/features.py`, followed by the plan cards, Plan
& billing, `/pricing/`, the landings and the help centre). Every menu entry point to
`/org/<slug>/help/` (the "?" menu, the account menus of both base templates) SHALL carry
`{% pro_badge org "pro_help" %}`, and SHALL sit below a free entry "Suggest an idea or report a bug"
without a Pro mark, which opens the support chat (`openSupportChat(event, {topic:
'feature_request'})`) or, without the chat, the support e-mail. The help page SHALL say in one line
what the support covers: building the survey with the creator, getting it to respondents, and the
final report when it closes.

#### Scenario: Menu on a Free workspace
- **WHEN** a member of a Free workspace opens the "?" menu
- **THEN** "Suggest an idea or report a bug" is listed without a Pro mark, followed by the support entry with the locked Pro mark

#### Scenario: Ideas stay free
- **WHEN** a member of a Free workspace clicks "Suggest an idea or report a bug"
- **THEN** the support chat opens with the topic set, and no Pro refusal is shown

