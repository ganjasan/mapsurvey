## Why

Change `open-features-drop-trial` (#823) made the free-plan response limit the one paywall and put
the owner's full support into Pro. The owner then took the planning-firm playbook of epic #801
further (2026-12-11, #827): sell like the closest competitor, in three shapes —
win the project for free, pay per project, or pay a flat price for access.

- **Free, $0: win the project.** Every feature. The first 50 responses of each survey can be seen and exported.
- **Pro, $49 a month or $490 a year: run your surveys yourselves.** Every response and no badge.
  Self-serve through PayPro, unchanged. Our hands-on support is no longer part of it.
- **Project, from $1,500: run the project with us.** We build the proposal with the client. When
  they win, we run the engagement together and prepare the final report. At the end the workspace
  and its data go to their client. It cannot be bought with a button: "Talk to us".

Academic work keeps Pro free under the academic programme. Non-profits get Pro at a price agreed with them, from $0 (owner, 2026-12-11).
Cities take Pro or a Project.

The owner also asked that the UI describe the free plan as it works after 12 January 2027, with no
date. The limit itself still switches on on 12 January as announced, and the announcement modal,
strip, Terms and the help page about the limit keep the date.

## What Changes

- **Plan cards** (`partials/_plan_cards.html`, the one template that names a price):
  - The cards are Free, Pro and **Project**. Project replaces "Done for you" and shows "from $1,500 per project".
  - Free bullets carry no date.
  - The Pro card loses the support bullet.
  - On public pages Project is the featured card; on Plan & billing Pro is.
- **Registry**: the `pro_help` feature is retired. Support is a Project relationship, not a plan
  gate, so `unbranded` is the only Pro-only feature.
- **Project enquiry**: `/org/<slug>/help/` becomes "Run a project with us", open to every member of
  every workspace. The same form and the same mails. The `pro_help_requested` event name is kept for
  continuity. The menu entry carries no Pro mark.
- **`/services/`** becomes the Project page: how a project runs, from the tender to the handoff.
- **`/pricing/`**: hero, meta, FAQ ("How is a Project priced?", "Academic or non-profit?", "Is the
  free plan a trial?") without the date.
- **Dateless free-plan copy** on the category landings, the market guide and the Mapsurvey vendor
  fact.
- The help pages (EN+DE) on plans, the FAQ and start-here describe the three shapes, with no date
  outside the free-plan-limit page. The What's new card of #823 is amended.
- Leftover `trial_ending.txt` / `trial_started.txt` mails of #823 are deleted.

## Capabilities

### Modified Capabilities

- `pricing`: three cards Free / Pro / Project, the Project figure, no date.
- `plan-entitlements`: `unbranded` is the only Pro-only feature.
- `pro-help-channel`: the form is the Project enquiry, open to every workspace; no Pro mark.
- `expert-help-service`: `/services/` describes the Project.

## Impact

- No migrations. `ProHelpRequest` rows and the `pro_help_requested` event are unchanged.
- PayPro products are unchanged; a Project workspace gets Pro by hand, as academic comps do today.
- Translations: German for the marketing pages; creator strings into every offered catalog.
