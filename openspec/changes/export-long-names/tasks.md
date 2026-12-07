## 1. Names

- [x] 1.1 `_sanitize_filename` bounds the result to 120 UTF-8 bytes on a character boundary
- [x] 1.2 `_write_vrt` writes its sources as `layer_<n>.geojson`
- [x] 1.3 `write_legacy_zip` deduplicates geo layer entry names after truncation

## 2. Event

- [x] 2.1 `data_exported` after `export_response` in `download_data`, `api/v1/data.py::export`, `api/v1/responses.py` link download

## 3. Tests

- [x] 3.1 Long Arabic question: zip, gpkg, kml, shp all 200; names within budget
- [x] 3.2 Two long names with a common prefix: distinct entries in zip and shp
- [x] 3.3 A failed export emits no `data_exported`
