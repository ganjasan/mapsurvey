## ADDED Requirements

### Requirement: Empty sessions are shown nowhere but the opens statistics

An empty session (someone opened the survey and answered nothing) SHALL count only as an open: in the Performance pane's funnel and breakdowns, in the tracked links' "started", and in the Engagement step "opened the survey" of reports and Data views. Everywhere a creator, a collaborator or the public reads responses it SHALL be absent: the Responses page (v2 and legacy — table, Overview KPIs, feeds, trend, language chart, Trash and its count, the per-session detail, which answers 404 for an empty session), the dashboard card count (labelled "responses"), the survey header count, the REST API and MCP response lists (there is no parameter that lists them), comment anchors (a thread cannot be opened on an empty session) and every data export. The survey backup archive (`survey.json` "data" mode) MAY keep them for a faithful round trip, since no surface shows them after an import either. There SHALL be no control that shows empty sessions.

#### Scenario: Responses never lists an empty session

- **WHEN** a survey has 5 non-deleted sessions of which 2 are empty and the creator opens Responses
- **THEN** the table lists 3 rows, the responses KPI and the tab badge read 3, and no line or control mentions the other 2

#### Scenario: Trash leaves empty sessions out

- **WHEN** an empty session and an answered session are deleted
- **THEN** Trash lists only the answered one and its count reads 1

#### Scenario: The dashboard card counts responses

- **WHEN** a survey has 4 answered sessions, 3 empty ones and 1 trashed answered one
- **THEN** its dashboard card reads "4 responses"

#### Scenario: The API lists responses only

- **WHEN** a survey has one empty and one answered session
- **THEN** `GET /surveys/{uuid}/responses` and the MCP `list_responses` tool return one item

#### Scenario: Opens still count

- **WHEN** 10 people open a survey and 4 of them answer
- **THEN** the Performance pane still counts 10 opens

## MODIFIED Requirements

### Requirement: Sequence numbers count responses only
The per-survey sequence number (`#N`) SHALL be the rank by start time among non-empty, non-deleted
sessions of the version scope, so the newest response carries the headline count.

#### Scenario: Numbers skip empty sessions
- **WHEN** sessions A (answered), B (empty), C (answered) started in that order
- **THEN** A is #1 and C is #2, and B is not listed

## REMOVED Requirements

### Requirement: Responses hides empty sessions by default
**Reason**: Owner decision 2026-12-10: empty sessions are never shown, so there is no default and no choice to remember.
**Migration**: Replaced by "Empty sessions are shown nowhere but the opens statistics". The `rv2_show_empty` cookie is ignored.

### Requirement: The headline states both numbers and offers the toggle
**Reason**: Owner decision 2026-12-10: empty sessions count only as opens, which the Performance pane shows; the "N opened without answering" line and its Show/Hide control are removed.
**Migration**: None; opens are read on the Performance pane.
