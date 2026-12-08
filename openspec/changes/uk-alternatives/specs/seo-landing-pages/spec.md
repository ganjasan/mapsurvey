## MODIFIED Requirements

### Requirement: Social Pinpoint comparison page
The system SHALL serve a public comparison page at `/alternatives/social-pinpoint/` following the
`maptionnaire_alternative` pattern, including a "being fair" section. The page SHALL name the vendor
by its current trading name, Open Point, and say that it was formerly Social Pinpoint, in its title,
H1, meta description and breadcrumb; the URL stays `/alternatives/social-pinpoint/`.

#### Scenario: Page renders with comparison positioning
- **WHEN** any visitor navigates to `/alternatives/social-pinpoint/`
- **THEN** the system responds `200` with "Open Point alternative" positioning that also names "Social Pinpoint", and canonical `https://mapsurvey.org/alternatives/social-pinpoint/`

#### Scenario: Factual accuracy of competitor claims
- **WHEN** the page states competitor limitations
- **THEN** claims SHALL match the vendor registry (e.g. "pin a comment on the map; line or area drawing not published" — not "cannot do lines") and include a "when they may fit better" section

#### Scenario: UTM-tagged CTA
- **WHEN** the page is rendered
- **THEN** the primary CTA carries `utm_source=comparison` with `utm_medium=social_pinpoint_alt`
