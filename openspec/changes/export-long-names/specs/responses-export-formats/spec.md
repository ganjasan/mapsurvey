## ADDED Requirements

### Requirement: Names derived from creator text fit every file system

The export SHALL bound every file name, GIS layer name and archive entry name it derives from creator text (survey name, question name, layer name, upload name) to at most 120 UTF-8 bytes before its own prefixes and suffixes, cut on a character boundary, so that no entry exceeds the 255-byte file name limit of common file systems. Names SHALL be unique within one export after cutting; a clash gets a numeric suffix. The full creator text SHALL stay unchanged where it is data (the GeoJSON `name`, the observations table's `question` column, attribute names).

#### Scenario: A long Arabic question exports in every format
- **GIVEN** a point question whose name is 350 Arabic characters (about 700 bytes) with one answer
- **WHEN** the survey is exported as zip, gpkg, kml and shp
- **THEN** every response is 200 and every file or entry name derived from the question is at most
  120 bytes plus the export's own prefix and extension

#### Scenario: Two long names with the same beginning stay apart
- **GIVEN** two geo questions whose names agree in their first 200 bytes
- **WHEN** the survey is exported as zip and as shp
- **THEN** the two questions produce two distinct entries, the second with a `_2` suffix

### Requirement: The export event counts produced exports only

`data_exported` SHALL be emitted after the export file was built, so a request that fails
(a conversion error, a server error) emits no event.

#### Scenario: A failed export emits nothing
- **WHEN** an export fails while building the file
- **THEN** no `data_exported` event is emitted
