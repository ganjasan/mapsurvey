## Context

`ru-landing-hreflang` gave the homepage a Russian twin with a view and a route of its own. Doing the same for ~20 pages would mean ~20 views and routes per language. The marketing templates already mark their text with `{% trans %}`; the registries behind them (`seo_landings.py`, `vendors.py`) are plain English Python; `trust.html` was hard-coded. `de` is in `LANGUAGES` (the creator UI is German), so — unlike `ru` — a German browser activates the German catalog on every request.

## Goals / Non-Goals

**Goals:** every marketing page in German under `/de/`, one mechanism for all pages, no English left on a German page, correct `hreflang`/canonical/sitemap, German help centre, product links by language.

**Non-Goals:** translating the changelog and RSS feeds; Russian beyond the homepage; language negotiation by browser; rewriting English copy.

## Decisions

1. **One route, one registry.** `/de/<path:rest>` → `views.translated_page`: resolve the English URL, 404 unless its URL name is in `TRANSLATED_PAGES['de']`, run the view under `override('de')`, set `Content-Language`. A page becomes German by adding its name to the registry and translating its strings. *Alternative:* `i18n_patterns` — rejected as before: it would put the editor under language prefixes and tie the page language to cookies.
2. **A missing version is a 404**, never English under a German URL (duplicate content, and a lie in `lang`).
3. **Links are localised after rendering.** Templates link with `{% url %}`; `_localize_links` rewrites `<a href>`/`<form action>` whose path is in the registry (and redirects between translated pages), skipping the `hreflang`-carrying switcher links. *Alternative:* a `{% lurl %}` tag in ~400 places across 26 templates — rejected: every new link would have to remember it.
4. **`marketing_page` context processor** supplies `page_lang`, `page_prefix` (canonical/og URL), `page_alternates` (hreflang) and `page_versions` (switcher), lazily. The canonical blocks of the child templates take `{{ page_prefix }}`.
5. **`base_landing.html` pins the language** with `{% language page_lang|default:'en' %}` around the whole document. Without it, adding the German navbar strings would have put German chrome around every English page for German browsers.
6. **Registry strings are translated at render time** by `seo_landings.localized()` — a recursive walk that sends display strings through `gettext` and leaves identifier fields (`key`, `url`, `source`, `country`, …) alone. The German strings are appended to the catalog by hand, as the project does for every catalog entry. Vendor facts are sourced claims and are translated faithfully; quoted vendor wording stays quoted.
7. **No EU-hosting claim, in any language.** The audience pages (planners, government, researchers) said "EU-hosted" in English; the hosted service runs in the United States, so the English copy now says "hosted" / "self-hostable" and self-hosting is named as the route to EU residency. `test_no_template_claims_eu_hosting` scans every template; the only EU statement left is where PostHog stores its data.
8. **Help centre:** Starlight's native i18n (`locales.de`, `docs/de/`), fallback for untranslated pages, `errorOnFallbackPages: false` so German pages may link to the English-only generated references. UI labels in the German text are taken from the product's German catalog; a label the catalog lacks is named in English, because that is what the German UI shows.
9. **Product → help links** get the `de/` prefix when the active language is in `HELP_LOCALES`. Safe for every registry path because of the fallback.

## Risks / Trade-offs

- **Stale translations** when English copy changes: a changed `{% trans %}` msgid falls back to English on the German page and `MarketingCatalogTest` fails until it is translated. Help pages have no such gate → the rule is in `help/CONTRIBUTING.md` (change the translation in the same PR).
- **Link rewriting is textual**: a link built in JavaScript is not localised. None exists on the marketing pages today.
- **Machine-assisted translation**, reviewed for terminology but not by a native-speaking editor → the owner should have the main pages proof-read before promoting them.
- **Catalog quirks surface in help text**: where the German UI label is odd (`Duplicate` → „Dublette“, status `Open` → „Öffnen“), the help page names what the UI shows. Fixing the catalog is a separate change.

## Content: articles, stories, terms

- **Per-object versions.** A route name in `CONTENT_PAGES` (`blog_post`, `story_detail`) has a version when its object does: `marketing_locales.has_version(code, url_name, kwargs)` is the one question the route, the hreflang set, the switcher, the link rewriter and the sitemap ask. Alternative rejected: serve untranslated content in English under `/de/` — a duplicate for search engines and a broken promise to the reader.
- **Articles are files** (`survey/blog/de/<same name>.html`, header `title` / `summary` / `cover_alt` + body), like the English ones: reviewed in the PR, validated by the loader (must match an article and keep its `{static:}` / `{help:}` tokens).
- **Stories are rows**, so their translation is a JSON field on the row (`Story.translations`), installed by `seed_story` from `story.<code>.json` + `body.<code>.html` next to the English files — the same path unapproved or ops-only stories already use (`--from DIR`). Reading: `stories.reading_in(code)` (a context variable set by the translated routes around view and render) makes `Story.from_db` overlay the translation in memory. Chosen over localising at each of the five query sites (homepage carousel, indexes, topic blocks, feed, detail) because a missed site would silently show English; `save()` refuses such an instance. The context is NOT the UI language: an English URL shows English to a German browser.
- **Terms**: translated, with a fixed note that the English version applies; section ids untouched (they are permalinks).
- **Approval**: owner's decision — an approved story may be published in any language; a translation is faithful (no added claims) and needs no second sign-off.
