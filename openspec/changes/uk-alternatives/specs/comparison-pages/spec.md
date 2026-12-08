## ADDED Requirements

### Requirement: Senf and UK incumbent comparison pages
The system SHALL serve public comparison pages at `/alternatives/senf/`, `/alternatives/engagementhq/`,
`/alternatives/commonplace/` and `/alternatives/citizen-space/`, each built like the existing
`/alternatives/` pages: an alternative-intent title and H1 naming the vendor, a "what changes for you"
section, the side-by-side table rendered from the vendor registry, a "when <vendor> may fit better"
list, the founder contact block and a FAQ. Each page SHALL carry a canonical URL of its own path, be
listed in `sitemap.xml` through the landing registry, link up to `/participatory-mapping-tools/` in
its body and its BreadcrumbList JSON-LD, and carry `utm_source=comparison` with a page-specific
`utm_medium` on its registration CTA. The pages SHALL contain no price figure for the vendor and no
EU or UK hosting claim for Mapsurvey. The Senf page SHALL compete on the free plan that publishes a
live survey and the flat workspace price, not on drawing.

#### Scenario: Each page renders its vendor
- **WHEN** an anonymous visitor requests `/alternatives/senf/`, `/alternatives/engagementhq/`, `/alternatives/commonplace/` and `/alternatives/citizen-space/`
- **THEN** each returns 200 with its vendor's name in the H1, a `table.cmp` whose vendor column is that vendor's registry row, a canonical `https://mapsurvey.org<path>`, `href="/participatory-mapping-tools/"`, and a registration link containing `utm_source=comparison`

#### Scenario: Discoverable and linked
- **WHEN** `/sitemap.xml`, the landing footer and `/participatory-mapping-tools/` are rendered
- **THEN** each of the four paths appears in the sitemap, the footer links them, and the market guide's comparison links include them; `/for-consultants/` links `/alternatives/senf/`

### Requirement: German versions of the new comparison pages
Each of the four pages SHALL have a German version at `/de/<path>`, listed in
`marketing_locales.TRANSLATED_PAGES['de']`, with every template, FAQ, breadcrumb and registry string
translated in the `de` catalog.

#### Scenario: German page renders in German
- **WHEN** `/de/alternatives/senf/` is requested
- **THEN** it returns 200 with `<html lang="de">`, a German H1, and the English page carries a `hreflang="de"` alternate pointing to it
