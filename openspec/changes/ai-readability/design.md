## Context

The price was "one edit" only for templates: `partials/_plan_cards.html` held `$49`, `$490` and
`$1,500` as literal text. `/llms.txt`, `/pricing.md` and the JSON-LD are Python, so keeping the
figures in a template would mean a second copy. Previews: `settings._is_preview` exists (OAuth
issuer) but nothing marks a preview as non-indexable; the help site already does this for its own
previews.

## Decisions

**D1. `survey/plans.py` is the one price source.** Integers plus a `usd()` formatter
(`usd(1500) == "$1,500"`). A `{% plan_price "pro_monthly" %}` tag in `billing_tags` (already loaded
by the partial) renders the figure. The test that guarded "only the partial" now guards "no template
at all", which is the stronger form of the same rule. The free-plan response limit is
`settings.FREE_RESPONSE_LIMIT` and stays there.

**D2. `/pro/` gets `noindex, follow`, not a 301.** `/pricing/` (shipped 2026-12-11, #827) links to
the questionnaire on purpose. A redirect would delete the research instrument; noindex removes it
from what engines read as "Pro" while the link keeps working. It stays fetchable (no `Disallow`),
because a crawler has to fetch the page to see the noindex.

**D3. Text files are built in Python (`survey/llms.py`), not templates.** Links come from
`SEO_LANDINGS` (last breadcrumb = page name) and URL names, so a new landing appears in `/llms.txt`
without an edit and a template scan for price figures stays meaningful. English only: the marketing
locales are translations of the same facts.

**D4. Preview noindex is middleware + robots.** `settings.IS_PREVIEW` (public name for the existing
flag); `PreviewNoindexMiddleware` sets `X-Robots-Tag: noindex, nofollow` on every response when it
is true; `robots_txt` returns `Disallow: /`. Previews are already deleted after a day, but the URLs
outlive them in indexes — the header must be there while they are alive.

**D5. JSON-LD offers.** One `Offer` per plan. Pro uses two `UnitPriceSpecification`s (`MON`, `ANN`)
rather than two offers, so "Pro" stays one product with two billing periods.

## Risks

- Engines keep cached copies of `/pro/` and of removed previews for weeks; the panel re-run after
  the merge measures whether Claude's sources change. Removal requests for the old preview host in
  Search Console/Bing are a manual step outside this change.
