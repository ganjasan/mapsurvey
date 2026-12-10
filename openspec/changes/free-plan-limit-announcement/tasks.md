## 1. Core

- [x] 1.1 Settings `FREE_RESPONSE_LIMIT`, `FREE_RESPONSE_LIMIT_FROM`; module `survey/limit_announcement.py` (audience, counts, surveys over limit)
- [x] 1.2 `CreatorPreferences.limit_announcement_seen_at` + migration 0140
- [x] 1.3 Lazy context processor `limit_announcement`, registered in settings
- [x] 1.4 Event names in `survey/product_events.py`; POST endpoint `editor_limit_announcement` (ack / click) + URL

## 2. Surfaces

- [x] 2.1 Partial `editor/partials/_limit_announcement.html` (strip + modal + script), included from `editor/editor_base.html` and `base.html`
- [x] 2.2 One strip: on Responses of a survey above the limit it names the survey count and opens the export dialog

## 3. Documents and copy

- [x] 3.1 Terms bullet + `TERMS_UPDATED`
- [x] 3.2 Help page `reference/free-plan-limit` (+ de if the site has twins), registry key `free_plan_limit`; plans-and-billing and start-here copy
- [x] 3.3 Marketing copy: pricing, plan cards, market guide, two category landings
- [x] 3.4 Translations into the offered catalogs, compile

## 4. Empty sessions shown nowhere

- [x] 4.1 `SurveyAnalyticsService` always non-empty (no `include_empty`); language chart, Trash and its count, session detail 404
- [x] 4.2 Remove `_empty_sessions_toggle.html`, its three includes, `empty_count`, the `rv2_show_empty` cookie
- [x] 4.3 Dashboard card count from `family_completion_counts` (non-empty), label "responses"; survey header count
- [x] 4.4 REST `/responses` and MCP `list_responses` lose `include_empty`; regenerate `reference/api.md`, `reference/mcp-tools.md`
- [x] 4.5 Comment anchors refuse an empty session (the backup archive keeps them: round trip)
- [x] 4.6 Update tests that showed empty sessions (`test_responses_empty_sessions`, API lists, cookie users, fixtures with abandoned sessions)

## 5. Verification

- [x] 5.1 Tests `survey/tests/test_free_plan_limit_announcement.py` (GIVEN/WHEN/THEN)
- [x] 5.2 Full suite + a browser look at the modal, the strip and Responses
