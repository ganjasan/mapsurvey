## REMOVED Requirements

### Requirement: The form is a Pro feature; Free organisations see the offer
**Reason**: Support is now the Project, sold after a conversation (#827); the form is how a
workspace asks for one, so it is open to every workspace.
**Migration**: None. Existing `ProHelpRequest` rows stay.

### Requirement: The service is named by what the creator gets, beside free support
**Reason**: The `pro_help` feature and its label are retired; the entry is the Project enquiry.
**Migration**: None.

## ADDED Requirements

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
