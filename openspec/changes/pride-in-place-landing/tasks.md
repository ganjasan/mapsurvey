## 1. Registry and routing

- [x] 1.1 `seo_landings.py`: entry `pride_in_place` (path, breadcrumbs, seven FAQ entries, `lastmod="2026-12-08"`)
- [x] 1.2 `topics.py`: topic `pride-in-place` bound to the landing
- [x] 1.3 `urls.py` + `views.py`: route and view in the existing pattern
- [x] 1.4 `demo_request.py`: source `pride_in_place`

## 2. Page

- [x] 2.1 `pride_in_place.html`: hero, plan-form table with gov.uk links, broad, priorities, evidence, partners, timeline, pricing, data and access, From the field, FAQ, closing CTA with "send this page to your Board"
- [x] 2.2 `landing.css`: Pro chip and two-column timeline in the landing block

## 3. Tests and verification

- [x] 3.1 `test_pride_in_place_landing.py` for the spec scenarios; list the module in `UNMAPPED_MODULES` until archive
- [x] 3.2 Run the landing, SEO, topics, demo-request and lineage test modules, then the full suite once
- [x] 3.3 Open the page on the dev server at desktop and 390px; no console errors
- [x] 3.4 PR without a Render preview (#815)
