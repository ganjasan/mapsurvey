## MODIFIED Requirements

### Requirement: Import creates a workspace style from a valid document
`POST /org/<slug>/map-styles/import/` with a file SHALL refuse a file over 64 KB, a non-object, a wrong `format`, a `version` above 1, an unsupported `base`, a missing name or settings that fail the control schema, naming the reason on the library page; otherwise it SHALL create a workspace style named like the document — with ` (2)`, ` (3)` … appended when the name is taken — whose version 1 is `pending` with the normalised settings, enqueue `publish_map_style_version`, and emit `map_style_imported`. It SHALL need the `map_styles` feature, which every plan includes, and SHALL count nothing.

#### Scenario: Round trip
- **WHEN** a style is exported and the file is imported into another workspace
- **THEN** that workspace has a new style of the same name whose version 1 settings equal the exported settings as the editor's control schema normalises them, and is pending publication

#### Scenario: Name taken
- **WHEN** a document named "House style" is imported into a workspace that already has "House style"
- **THEN** the new style is named "House style (2)"

#### Scenario: Unknown keys are dropped, bad colours refused
- **WHEN** a document's settings carry `"layers": [...]` and `"water": "blue"`
- **THEN** the import is refused naming `water`, and a document with only the extra `layers` key imports without it

#### Scenario: Wrong format or version
- **WHEN** the file is not JSON, or `format` is not `mapsurvey-map-style`, or `version` is 2
- **THEN** nothing is created and the page says the file is not a Mapsurvey map style (or needs a newer Mapsurvey)

#### Scenario: Free workspace imports
- **WHEN** an import is posted in a Free workspace
- **THEN** the style is created

#### Scenario: Viewer cannot import or export
- **WHEN** a member with the viewer role posts an import or requests an export
- **THEN** both answer 403
