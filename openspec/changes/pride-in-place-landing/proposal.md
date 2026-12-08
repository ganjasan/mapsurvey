## Why

The UK Pride in Place programme (MHCLG, September 2025) gives up to twenty million pounds over ten years to each of 284 neighbourhoods. A resident-led Neighbourhood Board decides how it is spent, the local authority is the accountable body, and MHCLG will not agree a Board's Pride in Place Plan without evidence of community engagement. The Phase 2 plan form asks for the number of people consulted and a tick-list of methods (community mapping, asset-based mapping, online and paper surveys, priority buckets and token voting, participatory budgeting, "you said, we did") and accepts CSV, XLSX, JSON and image uploads; the 10-year vision checklist asks who was engaged across which geographies and which groups were not reached. The next plan deadline is 26 February 2027 (the 40 places named in March 2026, the nine Welsh places, and late Phase 2 plans), and every Board keeps an ongoing engagement duty through delivery.

A UK Pride in Place programme has chosen Mapsurvey for its consultation, and an engagement-platform competitor has published a dedicated Pride in Place landing whose only entry point is a sales call. Mapsurvey has no page for this audience. Issue #812, epic agency (#801).

## What Changes

- A programme landing `/pride-in-place/` in the `seo_landings` registry, for Neighbourhood Boards, the councils that support them and the organisations running their engagement. Sections: hero; a table mapping the plan form's engagement questions to Mapsurvey features, with links to the MHCLG documents; reach (paper forms, a tracked link and QR code per channel, gaps on the responses map, no respondent account); priorities (budget questions); evidence (reports, exports the plan form accepts, public results page, the next round); a block for engagement partners bidding for Pride in Place contracts (a demo survey built from the tender map, the agency motion of #801); timeline; the shared pricing section; data and access answers; "From the field"; FAQ; closing call to action with a "send this page to your Board" link.
- Features that need Pro (paper forms, entering responses for others, budgets on the map, reports) are marked Pro on the page, matching the plan cards.
- A new story topic `pride-in-place` bound to the page, so a future Pride in Place story appears in its "From the field" block.
- `/demo/` accepts `src=pride_in_place`, so call requests from the page are attributed.
- No price figure outside `partials/_landing_pricing.html`, no amount of programme money written as a currency figure, no competitor named or priced, no customer named, hosting worded as on `/trust/` (United States; self-host for UK residency).

## Capabilities

### New Capabilities
- `pride-in-place-landing`: the content contract of the Pride in Place programme page.

### Modified Capabilities
- none. The registry-wide rules (FAQPage JSON-LD, sitemap, robots, no competitor price figure) already apply to every registry entry.

## Impact

- New: `survey/templates/pride_in_place.html`, `survey/tests/test_pride_in_place_landing.py`.
- `survey/seo_landings.py` (one entry), `survey/topics.py` (one topic), `survey/urls.py` + `survey/views.py` (route and view), `survey/demo_request.py` (one source), `survey/tests/test_test_suite.py` (module listed as unmapped until archive), `static/css/landing.css` (small Pride in Place block: Pro chip, two-column timeline).
- No model, migration or dependency change. No Render preview for this PR.
