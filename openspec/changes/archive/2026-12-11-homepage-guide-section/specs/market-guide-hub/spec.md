## MODIFIED Requirements

### Requirement: The homepage carries a guide card
The homepage (`/`, `/de/`, `/ru/`) SHALL show the guide as its own section (`id="guide"`), placed
after the "Who it's for" section and before the demo call to action, and NOT inside "Who it's for".
The section SHALL hold one card that links to `/participatory-mapping-tools/` (the language's own
version where one exists). The card SHALL name the guide, state the number of tools counted from
`survey.vendors.VENDORS` (never a hand-written number) and carry the call to action "Open the
comparison".

#### Scenario: English homepage
- **WHEN** `/` is rendered
- **THEN** the `guide` section contains a card linking to `/participatory-mapping-tools/` whose text contains `len(VENDORS)` followed by " tools side by side"
- **AND** the `use-cases` section contains no link to the guide

#### Scenario: German homepage
- **WHEN** `/de/` is rendered
- **THEN** the card is in German and links to `/de/participatory-mapping-tools/`
