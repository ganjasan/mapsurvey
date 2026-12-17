## ADDED Requirements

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
