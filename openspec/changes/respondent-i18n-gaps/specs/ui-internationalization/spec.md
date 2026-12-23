## ADDED Requirements

### Requirement: Map controls and client-side messages are translatable
The system SHALL render every respondent-visible text produced by Leaflet controls and respondent
JavaScript from translation catalogs, including control titles and screen-reader announcements.

#### Scenario: Map control titles
- **WHEN** a respondent of a German survey hovers the zoom, locate or layers control
- **THEN** the title and aria-label MUST be the German translation

#### Scenario: Basemap names
- **WHEN** a survey offers more than one basemap
- **THEN** the basemap names in the layers control MUST be translated

#### Scenario: Dropdown search placeholder
- **WHEN** a respondent of a Hindi survey opens a dropdown choice question
- **THEN** the search field placeholder MUST be the Hindi translation

#### Scenario: File upload errors
- **WHEN** a file upload fails, is too large, or a required file is missing
- **THEN** the error text MUST be in the survey language

#### Scenario: Thanks-page share button
- **WHEN** a respondent of a survey in any supported language reaches the thanks page
- **THEN** the share button and its "copied" confirmation MUST be in that language

#### Scenario: Password-gate error
- **WHEN** a respondent enters a wrong password on the gate of a German survey
- **THEN** the error message MUST be the German translation

#### Scenario: Public results captions
- **WHEN** a public results page of a French survey shows an objects table or a spray grid
- **THEN** its column header and caption MUST be the French translation
