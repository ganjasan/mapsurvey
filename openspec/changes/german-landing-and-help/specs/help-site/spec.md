## ADDED Requirements

### Requirement: German locale
The help site SHALL offer a German locale at `/de/` with every hand-written page translated; the generated API and MCP tool references SHALL stay English and be served under `/de/` through the fallback. German pages SHALL link to German pages, SHALL name product controls by the label the German product UI shows, and the site's own components (feedback block, support line, "Open Mapsurvey") and sidebar group names SHALL be German on German pages. A page in a locale folder SHALL have an English page at the same path.

#### Scenario: German page
- **WHEN** `/de/how-to/embed-a-survey/` is opened on the built site
- **THEN** the page, the sidebar groups and the feedback block are German and its internal links start with `/de/`

#### Scenario: Generated reference under the German locale
- **WHEN** `/de/reference/api/` is opened
- **THEN** it shows the English reference with the "not translated" notice

### Requirement: Product links follow the creator's language
Links from the product into the help centre SHALL point at the locale of the active UI language when the help centre has that locale, and at the English pages otherwise.

#### Scenario: Creator working in German
- **WHEN** the help URLs are built with German active
- **THEN** the embedding link is `<HELP_SITE_URL>/de/how-to/embed-a-survey/`

#### Scenario: Creator working in French
- **WHEN** the help URLs are built with French active
- **THEN** the embedding link is `<HELP_SITE_URL>/how-to/embed-a-survey/`
