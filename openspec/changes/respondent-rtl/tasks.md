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

## 3. Tests

- [x] 3.1 `RespondentTextDirectionTest` in `test_survey_language_selection.py`: Arabic section rtl, German ltr, Hebrew thanks/password/closed/report rtl, editor ltr after an Arabic survey, language screen option direction + Armenian name, mirrored panel side (ar/de × left/right), fonts linked only on rtl pages

## 4. Verify

- [x] 4.1 `./run_tests.sh survey billing api mcp newsletter` once; compare with master (1 failure `ReportsCatalogTest`, 3 errors `test_survey_embedding`, #867)
- [x] 4.2 Browser: Arabic Copenhagen demo, form and map sections, point placement and pop-up
- [ ] 4.3 PR closing #865
