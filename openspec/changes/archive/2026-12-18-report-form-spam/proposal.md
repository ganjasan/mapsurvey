## Why

The respondent report form has become a channel for comment-spam bots. Three of the four `ContentReview` rows on production were bot posts: the reason "phishing" and a misspelled "You have made some good points…" text with a link to an adult site. Each post opened a review and mailed the moderator about a legitimate survey (the Copenhagen demo and two customer surveys). The only defence is the per-IP budget of 3 posts an hour, and the bots rotate addresses. Registration and the newsletter already have a honeypot; this form has none (#857).

## What Changes

- The survey report form (`/surveys/<uuid>/report/`) and the site report form (`/p/<slug>/report/`) get the hidden `website` honeypot that registration uses.
- A post whose honeypot is filled, or whose optional message contains a link (`http://`, `https://`, `www.`, `<a`), is dropped: the visitor gets the usual thank-you page, but no review is created or updated and no mail is sent.
- Each dropped post writes one `AbuseEvent` (`defense='honeypot'`, detail `report dropped survey=<id>|site=<id> why=honeypot|link`) so the volume stays visible.
- A dropped post still counts against the per-IP budget.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `respondent-abuse-report`: a new requirement that bot-shaped reports are dropped silently, for survey and site reports alike.

## Impact

- `survey/abuse_review_views.py` (`ReportForm`, `survey_report`, `site_report`)
- `survey/templates/abuse/report.html` (renders the honeypot off-screen)
- `survey/tests/test_respondent_abuse_report.py`
- No migration, no settings change. Rollback is a revert.
