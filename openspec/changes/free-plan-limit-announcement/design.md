## Context

The owner wants an announcement "no active user can miss" (2026-12-10) and chose, of three shapes, a one-time modal + a standing strip + an email, with the two contact lines opening the support chat tagged with the reason. The limit itself (hiding responses past 50 on 12 January 2027) is a later change; this one only tells people.

## Decisions

**One module, `survey/limit_announcement.py`.** It owns `limit()` / `starts_on()` (read from `settings.FREE_RESPONSE_LIMIT` = 50 and `FREE_RESPONSE_LIMIT_FROM` = 2027-01-12, so the later limit change reads the same two values), `in_audience(org, today)`, `response_count(survey)` and `surveys_over_limit(org)`. Templates and views never test a date or a plan themselves.

**Audience = not `Entitlements.is_pro`.** `is_pro` is the plan, not `covers()`/`may()`: the trial lifts nothing, so a trial workspace must hear about the limit. Per active workspace, because the limit is per workspace; a creator who switches to a Pro workspace stops seeing the strip there.

**A lazy context processor, like `whats_new`.** Every template runs processors; nothing is computed until `editor_base.html` or `base.html` touches `limit_announcement`. Respondent prefixes resolve to the empty shape without a query. The surveys-over-limit query runs only when the modal will open on load (unacknowledged) or the strip's Details is rendered — the strip itself costs one entitlement lookup (already cached per request by `billing.entitlements`) and one preferences read.

**Acknowledgement on `CreatorPreferences`.** A nullable `limit_announcement_seen_at` (migration 0140). Per creator, not per workspace: a creator told once is told. The changelog watermark is not reused — closing a changelog card must not count as reading a pricing change, and the What's new mute switch must not silence it.

**Everything is closable (owner, 2026-12-10: «Пользователь может закрыть плашки и модалку»).** The modal is a plain Bootstrap 4 modal with ×; Escape and the backdrop close it too, and `hidden.bs.modal` posts `action=ack&how=close`, so closing it any way counts as read — the modal opens on load once per creator. The strip carries a × that posts `action=click&target=close` and removes it; the server stores `limit_strip_closed_at`, so a closed strip stays closed on every page and device (not localStorage: the creator who closed it on a laptop must not meet it on the office PC). Other controls POST `action=click&target=…&surface=…` with a keepalive fetch, then follow the link. The endpoint answers 204 and emits the server-side events through `product_events.emit`, so ad blockers do not hide them. `limit_announcement_shown` is posted by the page when it opens the modal on load — the context processor emits nothing, so a render nobody saw (test client, prefetch) is not counted. The controls' script is one partial (`_limit_announcement_js.html`) guarded by `window.MsLimitWired`.

**Contacts.** `openSupportChat(event, {limit_reason, workspace})` is the existing hook (#291) — the reason reaches the agent as a contact custom attribute. When the chat is not configured, `openSupportChat` is a no-op, so the buttons are `<a href="mailto:CONTACT_EMAIL?subject=…">` that call `openSupportChat` only when `support_chat.enabled`; the address is printed under them either way.

**One banner per page (owner, 2026-12-10: «Достаточно одной плашки»).** There is no separate Responses notice. `analytics_dashboard` passes `limit_notice = {'count': …}` when the survey is above the limit, from `limit_announcement.response_count(survey)` = `SessionScope.for_family(survey, include_moderated=True, nonempty=True).sessions().count()` — independent of the version filter, so the text does not change as the creator filters. The strip, rendered by the base with the view's context, then names that count and carries an Export button that is a second opener of the page's export dialog (same `data-*`).

**Copy.** English source, translated into the offered catalogs by hand (as in PR #274). The owner's first person ("write to me") is kept in the modal: the owner asked for "напишите мне лично", and the personal address is the point.

## Risks

- A modal on the start page of a brand-new account adds friction to onboarding. Accepted: a new account in December would otherwise sign up under copy that changes a month later; the modal is three short paragraphs and one click.
- Marketing msgids change → their existing translations drop to English until refilled. Only the offered creator catalogs are refilled in this change.
