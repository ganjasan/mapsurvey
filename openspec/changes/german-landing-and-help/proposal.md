## Why

German-speaking planners and municipalities are a core audience (DIPAS, E-Mitwirkung and Senf are the tools they compare us with), and the creator UI already ships in German — but the marketing site and the help centre were English only. A German visitor read an English site, signed up into a German editor, and was sent to English help pages. The owner asked for a German version of the whole marketing site ("all landing pages, not only the homepage") and of the help centre.

## What Changes

- **German marketing site at `/de/…`**: the homepage (`/de/`) and every marketing page — the five audience pages, the five category landings, the market guide, the three `/alternatives/` pages, pricing, Pro, services, trust and the demo-request flow — at `/de/<english path>/`, fully translated, each with its own canonical, `<html lang="de">` and `Content-Language: de`.
- One registry (`survey/marketing_locales.py`) says which page exists in which language; one route (`/de/<path>`) serves every translated page by running the English view under the language. No per-page view, route or template.
- Internal links on a German page lead to the German version of their target; pages that stay English (changelog, sign-up, editor, an article or story without a translation) keep their English URLs.
- **Blog, customer stories and terms in German**: `/de/blog/`, `/de/stories/`, `/de/terms/`; an article is German when `survey/blog/de/<file>` exists, a story when its row carries a `de` translation (`Story.translations`, new field, installed by `seed_story`). Untranslated items are listed in English on the German index and have no German URL. The German terms say that the English version applies.
- `hreflang` alternates on every marketing page list the versions that page really has; the navbar switcher shows those versions; the footer links to the three homepages (English · Deutsch · Русский).
- The landing FAQ, breadcrumbs and JSON-LD (`seo_landings.py`) and the sourced vendor facts of the comparison tables (`vendors.py`) are translated at render time through the same catalog.
- `trust.html` becomes translatable (it was hard-coded English).
- Marketing pages render in the language of their URL, never the browser's: before this, a German browser already got stray German strings on English pages (the request language was active while the page said `lang="en"`).
- `sitemap.xml` lists every German page with reciprocal `xhtml:link` alternates; `robots.txt` allows `/de/`.
- **German help centre at `help.mapsurvey.org/de/`**: a Starlight `de` locale with all 60 hand-written pages translated; UI labels in the text are the German product's labels; the generated API and MCP references stay English and fall back with Starlight's notice. Our own components (feedback block, "Open Mapsurvey") read their strings from `src/content/i18n/`.
- Product → help links follow the creator's language: a creator working in German lands on `/de/…` pages.

Not changing: the English terms remain the binding text; the changelog and the RSS feeds stay English; `/ru/` stays the homepage only; no redirect by `Accept-Language`; English copy is untouched.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `landing-page-localization`: German versions of the homepage and of the marketing pages, the page registry, language pinned to the URL, per-page alternates and switcher.
- `search-engine-indexing`: the sitemap lists every language version with its alternates; robots allows `/de/`.
- `help-site`: the German locale, component strings per locale, product links by creator language.

## Impact

- `survey/marketing_locales.py` (new), `survey/views.py` (`translated_page`, `_localize_links`, `index_de`, sitemap, robots), `survey/urls.py`, `survey/context_processors.py` (`marketing_page`), `mapsurvey/settings.py` (context processor), `survey/seo_landings.py` (`localized`), `survey/templatetags/brand_tags.py`.
- `survey/templates/base_landing.html`, `landing.html`, `trust.html`, canonical blocks of 20 marketing templates, `participatory_mapping_tools.html`.
- `survey/locale/de/LC_MESSAGES/django.po` / `.mo`: about 1,500 new German strings.
- `survey/help_links.py`; `help/astro.config.mjs`, `help/src/content.config.ts`, `help/src/components/*`, `help/src/content/i18n/`, `help/src/content/docs/de/` (60 pages), `help/CONTRIBUTING.md`.
- Tests: `test_landing_page_localization.py`, `test_help_site.py`.
- No models, no migrations, no new dependencies.
