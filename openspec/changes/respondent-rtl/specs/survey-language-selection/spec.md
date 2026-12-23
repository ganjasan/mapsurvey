## ADDED Requirements

### Requirement: Respondent pages follow the writing direction of the survey language
Every respondent page SHALL declare the language it is rendered in and that language's writing direction on its root element. The direction SHALL be decided in one place, from the list of right-to-left languages the framework already keeps. A right-to-left page SHALL mirror its layout around the map (panel side, map controls), as map services in Arabic and Hebrew do, while the map imagery itself is never mirrored.

#### Scenario: Section page in a right-to-left language
- **WHEN** a respondent with an English browser opens a section of a survey taken in Arabic, Hebrew, Persian or Urdu
- **THEN** the page MUST carry `lang` of that language and `dir="rtl"`

#### Scenario: Pages around the survey in a right-to-left language
- **WHEN** the thanks page, the password gate, the closed, not-yet-open or unavailable page, or the report page renders for such a survey
- **THEN** it MUST carry `dir="rtl"`

#### Scenario: Left-to-right languages are unchanged
- **WHEN** a respondent page renders in a left-to-right language
- **THEN** it MUST carry `dir="ltr"`

#### Scenario: Creator pages stay left-to-right
- **WHEN** a creator opens a page of the editor after taking a survey in Arabic in the same browser
- **THEN** the page MUST carry `dir="ltr"`

#### Scenario: The layout around the map mirrors
- **WHEN** a map section whose panel sits at the start of the line (the default) renders right-to-left
- **THEN** the panel MUST sit on the right and the map controls (zoom, "Locate me", layers, address search) on the mirrored corners

#### Scenario: The creator's panel side is read as start or end
- **WHEN** a creator put the panel at the end of the line ("right") and the section renders right-to-left
- **THEN** the panel MUST sit on the left

#### Scenario: The map itself is not mirrored
- **WHEN** a section with a map renders right-to-left
- **THEN** the map imagery, its attribution and coordinates MUST stay as in a left-to-right page, while the text of a map pop-up and the address search MUST follow the page direction

#### Scenario: Arabic-script and Hebrew text has a font made for it
- **WHEN** a respondent page renders in Arabic, Persian, Urdu or Hebrew
- **THEN** it MUST link a font covering that script, and a left-to-right page MUST NOT load it

### Requirement: A language picked for another survey does not carry over
A section of a survey SHALL render in the language picked in this browser session only when the survey offers that language. Otherwise a single-language survey SHALL use its own language and a multilingual survey SHALL ask again.

#### Scenario: Section link of a single-language survey after another survey
- **WHEN** a respondent who picked German for one survey opens a section link of an Arabic-only survey
- **THEN** the section MUST render in Arabic, right-to-left

#### Scenario: Section link of a multilingual survey after another survey
- **WHEN** the same respondent opens a section link of a survey offering English and Hebrew
- **THEN** they MUST be sent to that survey's language screen

## MODIFIED Requirements

### Requirement: Language selection screen displays all available languages
The system SHALL display all languages configured for the survey on the language selection screen.

#### Scenario: Language list display
- **WHEN** the language selection screen is shown
- **THEN** all languages from the survey's language list MUST be displayed as selectable options

#### Scenario: Language display format
- **WHEN** languages are displayed on the selection screen
- **THEN** each language MUST be shown with its native name (e.g., "English", "Русский", "Deutsch", "Հայերեն")

#### Scenario: Each option in its own direction
- **WHEN** the language selection screen offers a right-to-left language
- **THEN** that option MUST carry its own `lang` and `dir="rtl"`, whatever the direction of the page around it
