## ADDED Requirements

### Requirement: The homepage carries a guide card
The homepage (`/`, `/de/`, `/ru/`) SHALL show, in the "Who it's for" section under the audience
cards, one full-width card that links to `/participatory-mapping-tools/` (the language's own
version where one exists). The card SHALL name the guide, state the number of tools counted from
`survey.vendors.VENDORS` (never a hand-written number) and carry the call to action "Open the
comparison".

#### Scenario: English homepage
- **WHEN** `/` is rendered
- **THEN** the `use-cases` section contains a card linking to `/participatory-mapping-tools/` whose text contains `len(VENDORS)` followed by " tools side by side"

#### Scenario: German homepage
- **WHEN** `/de/` is rendered
- **THEN** the card is in German and links to `/de/participatory-mapping-tools/`
