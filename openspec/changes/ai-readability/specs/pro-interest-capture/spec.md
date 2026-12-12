## MODIFIED Requirements

### Requirement: Both marketing offers are reachable and crawlable

The system SHALL keep `/services/` crawlable and listed in `sitemap.xml`. `/pro/` SHALL stay
reachable from `/pricing/` and the landing plan cards ("Tell us what Pro should do next") and SHALL
NOT be disallowed in `robots.txt`, but since Pro is described on `/pricing/` it SHALL carry
`<meta name="robots" content="noindex, follow">` and SHALL NOT appear in `sitemap.xml`, so that
search engines and AI assistants read Pro's terms from `/pricing/` rather than from the
questionnaire.

#### Scenario: The questionnaire is reachable from pricing

- **WHEN** `/pricing/` is rendered
- **THEN** it contains a link to `/pro/`

#### Scenario: The questionnaire is not indexed

- **WHEN** `/pro/` is rendered
- **THEN** its head contains `<meta name="robots" content="noindex, follow">`
- **AND** `/sitemap.xml` does not contain `/pro/` and does contain `/services/`
- **AND** `/robots.txt` contains no `Disallow` entry covering `/pro/`
