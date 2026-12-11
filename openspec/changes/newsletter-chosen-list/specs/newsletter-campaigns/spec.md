## ADDED Requirements

### Requirement: A campaign may go to a chosen list
A campaign with an empty recipient list SHALL go to every active account with a confirmed address that has not unsubscribed. A campaign with a recipient list SHALL go only to the listed accounts that also meet those rules.

#### Scenario: Listed and subscribed only
- **WHEN** a campaign lists two accounts, one of which has unsubscribed, and a third account exists
- **THEN** only the listed, subscribed account receives it

#### Scenario: No list means everyone
- **WHEN** a campaign has no recipient list
- **THEN** every confirmed, active, subscribed account receives it

### Requirement: Per-recipient lines
Each listed recipient MAY carry named values; `{key}` in the body SHALL be replaced by the recipient's value, HTML-escaped. A key the recipient has no value for SHALL become empty, never stay as literal `{key}`, and a paragraph left empty SHALL be dropped. The admin preview and test send SHALL use the first recipient with every value filled.

#### Scenario: Survey name is escaped
- **WHEN** a recipient's value quotes a survey name containing `<` and `>`
- **THEN** the email shows the escaped text and no raw markup

#### Scenario: Missing value
- **WHEN** a recipient has no value for a key used in its own paragraph
- **THEN** the email has neither the placeholder nor an empty paragraph

### Requirement: Replies reach a chosen address
A campaign with a Reply-To address SHALL send every email with that Reply-To header; without one, no Reply-To header is set.

#### Scenario: Reply-To set
- **WHEN** a campaign has Reply-To `founder@example.org`
- **THEN** each email carries `Reply-To: founder@example.org`
