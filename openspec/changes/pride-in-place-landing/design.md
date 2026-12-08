## Context

Research for this page (programme guidance, competitor pages, the customer thread) lives in the private ops repo under `docs/marketing/pride-in-place/`; this public change carries only what the page states. Sources the page cites are MHCLG's delivery guidance, the 10-year vision content checklist and the Phase 2 plan form questions on gov.uk.

## Decisions

**A programme page, not a category page.** The category contract (comparison table against two incumbents, four screenshot steps, sibling links) answers "which tool"; Boards ask "what does MHCLG need from us and how do we produce it". The page is organised around the plan form instead, so it does not join `SeoCategoryLandingContractTest` and does not carry the sibling partial. It does carry the registry-wide pieces: FAQ + FAQPage JSON-LD, breadcrumbs, sitemap, robots, the shared pricing section and "From the field".

**The plan-form table is the core.** Competitors map their features to the guidance's adjectives (broad, used, sustained). We map them to the boxes on the form the Board fills in: number consulted, community mapping, paper survey, token voting, geographies, "you said, we did", uploads. The section headings reuse the guidance's words (Broad, Used and sustained) so a reader who knows the guidance recognises them.

**Honesty rules.** Pro-only features carry a Pro chip, read from `partials/_plan_cards.html` (paper forms and entering responses for others, budgets on a reference layer, reports). Accessibility and certification are stated as not certified. Hosting follows `/trust/`: United States, data processing agreement, self-host for UK residency, region choice on the roadmap; no "GDPR compliant", no "UK hosted". Programme money is written in words ("twenty million pounds") so the no-currency-figure rule over registry templates keeps holding.

**Engagement partners.** The guidance asks Boards to work through local organisations and keep outside private-sector support proportionate. That makes the agency or VCSE partner the reader most likely to pick the tool, and matches the agency motion of #801: a demo built from the tender map, a licence on award, a handoff at the end. The block links to `/demo/?src=pride_in_place`.

**Topic.** A new topic `pride-in-place` rather than reusing `neighbourhood-plan`, which stays a candidate for its own page. "From the field" renders nothing until a story carries the topic; a Pride in Place story needs the customer's written consent first.

**No new screenshots in this change.** The reach section reuses the existing collect and analyze screenshots; paper-form and budget screenshots are a follow-up.

## Risks

- Dates change: the timeline carries "as of December 2026" and a pointer to gov.uk; `lastmod` is bumped on any edit.
- Orphan page in search: linked from no nav for now; distribution is direct (replies, partners, tenders). Sitemap and robots cover crawling.
