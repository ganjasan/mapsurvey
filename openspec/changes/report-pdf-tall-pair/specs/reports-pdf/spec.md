## MODIFIED Requirements

### Requirement: A report is laid out as an A4 document from the page's own numbers
The system SHALL produce a PDF of a report from the same payload its page renders — the live
aggregates, or the snapshot of a frozen report — containing the opening and every visible block in
order, with the report's address and the page number in the footer of every page. It SHALL count
nothing itself, and a masked count SHALL read as on the page. Two half-width blocks that sit side
by side SHALL be laid out one after the other at full width when the pair is taller than a page.

#### Scenario: The numbers equal the page
- **WHEN** a frozen report with a live number, a chart and a cross-tab is rendered after more answers arrived
- **THEN** the PDF's text holds the numbers of the snapshot, as the page does

#### Scenario: A masked cell
- **WHEN** the cross-tab has a group under K
- **THEN** the PDF reads "<3" there and nowhere holds the hidden number as that cell

#### Scenario: Every block kind
- **WHEN** a report holds a heading, text with a list, key numbers, quotes, a picture, a chart, an engagement block, a cross-tab and a map
- **THEN** the PDF is produced and its text holds the heading, the list items, the numbers, the quotes and the address

#### Scenario: Hidden blocks stay out
- **WHEN** a report has a hidden text block
- **THEN** the PDF does not hold its text

#### Scenario: A pair taller than a page
- **WHEN** a half-width cross-tab too tall for one page sits next to another half-width block
- **THEN** the PDF is produced and holds both blocks
