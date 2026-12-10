## MODIFIED Requirements

### Requirement: Overview empty state sells the next action
When the survey has zero responses in scope, the Overview pane SHALL replace KPI/feed content
with an empty state containing a share action and a respondent-preview action, and SHALL NOT render
zero-filled KPI cards. Empty sessions SHALL NOT be mentioned there (spec responses-empty-sessions).

#### Scenario: Zero responses
- **WHEN** a published survey with no sessions opens the Responses tab
- **THEN** the Overview shows the "No responses yet" state with Share and Preview actions

#### Scenario: Only empty sessions
- **WHEN** every one of 12 sessions in scope is empty
- **THEN** the Overview shows the "No responses yet" state with Share and Preview actions and no
  line about the 12 sessions
