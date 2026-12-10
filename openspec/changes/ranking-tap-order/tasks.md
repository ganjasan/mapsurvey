## 1. Widget

- [x] 1.1 `RankingWidget.get_context`: split items into `ranked` (stored order, when valid) and `pool`; keep `_ordered`
- [x] 1.2 `ranking.html`: hint, ranked `<ol>`, empty note, pool `<ul>` of buttons, Start over, inputs container (pre-filled only for a stored ranking), live status, translated JS messages in `data-` attributes
- [x] 1.3 `ranking.js`: shuffle when nothing ranked, tap/keyboard rank and return, last item auto-places, inputs only when complete, renumber, announce, `window.setRanking(root, name, codes)`
- [x] 1.4 CSS: ranked/pool lists, empty rank badge, Start over; drop drag styles

## 2. Pop-ups

- [x] 2.1 Geo pop-up: restore via `setRanking`; drop ranking properties before collecting
- [x] 2.2 Objects pop-up: restore via `setRanking`

## 3. Editor surfaces

- [x] 3.1 Type-example animation: tap sequence instead of reorder
- [x] 3.2 Type hint (`question_types.py`) and dialog tip wording

## 4. Strings, help

- [x] 4.1 New respondent strings in every catalog, compile `.mo`
- [x] 4.2 Help centre question-types row (EN, DE)

## 5. Tests and checks

- [x] 5.1 Tests: untouched render has no inputs and no ranks; revisit pre-renders ranked items with inputs in order; strings translated (GIVEN/WHEN/THEN)
- [x] 5.2 Browser check on a phone viewport (touch) and keyboard: untouched Next shows required, taps store the tapped order, revisit restores, geo pop-up round-trip
- [x] 5.3 Run `survey.tests.test_ranking_question` and the i18n hygiene tests
