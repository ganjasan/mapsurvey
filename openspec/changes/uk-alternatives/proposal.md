## Why

UK buyers search for the incumbents and for council consultation tools, and we answer from page 2–4
(issue #809). Search Console, United Kingdom, 2026-09-08…2026-12-07: about 290 impressions for
EngagementHQ in its spellings at positions 21–39 with no page of ours about it; about 300 for
"community engagement platform / software" at 18–23; about 100 for "public / council consultation
software" at 9.7–15.7. Across all countries, `/alternatives/social-pinpoint/` got 254 impressions for
"openpoint.com alternatives" at position 6 and no click, because the page still sells against
"Social Pinpoint" while the vendor now trades as Open Point. Commonplace and Citizen Space, the two
incumbents of UK planning and statutory consultation, are in the vendor registry and have no page.
The UK customers we actually have are parish and town councils, and their vocabulary is nowhere on
the site. And Senf (Cologne), the closest direct competitor for the consultancy segment, has been in
the registry since #580 with no page of its own (#598), while Germany is our best-converting search
country (CTR 11%). The owner asked on 2026-12-07 for German versions of the new pages, Senf first.

## What Changes

- Three comparison pages built like the existing `/alternatives/` pages, their table rendered from
  `survey/vendors.py`: `/alternatives/engagementhq/`, `/alternatives/commonplace/`,
  `/alternatives/citizen-space/`. Each has a hero, "what changes for you", the side-by-side table, an
  honest "when <vendor> may fit better" list, the founder contact block and a FAQ.
- `/alternatives/senf/` on the same pattern (#598): the angle is the free plan that publishes a live
  survey and one flat workspace price, against a free tier for drafts and a licence per project or
  per year. Linked from `/for-consultants/` too.
- German versions of all four pages (`/de/alternatives/…`), added to `TRANSLATED_PAGES['de']`.
- The three vendor rows get a `landing_key`; their facts are re-read on the vendor's pages and
  re-dated, and each may gain `extras` rows that only its page needs.
- `/alternatives/social-pinpoint/` is renamed in its title, H1, meta, breadcrumb and copy to
  **Open Point (formerly Social Pinpoint)**; the URL stays.
- The landing footer, the market guide's "compare in detail" block, the Social Pinpoint page's
  CTA row and `/public-consultation-software/` link the new pages.
- `/for-government/` gains a parish and town council block (one map survey, free plan, no
  procurement, the published UK council story).
- `/public-consultation-software/` gains a council consultation section that answers "council
  consultation software / tool" and points to the three new pages.
- The registry's source rule accepts a public recording of a vendor's own product demo (an
  `https://` video URL with a timecode) as a source, beside the vendor's pages and procurement
  listings (owner decision 2026-12-07).
- German catalog entries for every changed string on a page that has a German version
  (`base_landing.html` footer, Social Pinpoint page, `/for-government/`, `/public-consultation-software/`,
  the market guide, the vendor rows).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `comparison-pages`: the Senf and three UK comparison pages, their shared contract (registry
  table, fair-fit list, UTM, sitemap) and their German versions.
- `vendor-fact-registry`: the list of registry-rendered alternatives pages grows to seven; a vendor
  demo recording is an accepted source.
- `seo-landing-pages`: the Social Pinpoint comparison page positions against Open Point (formerly
  Social Pinpoint).
- `seo-category-landings`: the Social Pinpoint title scenario follows the rename; the public
  consultation page carries a council consultation section linking the UK comparison pages.
- `audience-pages`: `/for-government/` carries a parish and town council block.

## Impact

- `survey/vendors.py` (three rows: `landing_key`, re-read facts, extras; docstring source rule),
  `survey/seo_landings.py` (three `SeoLanding` entries, Social Pinpoint crumb and FAQ, lastmods),
  `survey/views.py` + `survey/urls.py` (three routes), three new templates,
  `social_pinpoint_alternative.html`, `for_government.html`, `public_consultation_software.html`,
  `participatory_mapping_tools.html`, `base_landing.html` (footer).
- `survey/locale/de/LC_MESSAGES/django.po` / `.mo`.
- Existing tests whose expectations encode the old Social Pinpoint title or the list of three
  alternatives pages are updated; no new tests for copy.
- No model, migration, API or dependency change.
