# free-plan-limit-announcement Specification

## Purpose
Who is told about the free plan's response limit (from 12 January 2027, the first 50 responses of each survey), where, until when, and what they can do from the notice. Created by change free-plan-limit-announcement (#819).
## Requirements
### Requirement: The announcement audience is every creator of a free workspace before the switch-on date

The announcement SHALL be shown to a signed-in creator on editor pages (pages extending the editor base or the dashboard base) when their active workspace's plan is not Pro and the current date is before `FREE_RESPONSE_LIMIT_FROM` (12 January 2027). A workspace on the Pro trial is not on Pro. Respondent surfaces (`/surveys/`, `/r/`) and pages without an active workspace SHALL show nothing. From the switch-on date the announcement SHALL stop on every surface.

#### Scenario: A free workspace sees the announcement

- **WHEN** a member of a free workspace opens an editor page on 10 December 2026
- **THEN** the page carries the announcement

#### Scenario: A Pro workspace sees nothing

- **WHEN** a member of a workspace with an active Pro subscription opens the same page
- **THEN** no modal, strip or notice about the limit is rendered

#### Scenario: A trial workspace is told

- **WHEN** the active workspace is on the Pro trial but not subscribed
- **THEN** the announcement is shown, because the trial does not lift the limit

#### Scenario: The announcement ends on the switch-on date

- **WHEN** a member of a free workspace opens an editor page on 12 January 2027
- **THEN** the announcement is not rendered

### Requirement: The modal opens once and any way of closing it counts as read

The first editor page a creator in the audience opens SHALL open a modal stating: the date; that the free plan will show and export the first 50 responses of each survey, existing and closed surveys included; that collection never stops and respondents notice nothing; that export works in full until the date. It SHALL list up to five of the active workspace's surveys whose response count is above 50, with their counts. It SHALL offer *See Pro* (the workspace billing page), an academic / non-profit contact and an agency / consultancy contact (each opening the support chat with the reason sent as context, falling back to an email to the owner's public address when the chat is not configured), and *Learn more* (the help centre page, when the help site is configured). The creator SHALL be able to close the modal with ×, Escape, a backdrop click or any of its controls (**Got it**, a contact, *See Pro*, *Learn more*, a survey link); every one of them SHALL store the acknowledgement time on the creator's preferences. A creator with a stored acknowledgement SHALL never get the modal again on its own.

#### Scenario: First visit opens the modal

- **WHEN** a creator in the audience without an acknowledgement opens the dashboard
- **THEN** the page opens the announcement modal on load

#### Scenario: Got it is remembered

- **WHEN** the creator presses Got it
- **THEN** `CreatorPreferences.limit_announcement_seen_at` is set and the next page does not open the modal on load

#### Scenario: Closing with × is remembered too

- **WHEN** the creator closes the modal with × or Escape
- **THEN** the acknowledgement is stored and the next page does not open the modal on load

#### Scenario: Surveys over the limit are named

- **WHEN** the active workspace has a survey with 120 responses and another with 30
- **THEN** the modal names the first with its count and not the second

#### Scenario: Contacts carry the reason

- **WHEN** the creator presses the academic / non-profit contact
- **THEN** the support chat opens with `limit_reason: academic_nonprofit` in the context sent to the agent

### Requirement: A strip stays on every editor page until the creator closes it

While the creator is in the audience, every editor page SHALL show a one-line strip with the date and the limit, whether or not the modal was acknowledged, until the creator closes it with its ×. Closing SHALL be stored on the creator's preferences (`limit_strip_closed_at`) and hide the strip on every page and device. Its *Details* control SHALL open the same modal content.

#### Scenario: The strip survives acknowledgement

- **WHEN** a creator who pressed Got it opens another editor page before the date
- **THEN** the strip is shown and the modal does not open on load

#### Scenario: A closed strip stays closed

- **WHEN** the creator closes the strip with ×
- **THEN** no later editor page shows it

### Requirement: On Responses of a survey above the limit the strip names that survey

A page SHALL carry at most one announcement banner (owner, 2026-12-10). On the Responses page of a survey whose response count is above `FREE_RESPONSE_LIMIT`, the strip SHALL name that survey's count and the date and offer *Export data* (the page's export dialog) and *See Pro* instead of its general text. The response count SHALL be the non-empty, not trashed sessions of the survey's version family, moderated ones included (the Responses headline's definition). Closing the strip there closes it everywhere.

#### Scenario: A big survey gets the survey strip

- **WHEN** a free workspace opens Responses of a survey with 51 non-empty sessions
- **THEN** the one strip on the page shows 51 and the date, with Export data

#### Scenario: A small survey gets the general strip

- **WHEN** the survey has 50 non-empty sessions and 40 empty ones
- **THEN** the strip shows its general text without a survey count

### Requirement: Every announcement interaction is an event with ids only

The server SHALL emit `limit_announcement_shown` when the page reports that it opened the modal on load (rendering alone emits nothing, so a page nobody saw is not counted), `limit_announcement_acknowledged` when the modal is closed (with `how`: `got_it` or `close`), and `limit_announcement_clicked` with `target` (`pro`, `academic_nonprofit`, `agency`, `help`, `export`, `details`, `close`) and `surface` (`modal`, `strip`, `responses`) on each control. Events SHALL carry the workspace id and, on Responses, the survey id; never names, slugs or counts of respondents' data beyond the number of surveys over the limit.

#### Scenario: A click is recorded

- **WHEN** the creator presses See Pro in the modal
- **THEN** `limit_announcement_clicked` is emitted with `target=pro` and `surface=modal`

### Requirement: Public documents state the limit before it applies

The Terms of use SHALL state the free-plan limit and its effective date, and `TERMS_UPDATED` SHALL carry the date of that edit. The help centre SHALL have a page on the limit that the product links through the help-link registry. Marketing and help pages SHALL NOT promise unlimited responses on the free plan.

#### Scenario: Terms carry the limit

- **WHEN** anyone opens `/terms/`
- **THEN** the general terms state that from 12 January 2027 the free plan shows and exports the first 50 responses of each survey
