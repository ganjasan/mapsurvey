## Why

A customer asked whether families whose first language is Arabic can take their survey (2026-12-23). Since #285 the respondent pages are translated into Arabic, Hebrew, Persian and Urdu, but they never set `dir="rtl"`: the text is Arabic, the layout stays left-to-right. Labels, inputs, choice lists and the Next/Back row are left-aligned and in left-to-right order, which reads as broken to a native reader (#865).

The language screen also shows the Armenian option as `Հայերdelays`, a corrupted string in `LANGUAGE_NAMES`.

## What Changes

- One helper, `respondent_language.text_direction(lang)`, decides the direction from Django's `LANGUAGES_BIDI`. A template tag `{% text_dir %}` exposes it to templates. There is no second list of RTL codes.
- Every respondent page sets `<html lang="…" dir="…">` from the active language: section pages (`base_survey_template.html`), the pages on `base.html` (thanks, password gate, closed, not yet open, unavailable, report), and the language screen.
- The language screen keeps its own direction: it is shown before a language is chosen. Each language button carries its own `lang` and `dir`, so `العربية` reads right-to-left in an English page.
- Right-to-left styling for the respondent panel: the rules that hard-code left/right (our radios and checkboxes, range labels, groups, Bootstrap's body alignment and spacing utilities) become logical or are mirrored under `[dir=rtl]`.
- The layout around the map mirrors, as Google Maps, OpenStreetMap and Israel's GovMap do in Arabic and Hebrew (screenshots compared 2026-12-23). The panel goes to the right, and zoom, "Locate me", layers and address search take the mirrored corners. The creator's panel side is read as start/end of the line. The map imagery is not mirrored; pop-up questions and the address search are right-to-left.
- Arabic-script and Hebrew fonts (Noto Sans Arabic / Hebrew) are linked on right-to-left pages only; the "→" in the "Made with Mapsurvey" badge points along the line.
- `LANGUAGE_NAMES['hy']` becomes `Հայերեն`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `survey-language-selection`: respondent pages follow the writing direction of the survey language; every option on the language screen shows its native name in its own direction.

## Impact

- `survey/respondent_language.py`, `survey/templatetags/i18n_extras.py`, `survey/views.py` (`LANGUAGE_NAMES`)
- `survey/models.py` (`SurveySection.effective_panel_side`, used by `layout_classes` and the section partial)
- `survey/templates/base.html`, `base_survey_template.html` (`mapCorner()`), `survey_language_select.html`, `partials/basemap_layers.html`, `partials/reference_layers.html`, `partials/_made_with_mapsurvey.html`, new `partials/_rtl_fonts.html`
- `survey/assets/css/main.css` (logical properties), new `survey/assets/css/rtl.css`
- Creator pages are unaffected: the creator UI languages (`settings.LANGUAGES`) are all left-to-right, so `base.html` keeps `dir="ltr"` there.
- Tests in `survey/tests/test_survey_language_selection.py`.
