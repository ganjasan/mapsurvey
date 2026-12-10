## MODIFIED Requirements

### Requirement: Responses and export over the API
`GET /surveys/{uuid}/responses` SHALL list non-empty sessions of the survey's version family (empty
sessions are never listed; there is no parameter for them), each with its Responses ordinal `#N`,
timestamps, language, validation status and answers keyed by question code (geometry as GeoJSON,
sub-answers nested under their feature), never sessions of another survey, never respondent IP or
user agent, never `SurveyEvent` data. `GET /surveys/{uuid}/export?format=` SHALL stream exactly what
`download_data` streams for the same parameters, count against `cap.export`, and emit `data_exported`
with `surface="api"`.

#### Scenario: Export parity
- **WHEN** the API exports `format=xlsx` and the browser downloads `?format=xlsx` for the same survey
- **THEN** the two files have identical sheets and rows

#### Scenario: Empty sessions never listed
- **WHEN** a survey has one empty and one answered session
- **THEN** `/responses` lists one item, whatever parameters are sent
