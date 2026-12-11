## MODIFIED Requirements

### Requirement: Operator entry is opened from Responses by editors of a Pro workspace
The Responses page SHALL offer *Enter a response* to members with the `editor` role or above on
the survey, without a Pro mark. The entry header and every entry URL SHALL be gated by the feature
`operator_entry` on the organisation that owns the survey, which every plan includes
(`for_organization(org).has('operator_entry')`); creating an operator session SHALL count nothing.
When a plan lacks the feature the control SHALL render disabled and the entry URLs SHALL answer the
standard feature refusal; sessions entered earlier SHALL remain.

#### Scenario: Editor of a Free workspace opens the form
- **WHEN** an `editor` of a Free organisation clicks *Enter a response* on Responses and submits the entry header
- **THEN** the first section renders, the control carries no Pro mark, and no grant or counter is written

#### Scenario: Viewer cannot enter
- **WHEN** a `viewer` requests the entry header URL
- **THEN** the response is 403

#### Scenario: Closed survey accepts entries
- **WHEN** an editor opens the entry header of a `closed` survey
- **THEN** the header renders — a closed survey is where sheets get entered
