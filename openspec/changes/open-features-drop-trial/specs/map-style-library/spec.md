## MODIFIED Requirements

### Requirement: Creating a style is a Pro feature; using one is not
`billing/features.py` SHALL declare `map_styles` for every plan. The duplicate view SHALL pass
`require_feature('map_styles')`; nothing SHALL be counted when the row is created. Rename, delete,
the library page itself and selecting any existing style in a survey SHALL NOT be gated.

#### Scenario: Free workspace duplicates a preset
- **WHEN** an editor of a Free workspace posts a duplicate
- **THEN** the workspace style is created and no grant or counter is written

#### Scenario: Lapsed workspace keeps its maps
- **WHEN** a workspace's subscription lapses while a survey shows `style:<uuid>`
- **THEN** respondents still get that style's tiles and the settings panel still lists it

### Requirement: New style starts from a preset and opens the editor
The library SHALL offer owners, admins and editors a *New style* button whose menu lists the presets the generator can rebuild (Streets, Paper A, Paper B) with their preview tiles. Choosing one SHALL create a workspace style named "New style" — with ` (2)`, ` (3)` … when the name is taken — whose version 1 is `pending` with that preset's settings, enqueue its publication, and redirect to the new style's editor.

#### Scenario: New style from Paper B
- **WHEN** an editor of a Free workspace chooses *New style* → Paper B
- **THEN** a workspace style "New style" exists with version 1 `pending` carrying Paper B's settings, the publish task is enqueued, and the response redirects to its editor

#### Scenario: Second new style
- **WHEN** "New style" already exists and another is created
- **THEN** the new one is named "New style (2)"

#### Scenario: Menu lists rebuildable presets only
- **WHEN** an editor opens the library
- **THEN** the *New style* menu offers Streets, Paper A and Paper B and not Satellite or Topo; a viewer sees no *New style*
