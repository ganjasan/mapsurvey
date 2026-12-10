## Context

`ranking.html` renders every item as a draggable `<li>` with a hidden input under the question's field name, in the creator's order (or the stored order on a revisit). The section POST reads `getlist(code)` and stores the list only when it is a permutation of the item codes. Required is enforced on the client only: `base_survey_template.html` treats a required card as answered when any non-disabled input inside it has a value. So the hidden inputs that are always present make every ranking "answered".

Six variants were mocked on the real survey question (`ranking-variants.mockup.html` in this folder); the owner chose variant 1, tap in order of preference.

## Goals / Non-Goals

**Goals:** no interaction = no answer; works on phones; no head start for any option; revisit restores the stored ranking everywhere a ranking can appear (section, geo pop-up, objects pop-up).

**Non-Goals:** tier list, pairwise, best/worst display styles; flagging existing rows that equal the default order; any server, model, export or API change.

## Decisions

1. **Inputs exist only for a complete ranking.** The widget keeps a separate `[data-ranking-inputs]` container and writes one hidden input per item there, in rank order, only when every item is ranked; otherwise it is empty. This makes the existing client required check, the existing server permutation check and pop-up `serializeArray()` all correct with no change to them. A partial ranking is therefore "no answer" — the alternative (store partial orders) would need a new storage rule and export semantics.
   - Considered: inputs per ranked item as you go. Rejected: a partial ranking would pass the required check and then be dropped by the server.

2. **Items are `<button type="button">`s moved between two lists** (`[data-ranking-ranked]` `<ol>` and `[data-ranking-pool]` `<ul>`). Buttons give Enter/Space and focus for free; one click handler covers touch, mouse and keyboard. After a move the focus goes to the next pool item (so a keyboard user can rank by pressing Enter repeatedly), or to the moved item when the pool is empty. An `aria-live` status announces "Ranked 2: X" / "Removed: X" from templates the server renders with `{% trans %}` into `data-` attributes.

3. **Shuffle on the client, at init, only when nothing is ranked.** The server renders the pool in the creator's order; `ranking.js` shuffles it (Fisher–Yates) per page view. A server-side shuffle would make the editor's "Respondent sees" pane reorder on every keystroke and complicate tests; the respondent page is JS-only anyway. The type-example frame and the editor pane do not load `ranking.js`, so they show the creator's order and sit still.

4. **The last item places itself only on a pool selection.** Returning a ranked item never triggers it, or returning the auto-placed item would put it straight back.

5. **Revisit.** Section: `RankingWidget._ordered` keeps its role; the context now splits into `ranked` (the stored order, inputs pre-rendered) and `pool` (everything, when nothing is stored). Pop-ups: the restore loops cannot set hidden inputs that do not exist, so `ranking.js` exposes `window.setRanking(root, name, codes)`; both pop-up restore loops call it first and skip their generic branch when it returns true. On collect, the geo pop-up only overwrites properties present in `serializeArray()`, so an emptied ranking would keep its old value: before assigning, it deletes the property of every ranking in the form. The objects pop-up rebuilds its whole value set on store and needs nothing.

6. **Type example.** The frame's reorder animation becomes a tap sequence over the static markup: pool items move into the ranked list one by one with their rank badges, then the cycle resets.

## Risks / Trade-offs

- A respondent who is happy with some order still has to tap N−1 times → acceptable; it is the point of the change, and the last item is free.
- Respondents with JavaScript off cannot rank → same as before (drag needed JS too) and same as map questions.
- Old answers given under the default-order bug stay in the data → out of scope, noted in the issue.

## Migration Plan

None: templates, JS, CSS and catalogs only. Rollback = revert the PR.
