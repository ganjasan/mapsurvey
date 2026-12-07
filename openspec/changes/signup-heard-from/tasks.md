## 1. Data

- [x] 1.1 Add `heard_from` and `heard_from_detail` to `SignupAttribution` + migration
- [x] 1.2 `HEARD_FROM_CHOICES` registry in `survey/events.py`; `persist_signup_attribution` stores `request.signup_heard_from`

## 2. Form and view

- [x] 2.1 `RegistrationAbuseForm`: optional `heard_from` select and `heard_from_detail` text; `clean()` drops the detail unless `other`, trims, caps at 200
- [x] 2.2 Registration view: hand the cleaned answer to the request in `register()`; drop both fields when an invitation is present
- [x] 2.3 Template: render the select before the terms checkbox; detail field shown only for `other` (works without JS)

## 3. Read surfaces

- [x] 3.1 `creator_registered`: `heard_from` as event property and in `$set_once`; no detail text
- [x] 3.2 Funnel dashboard: registrations by self-reported source (7d) next to the observed source
- [x] 3.3 Admin: list column and filter for `heard_from`, detail searchable

## 4. Translations

- [x] 4.1 New strings in every offered catalog plus `ru`; compile `.mo`

## 5. Tests

- [x] 5.1 `survey/tests/test_signup_attribution.py`: blank, fixed choice, other with text (trim, cap), detail dropped for non-other, unknown value refused, invited form hides the question, event properties without the text, dashboard breakdown
- [x] 5.2 Run `survey.tests.test_signup_attribution`, `test_registration_abuse_defenses`, `test_ui_internationalization`
