## ADDED Requirements

### Requirement: German marketing pages under /de/
The system SHALL serve a German version of the homepage at `/de/` and of every marketing page registered as translated at `/de/<english path>`: the audience pages, the category landings, the market guide, the `/alternatives/` pages, pricing, Pro, services, trust and the demo-request flow. Each SHALL declare `<html lang="de">`, send `Content-Language: de`, and carry `https://mapsurvey.org/de/<path>` as canonical and `og:url`. The language SHALL NOT depend on `Accept-Language`, the language cookie or the creator preference. A path under `/de/` whose page has no German version SHALL answer 404.

#### Scenario: A German landing renders in German
- **WHEN** an anonymous visitor with an English browser requests `/de/for-planners/`
- **THEN** the response is 200 with `<html lang="de">`, `Content-Language: de` and canonical `https://mapsurvey.org/de/for-planners/`

#### Scenario: A page without a German version
- **WHEN** `/de/terms/`, `/de/blog/` or `/de/editor/` is requested
- **THEN** the response is 404

#### Scenario: Missing trailing slash
- **WHEN** `/de/for-planners` is requested
- **THEN** the response is a permanent redirect to `/de/for-planners/`

### Requirement: German pages are fully translated
Every string a German marketing page renders from the application's catalog — template text, the landing's FAQ and breadcrumbs, and the vendor registry's labels and facts — SHALL have a non-empty German translation, so no English template text appears. Product, vendor and format names, and database content (stories), are exempt. The German text SHALL NOT state or imply that the hosted service runs in the EU.

#### Scenario: No untranslated template string
- **WHEN** the msgids of the templates behind the translated pages are looked up in the compiled `de` catalog
- **THEN** each has a translation

#### Scenario: Registry text is German
- **WHEN** `/de/alternatives/maptionnaire/` is rendered
- **THEN** the FAQ questions, the comparison rows and the FAQPage JSON-LD are German

### Requirement: Links on a translated page stay in its language
On a German page, every internal link or form action whose target has a German version SHALL point to that version; links to pages without one SHALL keep their English URL. A redirect between steps of a translated flow SHALL stay in the language.

#### Scenario: Navbar on a German page
- **WHEN** `/de/pricing/` is rendered
- **THEN** the link to the planners page is `/de/for-planners/`, the brand links to `/de/`, and the blog link is `/blog/`

### Requirement: Marketing pages render in the language of their URL
Every page built on `base_landing.html` SHALL render entirely in the language its URL denotes — English for a page without a prefix — whatever the browser language, language cookie or creator preference.

#### Scenario: English page, German browser
- **WHEN** a visitor whose `Accept-Language` is `de` requests `/stories/` or `/for-planners/`
- **THEN** the navbar and footer are English and the page says `<html lang="en">`

## MODIFIED Requirements

### Requirement: Language alternates on marketing pages
Every page built on `base_landing.html` SHALL declare its language alternates with `<link rel="alternate" hreflang>`: one per language version the page has, plus `x-default` pointing at the English version. The homepage versions (`/`, `/de/`, `/ru/`) SHALL each carry `en`, `de`, `ru` and `x-default`. A page with a German version SHALL carry `en`, `de` and `x-default` on both versions. A page that exists only in English SHALL carry `en` and `x-default`, both pointing at its own canonical URL.

#### Scenario: Homepage versions declare reciprocal alternates
- **WHEN** `/`, `/de/` or `/ru/` is rendered
- **THEN** the head contains exactly the `en`, `de`, `ru` and `x-default` alternates

#### Scenario: A translated page declares both versions
- **WHEN** `/for-planners/` or `/de/for-planners/` is rendered
- **THEN** the head contains `en` → `https://mapsurvey.org/for-planners/`, `de` → `https://mapsurvey.org/de/for-planners/` and `x-default` → the English URL

#### Scenario: English-only page declares itself
- **WHEN** `/stories/` is rendered
- **THEN** the head contains `hreflang="en"` and `hreflang="x-default"` links to `https://mapsurvey.org/stories/` and no other alternate

### Requirement: Language switcher between the homepage versions
A marketing page that has more than one language version SHALL show a switcher in the navbar made of plain links to those versions, marking the current one. A page that exists only in English SHALL show none. Every page built on `base_landing.html` SHALL link to the translated homepages from the footer, each labelled in its own language ("Deutsch", "Русский").

#### Scenario: Switcher on the English homepage
- **WHEN** `/` is rendered
- **THEN** the navbar marks EN as current and links DE to `/de/` and RU to `/ru/`

#### Scenario: Switcher on a translated page
- **WHEN** `/de/pricing/` is rendered
- **THEN** the navbar marks DE as current and links EN to `/pricing/`

#### Scenario: Footer links from an English-only page
- **WHEN** `/stories/` is rendered
- **THEN** the navbar shows no switcher and the footer links to `/de/` as "Deutsch" and to `/ru/` as "Русский"

### Requirement: In-page links on the Russian homepage stay on it
On a translated homepage (`/ru/`, `/de/`), the navbar brand and the Features and Demo links SHALL point to that homepage and its anchors, not to the English one. On English pages they SHALL keep pointing to `/`.

#### Scenario: Anchors on /ru/
- **WHEN** `/ru/` is rendered
- **THEN** the Features link is `/ru/#features` and the brand links to `/ru/`

#### Scenario: Anchors on /de/
- **WHEN** `/de/` is rendered
- **THEN** the Features link is `/de/#features` and the brand links to `/de/`

#### Scenario: Anchors elsewhere
- **WHEN** `/for-planners/` is rendered
- **THEN** the Features link is `/#features`
