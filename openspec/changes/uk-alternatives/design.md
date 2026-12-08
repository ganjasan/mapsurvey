## Context

Three `/alternatives/` pages exist (Maptionnaire, Social Pinpoint, MetroQuest). Each is a full
template of its own (`<vendor>_alternative.html`) with the same inline `<style>` block, a
`SeoLanding` entry in `survey/seo_landings.py`, a two-line view and a route. The table comes from
`survey/vendors.py`: a `Vendor` whose `landing_key` names the landing gets `vendor` and `vs_rows`
from `render_seo_landing` (`compare_rows` = criteria rows, then the vendor's `extras`), drawn by
`partials/_vendor_vs_table.html`.

EngagementHQ, Commonplace and Citizen Space are already registry rows (facts read 2026-10-06, mostly
from their UK G-Cloud listings) with no `landing_key`.

German: `marketing_locales.TRANSLATED_PAGES['de']` lists the Social Pinpoint page, `/for-government/`,
`/public-consultation-software/` and the market guide; `base_landing.html` renders on every German
page. `MarketingCatalogTest` fails on (a) any msgid of a template a German page renders that lacks a
`de` translation, and (b) any registry string of the hub or of `compare_rows(v)` for EVERY vendor
with a `landing_key`, German page or not.

GSC baseline for measuring (UK, 2026-09-08…2026-12-07, from `_by_query_country`, `country='gbr'`):
EngagementHQ spellings ~290 impressions at 21–39; community engagement platform / software ~300 at
18–23; public / council consultation software ~100 at 9.7–15.7. All countries: "openpoint.com
alternatives" 254 impressions at position 6, 0 clicks.

## Goals / Non-Goals

**Goals:**
- A page per UK incumbent that a buyer searching its name can land on, with every vendor claim
  traceable to a dated public source.
- Stop losing the Open Point rename searches.
- Say "parish council" and "council consultation" somewhere Google can read it.

**Non-Goals:**
- Versions of the new pages in languages other than English and German.
- The Go Vocal vs Open Point comparison and the per-page pricing sections (stay in #253).
- Moving the hand-written tables on the category pages onto the registry (separate follow-up).
- G-Cloud and directory listings (#663, owner work).
- New tests for marketing copy.

## Decisions

1. **One template per vendor, the existing pattern.** The prose differs per vendor (what changes,
   who it fits better), and every string must stay a template `{% trans %}` so a later German
   version needs only catalog entries. A single data-driven template would move that prose into
   Python and break the pattern the other three pages follow. The duplicated inline `<style>` block
   moves to `partials/_comparison_styles.html`, included by all six pages (no msgid changes, so the
   German pages are unaffected).

2. **Facts are re-read before the pages ship.** Each of the three vendors' source pages is fetched
   again; a fact that still holds gets the new `verified` date, one that changed gets new text, a
   page that moved gets its new URL. Page-specific rows go into `extras` (e.g. a "what else the
   suite does" row), each a sourced `Fact`. The "when <vendor> may fit better" bullets are prose but
   say nothing the registry or a read page does not support. No IAP2 recording covers these three
   vendors, so the new source rule is recorded (docstring + spec) without being used here.

3. **Open Point rename without a URL move.** The page keeps `/alternatives/social-pinpoint/`
   (backlinks, 42 impressions at position 1.4 for "social pinpoint alternative"). Title becomes
   "Open Point Alternative (formerly Social Pinpoint) — …", H1 and breadcrumb say Open Point; the
   registry name becomes "Open Point (formerly Social Pinpoint)". The meta description keeps "pins"
   and "quote" (existing contract).

4. **German versions of all four pages (owner, 2026-12-07).** The four URL names join
   `TRANSLATED_PAGES['de']`, so `views.translated_page` serves `/de/alternatives/…` with no new route
   and the hreflang set, switcher and sitemap follow. Canonicals use `{{ page_prefix }}`. German
   entries are appended by hand to `survey/locale/de/LC_MESSAGES/django.po` and compiled: every
   template string of the four pages, their FAQs and breadcrumbs, the footer and market-guide links,
   the changed Social Pinpoint strings, the new blocks on `/for-government/` and
   `/public-consultation-software/`, and every new or changed vendor fact / extra. Changing an English
   msgid orphans the old German entry, so each change replaces the entry rather than adding beside it
   (a leftover would also trip the reused-translation check). The UK pages read a little odd in
   German, but a German consultancy compares tools by name too, and the cost is catalog entries only.

7. **Senf in the same change (#598).** It is the same page pattern and the owner asked for it with the
   German versions; one PR closes #809 and #598. Its registry row is re-read on D4 (exports now
   Excel, GeoJSON, Shapefile; EU projects hosted in Germany, US projects in the US); the
   account-free commenting was not restated, so that fact keeps its earlier date. Only one extra row
   (ArcGIS Online live sync) — rows that would have to state what Mapsurvey lacks (project website,
   AI tagging) were left out because the "ours" side could not be stated with certainty.

5. **Parish block links the live UK council story by URL.** The Whitehouse story is a production
   row seeded from the ops repo, not a `story_data` directory, so the block links
   `/stories/whitehouse-dog-bins/` directly. If the story is ever unpublished, the link must go with
   it (noted in the template comment).

6. **lastmod.** New pages get the ship date; Social Pinpoint, `/public-consultation-software/` and
   `/for-government/` get it too (material rewrite). The sitemap test that pinned `2026-10-06` checks
   "the registry's date, not earlier than 2026-10-06" instead.

## Risks / Trade-offs

- [Vendor pages block automated fetches or moved behind forms] → read the G-Cloud listing (public,
  stable) for what it states; record "Not published" with the page read rather than guess.
- [Three pages compete with the category pages for the same UK head terms] → each new page targets
  the vendor name ("<vendor> alternative", "<vendor> vs"), the category pages keep the generic terms
  and link down to them.
- [Germans see untranslated strings] → `MarketingCatalogTest` names any miss; run it after the
  catalog edit.
- [Citizen Space is close on map features (draws shapes, GeoJSON and Shapefile)] → the page says so
  plainly and competes on start-up (self-serve, free plan, flat price, open source), not on drawing.

## Migration Plan

Deploy is a normal merge. After deploy: request indexing of the three new URLs and the Social
Pinpoint page in Search Console (owner), then compare the baseline above 28 days later.
Rollback = revert the merge; no data or schema change.

## Open Questions

None.
