## 1. One price source

- [x] 1.1 `survey/plans.py`: Pro monthly/yearly, Project minimum, currency, `usd()`
- [x] 1.2 `{% plan_price %}` tag in `billing_tags`; `_plan_cards.html` renders figures through it
- [x] 1.3 Update `test_price_lives_in_the_partial_only` to "no template states a figure; plans.py defines them"

## 2. Previews never indexed

- [x] 2.1 `settings.IS_PREVIEW`; `PreviewNoindexMiddleware` in `survey/middleware.py`, registered in `MIDDLEWARE`
- [x] 2.2 `robots_txt` returns `Disallow: /` on a preview
- [x] 2.3 Tests: preview header + robots; production untouched

## 3. /pro/ out of the index

- [x] 3.1 `pro.html`: `noindex, follow` meta (block in `base_landing.html`)
- [x] 3.2 Drop `/pro/` from `sitemap.xml` and the `Allow` list; update the existing crawlability test

## 4. Agent-readable files

- [x] 4.1 `survey/llms.py`: `llms_txt()` and `pricing_md()` from plans, brand, `SEO_LANDINGS`
- [x] 4.2 Views + URLs `/llms.txt`, `/pricing.md`; `<link rel="alternate">` in `base_landing.html`
- [x] 4.3 Tests: status/content type, figures, every landing listed, no competitor price, no EU claim

## 5. Structured data and copy

- [x] 5.1 `brand.software()` offers: Free, Pro (MON/ANN), Project (minPrice) from `plans.py`; test
- [x] 5.2 `_A_EXPORT` FAQ answer: the six export formats
- [x] 5.3 README: hosted Free plan first, self-hosting for sovereignty, six formats, current versions, no competitor price
- [x] 5.4 CLAUDE.md: where the price lives

## 6. Verify

- [x] 6.1 Run affected test modules, then the full suite once
- [x] 6.2 Dev server: fetch `/llms.txt`, `/pricing.md`, `/pricing/` JSON-LD, `/pro/` head
