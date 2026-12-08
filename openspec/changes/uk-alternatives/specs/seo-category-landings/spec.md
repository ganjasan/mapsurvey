## MODIFIED Requirements

### Requirement: Click-through titles and descriptions
The title of each of the four category pages and of `/alternatives/social-pinpoint/` SHALL start with the page's head term and name a hook (price, free, open source or map drawing) before the brand; the meta description SHALL be at most 160 characters and SHALL name the map input and the price or the free tier. The head term of `/alternatives/social-pinpoint/` is "Open Point Alternative".

#### Scenario: Social Pinpoint alternative title
- **WHEN** `/alternatives/social-pinpoint/` is rendered
- **THEN** its `<title>` starts with "Open Point Alternative", names "Social Pinpoint" and mentions drawing routes or areas, and its meta description mentions pins and quote-only pricing

#### Scenario: Category page description length
- **WHEN** any of the four category pages is rendered
- **THEN** its meta description is at most 160 characters long

### Requirement: Registry freshness after a content rewrite
When a landing's body is materially rewritten, its registry entry's `lastmod` SHALL be set to the ship date and its FAQ SHALL be rewritten to answer that page's variant queries; the sitemap SHALL reflect the new `lastmod`.

#### Scenario: Sitemap carries the new date
- **WHEN** `/sitemap.xml` is fetched
- **THEN** the entries of the four category pages and `/alternatives/social-pinpoint/` carry the `lastmod` of their registry entry, and none of them is earlier than `2026-10-06`

#### Scenario: FAQ answers a variant query
- **WHEN** `/community-engagement-platform/` is rendered
- **THEN** its FAQ contains a question about the cost of a community engagement platform whose answer names the Pro price, and `/public-consultation-software/` contains a question naming council consultation software

## ADDED Requirements

### Requirement: Council consultation section
`/public-consultation-software/` SHALL carry a section addressed to councils choosing consultation software, with a heading containing "council consultation", which links to `/alternatives/citizen-space/`, `/alternatives/commonplace/` and `/alternatives/engagementhq/`.

#### Scenario: Section links the UK comparison pages
- **WHEN** `/public-consultation-software/` is rendered
- **THEN** it contains an `h2` with "council consultation" (any case) and links to the three UK comparison pages
