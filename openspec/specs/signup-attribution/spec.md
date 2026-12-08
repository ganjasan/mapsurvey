# signup-attribution Specification

## Purpose
TBD - created by archiving change funnel-monitoring. Update Purpose after archive.
## Requirements
### Requirement: Capture signup source at registration
The system SHALL capture the acquisition source of a new creator — the first external HTTP referrer
(classified into a source bucket), any UTM parameters (`utm_source`, `utm_medium`, `utm_campaign`)
and the landing path seen on the marketing flow — and SHALL persist it associated with the created
user on successful registration. First-touch values SHALL be stored in a first-party cookie that
lives 90 days, holds no user identifier, and is written only on marketing pages; a referrer whose
host is the site's own host SHALL never be recorded as the source.

#### Scenario: Referrer and UTM captured on successful registration
- **WHEN** a visitor arrives with an external referrer and/or UTM parameters and completes
  registration
- **THEN** a `SignupAttribution` record is created for the new user storing the raw referrer, the
  classified source bucket, the UTM triple and the landing path

#### Scenario: First touch survives a gap before signup
- **WHEN** a visitor lands from an external source, closes the browser, and registers from a direct
  visit twelve days later
- **THEN** the `SignupAttribution` record carries the original external source, not `direct`

#### Scenario: Internal hop never overwrites the source
- **WHEN** a visitor moves from the landing page to `/accounts/register/` and the only referrer on
  the registration request is the site itself
- **THEN** the recorded source is the value captured earlier, or `direct` when nothing was captured
  — never the site's own host

#### Scenario: Direct visit with no referrer
- **WHEN** a visitor registers with no referrer and no UTM parameters
- **THEN** a `SignupAttribution` record is created with the `direct` source and empty UTM fields
  (absence of source is recorded, not an error)

#### Scenario: Respondent pages never set the cookie
- **WHEN** a request is served under `/surveys/` or `/r/`
- **THEN** no first-touch cookie is written

#### Scenario: UTM parsing reuses existing helpers
- **WHEN** UTM parameters are read from the landing request
- **THEN** the system uses the existing `store_utm_in_session` / `_consume_utm_from_session`
  helpers and the existing `_classify_referrer` helper rather than duplicating parsing logic

### Requirement: Attribution capture never blocks a signup
Signup-source capture SHALL be fail-open: any error while reading, classifying, or persisting the
source SHALL be swallowed so that registration always completes.

#### Scenario: Persistence error does not fail registration
- **WHEN** creating the `SignupAttribution` record raises an exception
- **THEN** the registration still succeeds and the user account is created without attribution data

### Requirement: Signups-by-source breakdown on the dashboard
The funnel dashboard SHALL display a breakdown of registrations grouped by captured source bucket,
so signups can be attributed to channels from the ship date onward.

#### Scenario: Source breakdown renders
- **WHEN** a staff user opens the dashboard after attribution is live
- **THEN** the page shows registration counts grouped by source bucket (including a `direct`/unknown group)

#### Scenario: Historical signups appear under unknown source
- **WHEN** the breakdown includes users registered before attribution shipped
- **THEN** those users are grouped under an unknown/`direct` bucket (no retro-active source is fabricated)

### Requirement: Referrer classification recognises AI assistants and secondary search engines
`_classify_referrer` SHALL return the bucket `ai` for referrers from AI assistants (at least
chatgpt.com, chat.openai.com, perplexity.ai, gemini.google.com, claude.ai, copilot.microsoft.com)
and `search_other` for search engines other than Google and Bing (at least duckduckgo.com,
search.brave.com, yahoo.com, ecosia.org, startpage.com). When the referrer yields `direct` or
`other` but `utm_source` names an AI assistant, the bucket SHALL be `ai`.

#### Scenario: ChatGPT referrer
- **WHEN** the referrer host is `chatgpt.com`
- **THEN** the bucket is `ai`

#### Scenario: ChatGPT without referrer but with its UTM
- **WHEN** there is no referrer and `utm_source=chatgpt.com`
- **THEN** the bucket is `ai`

#### Scenario: DuckDuckGo referrer
- **WHEN** the referrer host is `duckduckgo.com`
- **THEN** the bucket is `search_other`

#### Scenario: Google and Bing unchanged
- **WHEN** the referrer host is `www.google.de` or `www.bing.com`
- **THEN** the bucket is `google` or `bing` respectively

