## Why

A ranking question renders its items already ordered, each with a hidden input, so a respondent who never touches it submits the creator's order and the server stores it as a full ranking (#817). "Agrees with this order" and "skipped it" cannot be told apart, a required ranking can never be left unanswered, the first option gets a head start from every lazy answer, and the native HTML5 drag does nothing on a phone. On a live client survey 29 of 47 respondents submitted exactly the default order while none of the 18 who reordered put the first option first, and two wrote that they could not drag on their phone.

## What Changes

- The ranking widget becomes **tap in order of preference**: the ranking starts empty, the items sit in a pool shuffled per respondent, a tap puts an item in the next place, a tap on a ranked item returns it to the pool, and when one item is left it places itself. "Start over" empties the ranking.
- The widget submits values only for a COMPLETE ranking. An untouched or partial ranking submits nothing, so a required ranking shows the usual "required" note and an optional one is stored as unanswered.
- Works by tap, mouse and keyboard (items are buttons: Enter/Space ranks or returns); rank changes are announced to screen readers.
- A revisit restores the stored ranking — on the section, in geo pop-ups and in "Objects on the map" pop-ups (the pop-ups did not restore a ranking at all before).
- Drag-and-drop and its keyboard "pick up" mode are removed. **BREAKING** for respondents only in interaction; the stored format, validation, export and every read surface are unchanged.
- The type example in the question dialog shows taps instead of a reorder; the help centre describes the new interaction (EN + DE).
- New respondent strings go into every offered catalog.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `ranking-question`: "A ranking question asks for a strict total order" changes — the ranking starts empty with shuffled items, is built by tapping, and an untouched or incomplete ranking is no answer; revisit restoration extends to pop-ups.

## Impact

- `survey/templates/ranking.html`, `survey/assets/js/components/ranking.js`, ranking styles in `survey/assets/css/main.css`.
- `survey/forms.py` (`RankingWidget` context: ranked vs pool).
- Pop-up restore/collect in `survey/templates/base_survey_template.html` and `survey/templates/partials/layer_objects_block.html`.
- `survey/templates/editor/partials/question_preview_frame.html` (type-example animation), question type hint in `survey/question_types.py` and the dialog tip.
- `survey/locale/*/LC_MESSAGES/django.po|mo`.
- `help/src/content/docs/reference/question-types.md` and its `de` twin.
- No model, migration, API, MCP or export change. Existing answers are untouched.
