# respondent-abuse-report Specification

## Purpose
TBD - created by archiving change phishing-content-review. Update Purpose after archive.
## Requirements
### Requirement: Respondent pages carry a safety notice and a report link

Every respondent-facing survey page (section pages and the thanks page) SHALL render a footer line stating that passwords and card numbers must never be entered in a Mapsurvey survey, followed by a "Report this survey" link to `/surveys/<uuid>/report/`. The notice SHALL be translatable and SHALL NOT be removable by the creator.

#### Scenario: Notice is present on a section page

- **WHEN** a respondent opens any section of a published survey
- **THEN** the page SHALL contain the safety notice and a link to the report page for that survey

#### Scenario: Notice is present on the thanks page

- **WHEN** a respondent reaches the thanks page
- **THEN** the page SHALL contain the safety notice and the report link

### Requirement: Reporting a survey opens a review without holding it

`/surveys/<uuid>/report/` SHALL render a form with a reason, one of `phishing`, `scam`, `illegal`, `child_abuse`, `harassment`, `personal_data`, `other` in that order, each with a translatable label, and an optional message of at most 500 characters. A valid POST SHALL create a `ContentReview` with `source='report'` and `status='reported'` for the canonical survey (or increment `report_count` on an existing open review for that survey), write an `AbuseEvent` with `defense='content_screen'` and `detail` starting with `report survey=<id>`, and send the owner notice. A report SHALL NOT change what respondents see. The endpoint SHALL be limited to 3 POSTs per client IP per hour, failing open if the cache is unreachable, and SHALL respond with a neutral thank-you page in every accepted case.

#### Scenario: First report creates a reported review and mails the owner

- **WHEN** a visitor submits a report with reason `phishing` for a survey with no open review
- **THEN** a `ContentReview` with `source='report'`, `status='reported'` and `report_count=1` SHALL exist for the canonical survey
- **AND** one owner notice SHALL be sent
- **AND** the survey SHALL still serve to respondents

#### Scenario: Repeated reports do not repeat the mail

- **WHEN** a second report arrives for a survey that already has a `pending` or `reported` review
- **THEN** that review's `report_count` SHALL increase by one
- **AND** no additional email SHALL be sent

#### Scenario: Rate limit

- **WHEN** a client IP submits a fourth report within an hour
- **THEN** the response SHALL be HTTP 429
- **AND** no review row SHALL be created or updated

#### Scenario: Reports on unknown or draft surveys reveal nothing

- **WHEN** the report URL names a UUID that does not exist or belongs to a draft
- **THEN** the response SHALL be 404, identical to the survey entry page's response

#### Scenario: All seven reasons are offered

- **WHEN** a visitor opens the report page of a published survey
- **THEN** the form SHALL offer exactly the reasons `phishing`, `scam`, `illegal`, `child_abuse`, `harassment`, `personal_data`, `other` in that order

### Requirement: Child-abuse reports are always escalated

A report with reason `child_abuse` SHALL produce an owner notice whose subject starts with `[URGENT]`. When such a report arrives for a survey that already has an open (`pending` or `reported`) review whose `note` does not start with `child_abuse:`, the system SHALL set the review note's reason prefix to `child_abuse` (preserving the earlier text after it), increment `report_count`, and send exactly one urgent notice even though a notice was sent before. Further `child_abuse` reports on a review already marked `child_abuse` SHALL only increment `report_count`.

#### Scenario: First report is child abuse

- **WHEN** a visitor submits a `child_abuse` report for a survey with no open review
- **THEN** one notice SHALL be sent whose subject starts with `[URGENT]`

#### Scenario: Child-abuse report on a survey already reported for scam

- **WHEN** a survey has a `reported` review with note starting `scam:` and a visitor submits a `child_abuse` report
- **THEN** the review note SHALL start with `child_abuse:`
- **AND** `report_count` SHALL increase by one
- **AND** exactly one additional notice SHALL be sent, with subject starting `[URGENT]`

#### Scenario: Repeated child-abuse reports do not repeat the mail

- **WHEN** a review note already starts with `child_abuse:` and another `child_abuse` report arrives
- **THEN** `report_count` SHALL increase by one
- **AND** no additional notice SHALL be sent

### Requirement: Bot-shaped reports are dropped silently

The survey report form (`/surveys/<uuid>/report/`) and the site report form (`/p/<slug>/report/`) SHALL render a hidden honeypot field named `website`, positioned off-screen and marked `aria-hidden`, `tabindex="-1"` and `autocomplete="off"`. A POST within the rate limit SHALL be dropped when the honeypot is non-blank or when the message contains a link (`http://`, `https://`, `www.` or `<a`, case-insensitive). The check SHALL run before form validation. A dropped POST SHALL answer the same thank-you page as an accepted report, SHALL NOT create or update a `ContentReview`, SHALL NOT send a notice, SHALL count against the per-IP report budget, and SHALL write one `AbuseEvent` with `defense='honeypot'` and `detail` of the form `report dropped survey=<id> why=<honeypot|link>` (`site=<id>` for a site report).

#### Scenario: Honeypot filled

- **WHEN** a POST to the report form of a published survey carries a non-blank `website` value
- **THEN** the response SHALL be the thank-you page with HTTP 200
- **AND** no `ContentReview` SHALL exist for the survey and no email SHALL be sent
- **AND** an `AbuseEvent` with `defense='honeypot'` and `detail` starting `report dropped survey=<id> why=honeypot` SHALL exist

#### Scenario: Link in the message

- **WHEN** a POST to the report form carries reason `phishing` and a message containing `https://`
- **THEN** the response SHALL be the thank-you page with HTTP 200
- **AND** no `ContentReview` SHALL exist and no email SHALL be sent
- **AND** an `AbuseEvent` with `detail` starting `report dropped survey=<id> why=link` SHALL exist

#### Scenario: Honeypot filled with an invalid reason

- **WHEN** a POST carries a non-blank `website` value and no valid reason
- **THEN** the response SHALL still be the thank-you page with HTTP 200, not the form with errors

#### Scenario: Dropped posts use the rate budget

- **WHEN** a client IP has sent three dropped posts within an hour and sends a fourth report
- **THEN** the response SHALL be HTTP 429

#### Scenario: Site report with a link

- **WHEN** a POST to `/p/<slug>/report/` of a published site carries a message containing `www.`
- **THEN** the response SHALL be the thank-you page, no `ContentReview` SHALL exist for the site and no email SHALL be sent

#### Scenario: A plain report still opens a review

- **WHEN** a POST carries a blank `website` and a message without a link
- **THEN** the report SHALL be handled as before: a `reported` review and one notice

