## Why

The "How did you hear about Mapsurvey?" question (change signup-heard-from, #810) shows
"Choose one (optional)" as its empty choice. The word invites skipping: in the first days most new
registrations land in "not answered" on the funnel dashboard. The question stays optional — a
blank answer must never cost a sign-up — but the form does not need to announce it.

## What Changes

- The empty choice reads "Choose an option" (new msgid, so it does not collide with the paper
  form's "Choose one", which translators rendered as "choose one answer").
- Nothing else: `required=False` stays, a blank answer registers normally, no required marker is
  added.

## Capabilities

### Modified Capabilities

- `signup-attribution`: new requirement — the question is optional but carries no "optional" mark.

## Impact

- `survey/abuse.py` — the placeholder string.
- `survey/locale/*/LC_MESSAGES/django.po` + `.mo` for the offered catalogs and `ru`.
- Test in `survey/tests/test_signup_attribution.py`.
