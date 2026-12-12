## Why

AI assistants (ChatGPT, Gemini, Claude, Perplexity) describe Mapsurvey from our own pages first, and
the AI panel of 2026-11-12 plus a check of production on 2026-12-12 (#837) show those pages handing
them stale or missing facts: a removed Render preview still indexed was the source of 10 of Claude's
12 claims about us (including "hosted in the EU"), `/pro/` still reads "Pro — early access" and
competes with `/pricing/`, there is no `/llms.txt`, the `SoftwareApplication` JSON-LD knows only the
$0 offer, and the README and a shared landing FAQ answer list two export formats out of six.

## What Changes

- **PR previews are never indexed**: every response of a Render preview (`IS_PULL_REQUEST`) carries
  `X-Robots-Tag: noindex, nofollow`, and the preview's `robots.txt` disallows everything.
- **`/pro/` stops competing with `/pricing/`**: the questionnaire stays (linked from `/pricing/` as
  "Tell us what Pro should do next") but carries `<meta name="robots" content="noindex, follow">`
  and leaves `sitemap.xml` and the explicit `Allow` list of `robots.txt`.
- **Plan prices move to one Python module**, `survey/plans.py`; `partials/_plan_cards.html` renders
  the figures from it through a template tag, so the cards, the JSON-LD and the text files below
  cannot disagree. No template states a price figure any more.
- **`/llms.txt`** (llmstxt.org format) and **`/pricing.md`**: plain-text facts an agent can read
  without rendering a page — what Mapsurvey is, the plans with prices, hosting, licence, export
  formats, API/MCP, and links to the pricing page, the market guide, every SEO landing (from
  `SEO_LANDINGS`), stories, help centre and trust page. Both listed in `robots.txt`-reachable space;
  `/llms.txt` linked from `<head>` of marketing pages.
- **`SoftwareApplication.offers`** lists Free ($0), Pro ($49 a month, $490 a year) and Project (from
  $1,500) from `survey/plans.py`.
- **README** and the shared landing FAQ answer `_A_EXPORT`: hosted Free plan first with
  self-hosting as the sovereignty option, the six export formats, current Python/Django versions, no
  competitor price figure.

## Capabilities

### New Capabilities
- `agent-readable-site`: `/llms.txt`, `/pricing.md`, and the rule that PR previews are never indexed.

### Modified Capabilities
- `pricing`: the price figures live in `survey/plans.py`; the plan-cards partial renders them, and
  no template states a figure.
- `brand-structured-data`: the `SoftwareApplication` node carries the three plans as offers.
- `pro-interest-capture`: `/pro/` is reachable from `/pricing/` but not indexed and not in the
  sitemap.

## Impact

- Code: `survey/plans.py` (new), `survey/llms.py` (new), `survey/views.py` (robots, sitemap, two
  text views), `survey/urls.py`, `survey/middleware.py` (preview noindex), `mapsurvey/settings.py`
  (`IS_PREVIEW`, middleware), `survey/brand.py`, `billing/templatetags/billing_tags.py`,
  `partials/_plan_cards.html`, `pro.html`, `base_landing.html`, `survey/seo_landings.py`
  (`_A_EXPORT`), `README.md`, `CLAUDE.md` (where the price lives).
- Tests: `test_seo_category_landings.test_price_lives_in_the_partial_only` becomes "figures live in
  `survey/plans.py`"; Pro-page sitemap/robots tests follow the new rule.
- No migration, no new dependency, no setting to flip in production.
