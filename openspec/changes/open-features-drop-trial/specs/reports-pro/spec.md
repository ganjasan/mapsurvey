## MODIFIED Requirements

### Requirement: Writing a report needs the Reports feature
The system SHALL let a member create a report, add, change, reorder or delete a block, change a
report's settings, publish it, import one or copy one when the report's workspace has the `reports`
feature by its plan; every plan includes it. Nothing SHALL be counted. A write from a workspace
whose plan lacks the feature SHALL be refused with the upgrade page and SHALL change nothing.

#### Scenario: A Free workspace
- **WHEN** an editor of a Free workspace adds a block and publishes the report
- **THEN** the block is added, the report is published, and no grant or counter is written

#### Scenario: A Pro workspace
- **WHEN** an editor of a Pro workspace adds a block
- **THEN** the block is added
