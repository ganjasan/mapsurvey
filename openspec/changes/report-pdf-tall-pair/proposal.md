## Why

A report with two half-width blocks side by side cannot be exported to PDF when the pair is taller
than one A4 page (#863). `build_pdf` puts the pair into one row of a two-column table, a reportlab
table row never splits across pages, and the layout raises `LayoutError`: the job fails and the
editor reads "The PDF could not be made. Try again." Retrying never helps. Production saw it four
times in December 2026, all on one report with a half-width cross-tab.

## What Changes

- `reports/pdf.py::build_pdf` measures a half-width pair before using it. A pair taller than the
  page frame is laid out one block after the other at full width, where the blocks split across
  pages as any full-width block does.
- Regression test in `survey/tests/test_reports_pdf.py`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `reports-pdf`: the document requirement gains a scenario — a side-by-side pair taller than a page
  still produces a PDF.

## Impact

`reports/pdf.py`, `survey/tests/test_reports_pdf.py`. No model, API or page change; the report page
itself keeps the pair side by side.
