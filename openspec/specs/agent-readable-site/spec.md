# agent-readable-site Specification

## Purpose
What AI agents and crawlers read about Mapsurvey: /llms.txt and /pricing.md built from the registries, the head link to /llms.txt, and pull-request previews kept out of every index.
## Requirements
### Requirement: Site facts for AI agents at /llms.txt
The site SHALL serve `/llms.txt` as `text/plain; charset=utf-8` in the llmstxt.org layout: an H1
`Mapsurvey`, a one-paragraph blockquote summary, a facts section and link sections. The facts SHALL
state what the product does, the three plans with their prices taken from `survey/plans.py`, that
the hosted service runs in the United States (Render, Oregon) and that EU residency is available by
self-hosting the AGPLv3 code, the export formats, and that there is a REST API and an MCP server.
The link sections SHALL list the pricing page, `/pricing.md`, every page of `SEO_LANDINGS` (the
market guide among them) with its breadcrumb name, the stories index, the trust page and the help centre when
`HELP_SITE_URL` is set. Every link SHALL be an absolute `https://mapsurvey.org` URL on production.
The file SHALL NOT state a price figure for any other vendor and SHALL NOT claim EU hosting.

#### Scenario: An agent reads the facts
- **WHEN** an anonymous client requests `/llms.txt`
- **THEN** the response is 200 `text/plain`, starts with `# Mapsurvey`, and contains `$49`, `$490`,
  `$1,500`, "United States" and "GeoPackage"

#### Scenario: Every landing is listed
- **WHEN** `/llms.txt` is rendered
- **THEN** it contains a link to the path of every entry of `SEO_LANDINGS`

#### Scenario: No competitor prices, no EU-hosting claim
- **WHEN** `/llms.txt` is rendered
- **THEN** its only currency figures are Mapsurvey's own plan figures from `survey/plans.py`
- **AND** it does not contain "EU-hosted", "hosted in the EU" or "Frankfurt"

### Requirement: Plans as Markdown at /pricing.md
The site SHALL serve `/pricing.md` as `text/markdown; charset=utf-8`: one section per plan (Free,
Pro, Project) with its price, billing unit and terms, built from `survey/plans.py`, and a link to
`/pricing/`.

#### Scenario: Plans in plain text
- **WHEN** an anonymous client requests `/pricing.md`
- **THEN** the response is 200 `text/markdown` with the headings `## Free`, `## Pro`, `## Project`
  and the figures `$0`, `$49`, `$490` and `$1,500`

### Requirement: Marketing pages point agents to /llms.txt
Every page rendered from `base_landing.html` SHALL carry
`<link rel="alternate" type="text/plain" href="/llms.txt" title="llms.txt">` in its head.

#### Scenario: The link is in the head
- **WHEN** `/pricing/` is rendered
- **THEN** its head contains a `link` to `/llms.txt`

### Requirement: Pull-request previews are never indexed
The system SHALL keep pull-request previews out of search indexes. When the deployment is a Render pull-request preview (`IS_PULL_REQUEST=true`, exposed as
`settings.IS_PREVIEW`), every response SHALL carry `X-Robots-Tag: noindex, nofollow`, and
`/robots.txt` SHALL be `User-agent: *` / `Disallow: /` with no sitemap. Production SHALL keep its
normal `robots.txt` and add no such header.

#### Scenario: A preview page
- **WHEN** `IS_PREVIEW` is true and a client requests `/`
- **THEN** the response carries `X-Robots-Tag: noindex, nofollow`

#### Scenario: A preview robots.txt
- **WHEN** `IS_PREVIEW` is true and a client requests `/robots.txt`
- **THEN** the body is `User-agent: *` and `Disallow: /` and names no sitemap

#### Scenario: Production is untouched
- **WHEN** `IS_PREVIEW` is false and a client requests `/`
- **THEN** the response carries no `X-Robots-Tag` header and `/robots.txt` names the sitemap

