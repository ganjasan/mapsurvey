## Why

GeoPackage, KML and Shapefile exports answer 500 for any survey with a long geo question name
(#806). `_write_vrt` writes each layer to `<workdir>/<question name>.geojson`; `_sanitize_filename`
strips forbidden characters but never bounds length, and Linux refuses a file name over 255 bytes.
Arabic is two bytes per character in UTF-8, so a 348-character question is 615 bytes. On
2026-12-07 a creator writing a master's thesis exported XLSX, CSV and ZIP, then Shapefile, and got
a server error. Fourteen surveys in three workspaces carry such names, two of the workspaces with
a published survey. The ZIP export "works" but its entry names are just as long, so it cannot be
unpacked on Linux or Windows either. A second, smaller defect hides the failure in metrics:
`data_exported` fires before the file is built, so a failed export counts as one.

## What Changes

- Every name that becomes a file name, a GIS layer name or an archive entry is bounded to 120 UTF-8
  bytes, cut on a character boundary, in the one helper `_sanitize_filename`. Prefixes and
  suffixes added on top (`v6_`, `layers_…_results`, `.results.geojson`, `_2`) stay well inside 255.
- Names are deduplicated after truncation: two questions whose first 120 bytes agree get `_2`, in
  the GIS formats (already, through `claim`) and now in the ZIP archive too.
- The temporary GeoJSON sources the VRT points ogr2ogr at get neutral names (`layer_<n>.geojson`);
  the layer name travels inside the collection as before.
- `data_exported` fires after the export was built, in the editor view and both API routes.
- The full question name is unchanged everywhere it is data: the GeoJSON `name`, the
  observations table's `question` column, sub-question columns.

## Capabilities

### Modified Capabilities

- `responses-export-formats`: names derived from creator text are bounded and deduplicated; the
  export event counts only exports that were produced.

## Impact

- `survey/export.py` (`_sanitize_filename`, `_write_vrt`, `write_legacy_zip`), `survey/views.py`,
  `api/v1/data.py`, `api/v1/responses.py`.
- Tests in `survey/tests/test_responses_export_formats.py`.
- No migration, no setting, no template.
