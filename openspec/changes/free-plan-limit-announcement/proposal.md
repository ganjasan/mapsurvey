## Why

From **12 January 2027** a free workspace will see and export only the **first 50 responses of each survey** (owner decision of 2026-11-29; the limit itself is a separate change). Collection never stops and respondents notice nothing, but a creator who learns about it on the day loses access to data they collected in good faith. Every active creator on the free plan must hear about it well before the date, while export is still unrestricted, and must see the three ways forward: Pro, the academic / non-profit programme (handled personally by the owner) and the separate offer for agencies and consultancies (#801). Issue #819.

The existing channels are not enough: the What's new hero shows only on the dashboard and closes with one click, and many creators open the editor straight from a survey link.

## What Changes

- **One-time announcement modal** on the first editor page (editor base or dashboard base) a creator opens while their active workspace is not on Pro and the switch-on date has not passed. It states the change and the date, that collection never stops, that export works in full until the date, names the workspace's surveys that already have more than 50 responses, and offers: *See Pro*, *Academic or non-profit work? Write to me* and *Agency or consultancy? Ask about the offer* (both open the support chat with the reason attached; the owner's address is shown for those who prefer mail), *Learn more* (help centre). The creator can close it any way (×, Escape, backdrop, any button); closing counts as read, is stored per creator and the modal never opens on load again.
- **Strip above every editor page** of a free workspace until the switch-on date: one line with the date and the limit; *Details* reopens the same modal content; its × closes it for good (stored per creator).
- **One banner per page** (owner): on Responses of a survey whose response count (non-empty sessions of the version family, the Responses headline's definition) is above 50, the same strip names that survey's count and offers *Export data* (the page's export dialog) instead of its general text.
- **Terms of use** gain a free-plan bullet with the limit and its effective date; `TERMS_UPDATED` moves.
- **Help centre**: new page `reference/free-plan-limit` (what changes, what does not, export before the date, Pro, academic / non-profit, agencies); `reference/plans-and-billing` and the sign-up pages stop saying "no limit on responses".
- **Marketing copy** that promises unlimited responses on the free plan (pricing page and its meta description, plan cards, the market guide, two category landings) is rewritten to state the 50-response view from 12 January 2027.
- **Events**: `limit_announcement_shown`, `limit_announcement_acknowledged`, `limit_announcement_clicked` (`target`, `surface`), ids only.
- New creator strings go into every offered catalog.

- **Empty sessions are shown nowhere** (owner, same day: «пустые учитываем только в статистике, что столько-то раз открыли, больше нигде»). Before counting responses against a limit, the count must be responses: a session with no answer is now only an open (Performance pane, tracked links, the Engagement step). Removed from the Responses page (the "opened without answering" line, its Show/Hide control and the `rv2_show_empty` cookie go; Trash and the per-session detail leave them out), the dashboard card ("N responses" instead of "N started"), the survey header, the REST API / MCP `include_empty` parameter and comment anchors. The survey backup archive keeps them (round trip; nothing shows them after an import).

Pro workspaces see none of the announcement. Nothing about collection, export or the API changes in this change. The email to active creators is sent by the owner after this ships, outside the code.

## Capabilities

### New Capabilities

- `free-plan-limit-announcement`: who is told about the free-plan response limit, where, until when, and what they can do from the notice.

### Modified Capabilities

- `responses-empty-sessions`: empty sessions are shown nowhere but the opens statistics; the default-hidden rule and the headline toggle are removed.
- `responses-overview`: the empty state no longer mentions empty sessions.
- `rest-api-v1`: `/responses` never lists empty sessions; `include_empty` is gone.

(Plan copy on marketing pages is not a spec'd contract; the Terms page has no spec.)

## Impact

- `survey/limit_announcement.py` (new): dates, audience, counts.
- `survey/context_processors.py` (lazy `limit_announcement`), `mapsurvey/settings.py` (`FREE_RESPONSE_LIMIT`, `FREE_RESPONSE_LIMIT_FROM`, processor registration).
- `survey/models.py` + migration `0140`: `CreatorPreferences.limit_announcement_seen_at`, `limit_strip_closed_at`.
- `survey/editor_views.py` + `survey/urls.py`: POST endpoint for the acknowledgement and click events.
- `survey/templates/editor/partials/_limit_announcement.html` (new), included from `editor/editor_base.html` and `base.html`.
- `survey/analytics_views.py`: the survey count the strip quotes on Responses.
- `survey/product_events.py`: three event names.
- `survey/templates/terms.html`, `survey/views.py` (`TERMS_UPDATED`).
- `survey/help_links.py`, `help/src/content/docs/reference/free-plan-limit.md` (+ `de`), `plans-and-billing.md`, `start-here/*`.
- `survey/templates/pricing.html`, `partials/_plan_cards.html`, `participatory_mapping_tools.html`, `participatory_budgeting.html`, `public_consultation_software.html`.
- `survey/locale/*/LC_MESSAGES/django.po|mo`.
- `survey/tests/test_free_plan_limit_announcement.py` (new).
