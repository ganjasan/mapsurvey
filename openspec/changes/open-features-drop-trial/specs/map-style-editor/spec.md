## MODIFIED Requirements

### Requirement: Save publishes a new version and leaves live surveys where they are
Saving SHALL create `MapStyleVersion` number `last + 1` with the cleaned settings, status `pending`, enqueue `publish_map_style_version`, record the name, and emit `map_style_saved`. Saving SHALL need the `map_styles` feature, which every plan includes. While the latest version is `pending`, a further save SHALL be refused with 409. A published survey pinned to an earlier version SHALL keep showing it.

#### Scenario: Save creates version 2
- **WHEN** an editor saves changed settings on a style with one ready version
- **THEN** version 2 exists as `pending` with those settings, the task is enqueued with its id, and the survey that pins version 1 still resolves to version 1's tiles

#### Scenario: Save while pending
- **WHEN** a save is posted while the latest version is `pending`
- **THEN** the response is 409 and no version is created

#### Scenario: Free workspace saves
- **WHEN** a save is posted in a Free workspace
- **THEN** the version is created
