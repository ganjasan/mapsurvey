# pro-help-channel Specification

## Purpose
TBD - created by archiving change paywall-payproglobal. Update Purpose after archive.
## Requirements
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

### Requirement: The form is the Project enquiry, open to every workspace
`/org/<slug>/help/` SHALL render the request form, headed "Run a project with us", for every
member of the organisation whatever its plan. It SHALL say in one line what a Project covers:
the proposal built with the creator, the engagement run together, the final report, and the
workspace and its data handed to their client at the end. It SHALL link to `/services/`, SHALL
carry no Pro mark and SHALL say nothing about a trial. Non-members SHALL get HTTP 403.

#### Scenario: Free member opens the page
- **WHEN** an editor of a Free organisation opens `/org/<slug>/help/`
- **THEN** the form is rendered under "Run a project with us", with no Pro mark and no Upgrade link

#### Scenario: Free member submits
- **WHEN** a member of a Free organisation submits a valid request
- **THEN** a `ProHelpRequest` row is stored and the page confirms receipt

#### Scenario: Outsider
- **WHEN** a user who is not a member of the organisation opens or POSTs to the page
- **THEN** the response is HTTP 403 and nothing is stored

### Requirement: The menu offers the Project beside free support
Every menu entry SHALL link to `/org/<slug>/help/` (the "?" menu, the account menus of both base
templates) as "Run a project with us" without a Pro mark, and SHALL sit below a free
entry "Suggest an idea or report a bug", which opens the support chat (`openSupportChat(event,
{topic: 'feature_request'})`) or, without the chat, the support e-mail.

#### Scenario: Menu on a Free workspace
- **WHEN** a member of a Free workspace opens the "?" menu
- **THEN** "Suggest an idea or report a bug" is listed, followed by "Run a project with us", neither with a Pro mark

#### Scenario: Ideas stay free
- **WHEN** a member of a Free workspace clicks "Suggest an idea or report a bug"
- **THEN** the support chat opens with the topic set, and no Pro refusal is shown