### Requirement: Attribution is forwarded to PostHog as first-touch person properties
On registration the `creator_registered` event SHALL carry a `$set_once` block with
`first_source_bucket`, `first_referrer_host`, `first_utm_source`, `first_utm_medium`,
`first_utm_campaign` and `first_landing_path` taken from the persisted `SignupAttribution`. The
values SHALL be set-once so a later write never replaces the first touch. Forwarding SHALL be
fail-open and SHALL NOT include the raw referrer URL.

#### Scenario: Registration event carries first touch
- **WHEN** a creator registers with a captured source
- **THEN** the emitted `creator_registered` event contains `$set_once` with the six first-touch
  properties and no raw referrer URL

#### Scenario: PostHog unavailable
- **WHEN** PostHog is unconfigured or the capture raises
- **THEN** registration and the `SignupAttribution` write complete normally

### Requirement: Existing attribution rows are backfilled to PostHog
The `sync_posthog_person_properties` command SHALL send the same six first-touch properties for
every existing `SignupAttribution` row using a set-once write, and SHALL offer a `--reclassify`
option that recomputes `source_bucket` from the stored `raw_referrer` and UTM with the current
classifier, treating the site's own host as `direct`, before sending.

#### Scenario: Spoiled rows are repaired before sending
- **WHEN** the command runs with `--reclassify` over a row whose `raw_referrer` host is the site
  itself and bucket is `other`
- **THEN** the row's bucket becomes `direct` (or the UTM-derived bucket) and that value is what
  reaches PostHog

#### Scenario: Backfill never overwrites a live value
- **WHEN** a person already has `first_source_bucket` set from a live registration
- **THEN** the backfill leaves it unchanged

### Requirement: The registration form asks how the creator heard about Mapsurvey
The registration form SHALL offer an optional question "How did you hear about Mapsurvey?" with
the fixed choices `search`, `ai`, `colleague`, `teacher`, `event`, `social`, `article` and
`other`, and a short free-text field that is kept only when the choice is `other`. Leaving the
question blank SHALL never block a registration. A registration that carries a workspace
invitation SHALL NOT show the question.

#### Scenario: Blank answer registers normally
- **WHEN** a visitor registers without answering the question
- **THEN** the account is created and its `SignupAttribution` row has empty `heard_from` and
  `heard_from_detail`

#### Scenario: A fixed choice is stored
- **WHEN** a visitor registers choosing "Teacher or course"
- **THEN** the creator's `SignupAttribution` row has `heard_from = "teacher"` and an empty
  `heard_from_detail`

#### Scenario: Other keeps its text, trimmed and capped
- **WHEN** a visitor registers choosing "Other" and typing "  a podcast about planning  "
- **THEN** the row has `heard_from = "other"` and `heard_from_detail = "a podcast about planning"`,
  and a longer text is cut to 200 characters

#### Scenario: Detail without Other is dropped
- **WHEN** a visitor chooses "Colleague or friend" and the detail field also holds text
- **THEN** the row has `heard_from = "colleague"` and an empty `heard_from_detail`

#### Scenario: An unknown value is refused, not stored
- **WHEN** a request posts a `heard_from` value that is not one of the choices
- **THEN** the form reports an error on that field and no account is created

#### Scenario: Invited sign-up does not see the question
- **WHEN** a visitor opens the registration form from a workspace invitation
- **THEN** the form does not render the question

### Requirement: The self-reported source reaches PostHog without the free text
The `creator_registered` event SHALL carry `heard_from` both as an event property and inside its
`$set_once` block, empty when the creator did not answer. `heard_from_detail` SHALL NOT be sent
to PostHog.

#### Scenario: Answer forwarded
- **WHEN** a creator registers choosing "AI assistant"
- **THEN** `creator_registered` carries `heard_from = "ai"` as an event property and in
  `$set_once`

#### Scenario: Free text stays home
- **WHEN** a creator registers choosing "Other" with a detail text
- **THEN** no property of `creator_registered` contains that text

### Requirement: The funnel dashboard shows the self-reported source
The staff funnel dashboard SHALL show recent registrations grouped by `heard_from` next to the
observed-source breakdown, with unanswered registrations grouped as "not answered".

#### Scenario: Breakdown renders
- **WHEN** a staff user opens the dashboard after creators answered the question
- **THEN** the page lists registration counts per self-reported choice and a "not answered" group
