## ADDED Requirements

### Requirement: The registration form asks how the creator heard about Mapsurvey
The registration form SHALL offer an optional question "How did you hear about Mapsurvey?" with
the fixed choices `search`, `ai`, `colleague`, `teacher`, `event`, `social`, `article` and
`other`, and a short free-text field that is kept only when the choice is `other`. Leaving the
question blank SHALL never block a registration. A registration that carries a workspace
invitation SHALL NOT show the question.

#### Scenario: Blank answer registers normally
- **WHEN** a visitor registers without answering the question
- **THEN** the account is created and its `SignupAttribution` row has empty `heard_from` and
  `heard_from_detail`

#### Scenario: A fixed choice is stored
- **WHEN** a visitor registers choosing "Teacher or course"
- **THEN** the creator's `SignupAttribution` row has `heard_from = "teacher"` and an empty
  `heard_from_detail`

#### Scenario: Other keeps its text, trimmed and capped
- **WHEN** a visitor registers choosing "Other" and typing "  a podcast about planning  "
- **THEN** the row has `heard_from = "other"` and `heard_from_detail = "a podcast about planning"`,
  and a longer text is cut to 200 characters

#### Scenario: Detail without Other is dropped
- **WHEN** a visitor chooses "Colleague or friend" and the detail field also holds text
- **THEN** the row has `heard_from = "colleague"` and an empty `heard_from_detail`

#### Scenario: An unknown value is refused, not stored
- **WHEN** a request posts a `heard_from` value that is not one of the choices
- **THEN** the form reports an error on that field and no account is created

#### Scenario: Invited sign-up does not see the question
- **WHEN** a visitor opens the registration form from a workspace invitation
- **THEN** the form does not render the question

### Requirement: The self-reported source reaches PostHog without the free text
The `creator_registered` event SHALL carry `heard_from` both as an event property and inside its
`$set_once` block, empty when the creator did not answer. `heard_from_detail` SHALL NOT be sent
to PostHog.

#### Scenario: Answer forwarded
- **WHEN** a creator registers choosing "AI assistant"
- **THEN** `creator_registered` carries `heard_from = "ai"` as an event property and in
  `$set_once`

#### Scenario: Free text stays home
- **WHEN** a creator registers choosing "Other" with a detail text
- **THEN** no property of `creator_registered` contains that text

### Requirement: The funnel dashboard shows the self-reported source
The staff funnel dashboard SHALL show recent registrations grouped by `heard_from` next to the
observed-source breakdown, with unanswered registrations grouped as "not answered".

#### Scenario: Breakdown renders
- **WHEN** a staff user opens the dashboard after creators answered the question
- **THEN** the page lists registration counts per self-reported choice and a "not answered" group
