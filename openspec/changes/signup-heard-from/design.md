## Context

`SignupAttribution` (one row per creator) records the *observed* first touch: a referrer bucket,
the UTM triple and the landing path from the `ms_ft` cookie. The row is written by
`persist_signup_attribution(user, request)`, called first from the `user_registered` receiver
`emit_registration_event` (so `creator_registered` can carry the first touch), then again from
the view's `register()` as a no-op. `RegistrationAbuseForm` is django-registration's
`RegistrationForm` (a `User` ModelForm) plus a honeypot and `accept_terms`; extra form fields are
ignored by `form.save()`.

## Goals / Non-Goals

**Goals:** a self-reported source on as many sign-ups as possible, at no cost to sign-up
completion; stored beside the observed source so the two can be compared; visible in PostHog and
on the staff dashboard.

**Non-Goals:** asking anyone who already has an account; asking inside the editor or on the
start page (#335 keeps one click per card); the CRM sync and the welcome-letter change (ops repo).

## Decisions

**D1. Registration form, optional select.** The welcome letter gets ~3% replies; a card after
sign-in would sit in front of the start page. A visitor on the registration form is already
filling fields, so one optional select costs little. A select rather than radio chips: eight
options as chips would double the card's height on a phone.

**D2. Fixed choices in one registry, `events.HEARD_FROM_CHOICES`.** Values are stable slugs
(`search`, `ai`, `colleague`, `teacher`, `event`, `social`, `article`, `other`); labels are
translated. Order puts the two channels we cannot observe at all (colleague, teacher) near the
top, after search and AI, which people pick by reflex. The form, the dashboard and the admin all
read the registry.

**D3. Detail only for `other`.** The text field is always in the HTML (it works without JS) and a
few lines of inline script show it only when *other* is selected. The form's `clean()` drops the
text for any other choice, trims it and caps it at 200 characters.

**D4. The view hands the answer to attribution through the request.** `register()` sets
`request.signup_heard_from = (choice, detail)` before `super().register(form)`, so the receiver,
which only gets the request, writes the row with the answer in one insert.
`persist_signup_attribution` reads `getattr(request, 'signup_heard_from', None)`. Alternatives
rejected: re-reading `request.POST` in `events.py` would validate twice; writing the answer in a
second step after the signal would make the event fire before the answer exists.

**D5. PostHog gets the slug, never the text.** `heard_from` goes into the event properties and
into `$set_once` (an empty string when unanswered, like the first-touch keys, so a later write
cannot fill it). The detail text can name a person, so it stays in our database and in the admin.
The existing backfill command is not extended: before this change nobody answered.

**D6. Invited sign-ups do not see it.** The view removes both fields from the form when
`_invitation()` is set. Nothing is stored for them. The invitation already says how they came.

**D7. Two nullable-free CharFields, additive migration.** `heard_from` (max 20, blank) and
`heard_from_detail` (max 200, blank), default `''`. Adding columns with a constant default is safe
in the pre-deploy migration on Postgres 11+.

## Risks / Trade-offs

- [One more field on the sign-up form could lower completion] → it is optional, placed after the
  password fields and before the terms checkbox, and the `creator_registered` volume can be
  compared week on week after deploy.
- [Self-reports are noisy (people pick "search" for a brand search after a colleague's tip)] →
  the observed bucket stays next to it; the two together are the reading, never one alone.
- [The free text can hold personal data] → never sent to PostHog; staff-only in the admin.
