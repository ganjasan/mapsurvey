## Why

The market guide card added in #831 sits inside the "Who it's for" grid ("Built for people who
shape places"), so it reads as a fifth audience rather than a pointer to the comparison (owner,
2026-12-11, #833).

## What Changes

- The guide card leaves the `use-cases` section and gets its own section, `id="guide"`, between
  "Who it's for" and the demo call to action. Text, link, tool count and translations are
  unchanged; no new strings.
- The card CSS moves from the `use-case-card--guide` modifier to a `guide-promo` block.

## Capabilities

### Modified Capabilities

- `market-guide-hub`: the homepage card lives in its own section, not in "Who it's for".

## Impact

`survey/templates/landing.html`, `survey/assets/css/landing.css`,
`survey/tests/test_market_guide_hub.py`.
