## Context

`survey_report` and `site_report` in `survey/abuse_review_views.py` share `ReportForm`, `_report_limited` and `_report_count`. Registration (`survey/views.py`) checks its honeypot on the raw POST before validating the form, so a bot that fills the honeypot and sends junk still gets fake success. The report views follow the same pattern.

## Decisions

- **One helper, `_drop_reason(request)`**, returns `'honeypot'`, `'link'` or `None`, reading the raw POST (`website`, `message`). Both views call it after the rate-limit check and before `form.is_valid()`. A dropped post calls `_report_count` (so the budget applies), logs through `abuse.log_abuse_event('honeypot', request, detail)` and renders `abuse/report_done.html`.
- **Links are a drop signal, not a validation error.** A respondent reporting a survey has no reason to paste a URL, and a form error would tell the bot what to change. The cost is a real reporter who pastes a link losing the report silently; the survey's own URL is already known, so the loss is the message, not the signal. Pattern: `https?://`, `www\.`, `<a`, case-insensitive.
- **`AbuseEvent.defense='honeypot'`** covers both reasons; `why=` in `detail` tells them apart. No new choice, no migration.
- **The honeypot field lives on `ReportForm`** (same widget attrs as `RegistrationAbuseForm`) and the template renders it in the same off-screen wrapper as the registration page, outside the visible field loop.

## Risks

- Smarter bots will leave the honeypot blank and drop the link. The rate limit stays; Turnstile is the next step if that happens. Turnstile was removed from login in #490, so it is not added here unasked.
