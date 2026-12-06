## MODIFIED Requirements

### Requirement: The sitemap lists the Russian homepage with its alternates
`/sitemap.xml` SHALL declare the `xhtml` namespace and SHALL list every language version of the homepage and of every translated marketing page as an entry of its own; each of those entries SHALL carry `xhtml:link` alternates matching the page's `hreflang` links. `/robots.txt` SHALL allow `/ru/` and `/de/`.

#### Scenario: Homepage versions in the sitemap
- **WHEN** `/sitemap.xml` is fetched
- **THEN** it contains a `<loc>` for `/`, `/de/` and `/ru/`, each with `xhtml:link rel="alternate"` entries for `en`, `de`, `ru` and `x-default`

#### Scenario: A translated landing in the sitemap
- **WHEN** `/sitemap.xml` is fetched
- **THEN** it contains `<loc>` entries for `/for-planners/` and `/de/for-planners/`, each with `en`, `de` and `x-default` alternates and the landing's `lastmod`

#### Scenario: Translated content in the sitemap
- **WHEN** `/sitemap.xml` is fetched and one published story has a German translation while another has none
- **THEN** the first has entries for both its English and German URL with `en`, `de` and `x-default` alternates, and the second has its English entry only

#### Scenario: Robots allows the translated pages
- **WHEN** `/robots.txt` is fetched
- **THEN** it contains `Allow: /ru/` and `Allow: /de/`
