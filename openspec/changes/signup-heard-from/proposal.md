## Why

We cannot tell how most creators heard about Mapsurvey (#810). Of 315 sign-ups since
2026-09-01, `SignupAttribution` records 22% as `direct` and 34% as `google` landing on `/`
(probably brand search: they heard of us somewhere else first). Word of mouth, a teacher's
course, a conference or a LinkedIn post all look like one of those two buckets. The welcome
letter already asks "How did you hear about Mapsurvey?", but about 3% of recipients reply, so the
answer never becomes a number.

## What Changes

- The registration form gets an optional question "How did you hear about Mapsurvey?": a select
  with fixed choices (search engine, AI assistant, colleague or friend, teacher or course,
  conference or event, LinkedIn or social media, article or directory, other) plus a short text
  field that matters only for *other*. Leaving it blank never blocks a sign-up. A sign-up from an
  invitation does not see it (the invitation is the answer).
- `SignupAttribution` gains `heard_from` (the choice) and `heard_from_detail` (the *other* text,
  trimmed, capped at 200 characters), written in the same place as the observed source.
- `creator_registered` carries `heard_from` as an event property and in `$set_once`. The free
  text never leaves our database (it can name a person).
- The staff funnel dashboard shows registrations by self-reported source next to the observed
  source; the admin lists and filters by it.
- Out of scope, ops repo: the CRM sync copying the answer into Twenty and the welcome letter
  skipping its "how did you hear" line when the answer exists.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `signup-attribution`: adds the self-reported source, collected on the registration form,
  stored beside the observed one, forwarded to PostHog without the free text, and shown on the
  funnel dashboard.

## Impact

- `survey/models.py` (`SignupAttribution`: two fields) + one additive migration.
- `survey/abuse.py` (`RegistrationAbuseForm`: two optional fields), `survey/views.py`
  (registration view hands the cleaned answer to attribution), `survey/events.py`
  (`persist_signup_attribution`, the choice registry), `survey/product_events.py`,
  `survey/signals.py` (event properties).
- `django_registration/registration_form.html` (render + reveal the detail field).
- `survey/funnel.py`, `admin/funnel_dashboard.html`, `survey/admin.py`.
- Locale catalogs of every offered language plus `ru`.
- Tests: `survey/tests/test_signup_attribution.py`.
