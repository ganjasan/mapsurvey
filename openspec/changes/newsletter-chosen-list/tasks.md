## 1. Campaign fields

- [x] 1.1 `Campaign.reply_to`, `Campaign.recipients_data`; migration `newsletter 0002`
- [x] 1.2 `get_recipient_queryset` narrows to the list; `placeholder_keys`, `recipient_values`, `sample_values`

## 2. Rendering and admin

- [x] 2.1 `render_campaign_email`: per-recipient values (escaped), empty paragraph dropped, Reply-To header
- [x] 2.2 Admin: both fields editable; preview and test send use `sample_values()`

## 3. Tests

- [x] 3.1 `ChosenListCampaignTest` in `newsletter/tests.py` (list, no list, escaping, Reply-To, sample)

## 4. Archive

- [ ] 4.1 On archive add `newsletter-campaigns: 'newsletter/tests'` to `SPECS_WITHOUT_SURVEY_TESTS`
