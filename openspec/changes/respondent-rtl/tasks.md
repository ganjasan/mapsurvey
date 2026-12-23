## 1. Direction

- [x] 1.1 `text_direction(lang)` in `survey/respondent_language.py` over `settings.LANGUAGES_BIDI`; `{% text_dir %}` in `i18n_extras`
- [x] 1.2 `<html lang dir>` on `base_survey_template.html`, `base.html`, `survey_language_select.html`; each language button with its own `lang`/`dir`
- [x] 1.3 `LANGUAGE_NAMES['hy']` → `Հայերեն`

## 2. Styles

- [x] 2.1 `main.css`: panel rules to logical properties (radios, checkboxes, range labels, groups, budget, layer objects, nav buttons, text-align)
- [x] 2.2 `#info_page { left: 0 }` so the panel side never follows the language
- [x] 2.3 `rtl.css`: body ltr / children rtl, Bootstrap text-align and spacing utilities, title clear of the close arrow, map pop-ups rtl

## 2b. Mirrored layout (after the reference comparison)

- [x] 2b.1 `SurveySection.effective_panel_side()` (start/end), used by `layout_classes` and `data-panel-side`
- [x] 2b.2 `mapCorner()` for zoom, locate, address search, draw, layers; bottom-left corner beside a left panel in `rtl.css`
- [x] 2b.3 Address search rtl (logical padding and icon); "→" in the badge mirrors
- [x] 2b.4 Noto Sans Arabic / Hebrew linked on rtl pages only (`partials/_rtl_fonts.html`)

## 2c. Found in the walkthrough of every layout and question type (dev, Arabic)

- [x] 2c.1 Phone: the 88% panel overlay mirrors (right edge, map strip on the left, slides away right, reopen arrow top-right, search clears it)
- [x] 2c.2 Leaflet's own font stack on `.leaflet-container` overrode the Arabic font in pop-ups
- [x] 2c.3 Title padding for the close arrow only where the arrow exists (not the image layout)
- [x] 2c.4 `survey_section` honoured a session language picked for another survey: an Arabic-only survey rendered in English, ltr, through a direct section link

## 3. Tests

- [x] 3.1 `RespondentTextDirectionTest` in `test_survey_language_selection.py`: Arabic section rtl, German ltr, Hebrew thanks/password/closed/report rtl, editor ltr after an Arabic survey, language screen option direction + Armenian name, mirrored panel side (ar/de × left/right), fonts linked only on rtl pages, no session-language leak through a section link

## 4. Verify

- [x] 4.1 `./run_tests.sh survey billing api mcp newsletter` once; compare with master (1 failure `ReportsCatalogTest`, 3 errors `test_survey_embedding`, #867)
- [x] 4.2 Browser: Arabic Copenhagen demo, form and map sections, point placement and pop-up
- [x] 4.2b Browser walkthrough, desktop 1440 and phone 390, of a dev survey with every layout (form, map, map with end-side kept panel, image) and every question type and style: text, text line, number, date, choice (radio, dropdown, icon grid), multichoice (checkbox, icon grid), range, rating ×4 styles, ranking, thumbs, budget split/projects, photo/audio/document, groups plain/card/collapsible, point with sub-questions, line, polygon, spray, priced marks in a budget group; required error; English unchanged
- [ ] 4.3 PR closing #865
