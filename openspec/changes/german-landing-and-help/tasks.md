## 1. Marketing site mechanism

- [x] 1.1 `survey/marketing_locales.py`: homepage versions, `TRANSLATED_PAGES`, `alternates()`
- [x] 1.2 `index_de` + `de/` route; `translated_page` + `de/<path:rest>` route; 404 for pages without a version; trailing-slash redirect
- [x] 1.3 `_localize_links`: hrefs, form actions and redirects to the same language; switcher links untouched
- [x] 1.4 `marketing_page` context processor: `page_lang`, `page_prefix`, `page_alternates`, `page_versions`
- [x] 1.5 `base_landing.html`: language pinned to `page_lang`; hreflang, switcher and footer from the registry
- [x] 1.6 Canonical / og:url blocks of the marketing templates take `{{ page_prefix }}`
- [x] 1.7 `seo_landings.localized()`: FAQ, breadcrumbs, vendor registry and JSON-LD through the catalog
- [x] 1.8 Sitemap entries per language version with alternates; robots `Allow: /de/`

## 2. German translation of the marketing site

- [x] 2.1 Homepage, base template and story card strings
- [x] 2.2 Audience, category, comparison, market guide, pricing, Pro, services, demo strings
- [x] 2.3 `trust.html` made translatable and translated
- [x] 2.4 FAQ / breadcrumbs (`seo_landings.py`), vendor facts and labels (`vendors.py`), topics
- [x] 2.5 Catalog compiled; no EU-hosting claim in German

## 3. Help centre

- [x] 3.1 Starlight `de` locale, sidebar translations, `i18n` collection, component strings
- [x] 3.2 60 hand-written pages translated into `src/content/docs/de/`; links and anchors localised
- [x] 3.3 Build passes the link validator
- [x] 3.4 `help_links.py`: locale prefix by active language
- [x] 3.5 `help/CONTRIBUTING.md`: translation rules

## 4. Tests and docs

- [x] 4.1 Tests for every scenario of the delta specs
- [x] 4.2 Catalog completeness test for templates and registries
- [x] 4.3 Full suite
- [x] 4.4 Architecture notes and `CLAUDE.md` rule updated

## Layout

- [x] The translated nav bar (longer labels + a three-language switcher) fits: burger below 1100px,
      a compact bar up to 1400px (`landing.css`); checked at 768–1440px for `/`, `/de/`, `/ru/`.

## Blog, stories, terms

- [x] `CONTENT_PAGES` / `has_version` / `content_slugs` in the registry; route, hreflang, switcher, link rewriter and sitemap use them
- [x] Blog: translation loader (`survey/blog/de/`), `localized()`, German index and article pages, templates translatable
- [x] Stories: `Story.translations` (migration 0138), `stories.reading_in`, `seed_story` reads `story.de.json` + `body.de.html`
- [x] Terms: template translatable, German text, "English version applies" note
- [x] Translate the shipped article and the shipped story (Olney); catalog entries for the three page families
- [x] Tests: `GermanContentTest`; catalog guard covers the new templates
- [x] `install_story_translation <slug> <code> --from DIR` for stories whose files are not in the repo (re-tokenises picture URLs; `seed_story` keeps such translations)
- [x] German text for the three stories kept outside the repo, made from their published pages and handed to the owner as files
- [ ] Owner: run `install_story_translation` for those three stories on production

## Hosting wording

- [x] Remove "EU-hosted" from the English audience pages (planners, government, researchers) and re-key their German entries; guard test over all templates
