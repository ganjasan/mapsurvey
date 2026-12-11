# expert-help-service Specification

## Purpose
TBD - created by archiving change expert-help-service-page. Update Purpose after archive.
## Requirements
### Requirement: Public expert-help service page

The system SHALL serve a public page at `/services/` that describes the **Project**: a participation
project run with the Mapsurvey team. The page SHALL render for anonymous visitors, extend the
landing layout, and walk through the project in order: send the tender and get a demo for the
proposal (free), win the project, run the engagement together, prepare the final report, and hand
the workspace with all its data to the client. It SHALL say that a Project is priced per project
and link to `/pricing/` for the figure, SHALL say that teams who run surveys themselves can stay
on Free or take Pro, and SHALL provide a call-to-action linking to `/demo/?src=services`. It SHALL
state no price figure. The path SHALL be allowed in `robots.txt`.

#### Scenario: Anonymous visitor loads the services page

- **WHEN** an unauthenticated visitor requests `/services/`
- **THEN** the response is HTTP 200 with the headline "Run your engagement project with us", the
  steps from the tender to the handoff, the link to `/pricing/` and the call-to-action to
  `/demo/?src=services`
- **AND** the page contains no `$`

#### Scenario: Page is crawlable

- **WHEN** a crawler fetches `/robots.txt`
- **THEN** `/services/` is present as an `Allow` entry.

