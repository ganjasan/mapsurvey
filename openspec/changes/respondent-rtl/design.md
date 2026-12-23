## Context

Since #285 every respondent page activates the survey's language (`respondent_language.activate_survey_language`). Nothing declared the writing direction, and the respondent CSS (`main.css`, Bootstrap 4.3) is written with physical `left`/`right`.

## Goals / Non-Goals

**Goals:** right-to-left survey languages read right-to-left in the panel and on the pages around the survey; the layout around the map mirrors while the map imagery does not; left-to-right pages render exactly as before.

**Non-Goals:** mirroring the map imagery; right-to-left creator UI (the creator languages are all left-to-right); a Bootstrap RTL build; Eastern Arabic numerals (regional preference; open question for a native review).

## Decisions

### 1. One decider: `text_direction(lang)` over `LANGUAGES_BIDI`

`survey/respondent_language.text_direction(lang=None)` returns `'rtl'` when the base code is in `settings.LANGUAGES_BIDI` (Django's list, the one `get_language_bidi()` reads), else `'ltr'`. A template tag `{% text_dir [lang] %}` in `i18n_extras` wraps it. JS reads `document.documentElement.dir` if it ever needs to. Alternative: `{% get_current_language_bidi %}` in each template. Rejected: the section template sets `lang` from `selected_language`, not the active language, so the direction must take a code.

### 2. `<html lang dir>` on the three respondent bases

- `base_survey_template.html`: `lang` and `dir` from the same `page_lang` (`selected_language`, else the active language).
- `base.html`: `lang="{{ LANGUAGE_CODE }}" dir="{% text_dir %}"`. The respondent pages on it activate the survey language. The creator pages run in a `settings.LANGUAGES` language, all of which are left-to-right, so the editor gets `dir="ltr"`.
- `survey_language_select.html`: the page follows the active (browser) language, because no survey language is chosen yet. Each button carries `lang` and `dir` of its own language.

### 3. CSS: logical properties in the panel, one small `rtl.css`

- In `main.css`, the rules inside the panel that hard-code a side become logical (`padding-inline`, `inset-inline-start`, `margin-inline-*`, `border-inline-start`, `float: inline-*`, `text-align: start/end`). In a left-to-right page these compute to the same values, so nothing moves there. Rules that place the panel, the map controls or the stage stay physical.
- `#info_page` gets an explicit `left: 0`. It was `position: absolute` with no horizontal offset, so its static position followed the direction; the side is now decided only by §5.
- `rtl.css` (loaded by the three bases) holds what logical properties cannot express. Bootstrap's physical `body { text-align: left }` and the `mr-*`/`ml-*` utilities are mirrored. The panel title clears the top-right close arrow. Map pop-ups and drawing hints are right-to-left.

### 4. `<body>` stays left-to-right; its children are right-to-left

The viewport takes its direction from `<body>`. A right-to-left viewport scrolls toward the left, so the panel sliding off the left edge while a respondent places a point became scrollable overflow. That showed a horizontal scrollbar under the map and shifted the whole page by the panel's width. Setting `direction: ltr` on `<html>` does not help, because the viewport reads `<body>`.

So `html[dir=rtl] body { direction: ltr }` and `html[dir=rtl] body > :not(#map) { direction: rtl }`. The map inherits left-to-right, which is what Leaflet needs, and everything a respondent reads is right-to-left. `dir="rtl"` stays on `<html>` for assistive technology.

### 5. The layout around the map mirrors

The first version kept the panel on the left and the controls where they were. A comparison with Google Maps (he, ar), OpenStreetMap (he, ar) and GovMap (he) showed every one of them mirrors the chrome. The side panel goes to the right, and zoom, locate and layers go to the left. The map imagery stays as it is.

- `SurveySection.effective_panel_side()` reads `panel_side` as start/end of the line and flips it when `text_direction()` is `rtl`. `layout_classes()` and `data-panel-side` (HTMX swaps) use it. So the existing `panel-right` rules move the panel, the reopen arrow, the close arrow and the corner next to the panel.
- `window.mapCorner(corner)` in `base_survey_template.html` mirrors a Leaflet corner when `<html dir="rtl">`. Every respondent control asks it for its position (zoom, locate, address search, draw, layers). The shared layer partials use it only when it exists, so editor maps are untouched.
- `rtl.css` adds the one corner the `panel-right` rules never needed: bottom-left (zoom and locate) beside a panel on the left, when a creator chose the end side.

### 6. Fonts

DM Sans has no Arabic or Hebrew glyphs, so each device picked its own fallback, often thin and small next to Latin. `partials/_rtl_fonts.html` links Noto Sans Arabic and Hebrew only when the page is right-to-left (Google Fonts, like DM Sans already). `rtl.css` names them after DM Sans for `ar`/`fa`/`ur` and `he`. Urdu readers often prefer Nastaliq; Noto Sans Arabic (Naskh) covers it, and that preference is left for a native review.

## Risks / Trade-offs

- A new respondent element appended straight to `<body>` gets `rtl`. That is intended, except for map-like widgets, which should live inside `#map`.
- New panel CSS written with `left`/`right` will look wrong in Arabic. `.claude/architecture/respondent-and-sessions.md` now says to use logical properties in the panel.
- Bootstrap components other than spacing utilities (dropdowns, input groups, custom controls) are not mirrored. The respondent panel does not use them; its radios and checkboxes are our own.

## Verification

Dev server, Copenhagen demo offered in English and Arabic (content translated through `translation_table.apply` in the dev database only), English browser: the form section (radios, stars, Next/Back, footer), the map section (panel side, map controls, crosshair Cancel/Apply, the sub-question pop-up, address search), and no horizontal overflow while placing. Reference screenshots: Google Maps he/ar, OpenStreetMap he/ar, GovMap, gov.il.

Open for a native review: the "1 / 6" progress counter (reads correctly in a bidi sense, but "1 من 6" is more natural), Eastern Arabic numerals, Nastaliq for Urdu.
