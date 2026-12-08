## 1. Vendor facts

- [x] 1.1 Re-read the EngagementHQ, Commonplace and Citizen Space source pages (product pages, G-Cloud listings); update text, source and `verified` of each fact that changed, re-date the ones that hold
- [x] 1.2 Add `landing_key` to the three rows and the `extras` rows each page needs, every one a sourced `Fact`
- [x] 1.3 Rename the Open Point row to "Open Point (formerly Social Pinpoint)"; record the demo-recording source rule in the `vendors.py` docstring
- [x] 1.4 Run `VendorRegistryTest` and the no-price-figure test

## 2. Pages and wiring

- [x] 2.1 Move the shared comparison `<style>` block to `partials/_comparison_styles.html` and include it from the three existing alternatives pages
- [x] 2.2 Add `SeoLanding` entries (path, breadcrumbs under the market guide, FAQ, lastmod), views and routes for `engagementhq_alternative`, `commonplace_alternative`, `citizen_space_alternative`
- [x] 2.3 Write `engagementhq_alternative.html`, `commonplace_alternative.html`, `citizen_space_alternative.html` (hero, what changes, registry table, fair fit, founder block, CTAs with `utm_source=comparison`)
- [x] 2.4 Rename the Social Pinpoint page to Open Point (formerly Social Pinpoint): title, H1, meta, OG, body copy, breadcrumb, FAQ; link the EngagementHQ page from its CTA row (the footer and the market guide link all three); bump lastmod
- [x] 2.5 Link the new pages from the landing footer and the market guide's comparison links

## 3. Council wording

- [x] 3.1 `/for-government/`: parish and town council block (`id="parish-councils"`) with the free plan / flat Pro price and the UK council story link; bump lastmod
- [x] 3.2 `/public-consultation-software/`: council consultation section linking the three UK comparison pages; bump lastmod

## 4. German catalog

- [x] 4.1 Append or replace `de` entries for every new or changed string on German pages (footer, market guide links, Social Pinpoint page, government and consultation blocks) and for the vendor rows and extras; compile the catalog
- [x] 4.2 Run `MarketingCatalogTest` until it names nothing

## 5. Tests and checks

- [x] 5.1 Update existing tests that encode the old Social Pinpoint title, the fixed `2026-10-06` lastmod and the three-page alternatives lists
- [x] 5.2 Run the landing, market guide, localization and vendor test modules; then the full suite once
- [x] 5.3 Render the four comparison pages and the two council pages on the dev server and check them at phone and desktop width

## 6. Senf page and German versions (owner, 2026-12-07)

- [x] 6.1 Re-read Senf's pages (home, pricing, map product, security, privacy); update the row, add `landing_key="senf_alternative"` and the ArcGIS Online extra
- [x] 6.2 `SeoLanding`, view, route and `senf_alternative.html`; link it from the footer, the market guide and `/for-consultants/`
- [x] 6.3 Add the four URL names to `TRANSLATED_PAGES['de']`; canonicals through `{{ page_prefix }}`
- [x] 6.4 German entries for every string of the four pages, their FAQs, breadcrumbs and registry rows; `ru` for the new footer link; compile
- [x] 6.5 Re-run the catalog, landing, hub and registry modules, then the full suite once
- [x] 6.6 Render `/alternatives/senf/` and `/de/alternatives/senf/` (plus one German UK page) on the dev server, phone and desktop
