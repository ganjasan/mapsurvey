## 1. Re-base onto master (2026-12-23)

- [x] 1.1 Branch `fix/285-respondent-i18n` from `origin/master`; port the code of the October branch (PR #310), taking master's catalogs, ranking (rewritten by #817) and results renderer (moved to `js/public_results_render.js` by #578)
- [x] 1.2 Drop the October static guard: #385 added `RespondentCatalogTest`, which records gettext during a walk of the respondent pages

## 2. Mark hard-coded English for translation

- [x] 2.1 `survey_thanks.html`: replace the ru/ky/en share dict with `{% trans %}` strings
- [x] 2.2 Map controls: zoom in/out, "Locate me" and the layers toggle title from `i18n_extras` / `basemap_layers.html`; preset basemap names translated in `basemaps.table_for` from `BASEMAP_CHOICES`
- [x] 2.3 `choice_dropdown.html` search placeholder
- [x] 2.4 `file_upload.html` sets `data-msg-*`; `file_upload.js` reads them for every message it builds
- [x] 2.5 `views.py` password gate error into the template; `content_screening.REPORT_REASONS` notice label kept English for staff
- [x] 2.6 Results captions ("Answers", "Respondents: {n}", "Cell size: {m} m", "Average: {v}") through `window.PR_I18N`, set by `public_results.html`; site pages keep the English fallback

## 3. Survey language on every respondent page

- [x] 3.1 `activate_survey_language(request, survey)` in `survey/respondent_language.py`: session → browser-if-offered → first language; never writes the language cookie
- [x] 3.2 Called from thanks, password gate, closed / not-yet-open / unavailable renders in `check_survey_access`, the report views and the upload endpoint
- [x] 3.3 `RespondentPageLanguageTest` in `test_survey_language_selection.py` for every scenario of the delta spec

## 4. Catalogs

- [x] 4.1 Add the missing msgids to the 74 non-English catalogs textually (design §4); translations from the October branch where it had them, new ones for the rest
- [x] 4.2 `msgfmt --check-format` every catalog
- [x] 4.3 `test_pages_around_the_survey_are_translated_in_every_catalog` and `test_preset_basemap_names_follow_the_active_language` in `test_ui_internationalization.py`

## 5. Verify

- [x] 5.1 `./run_tests.sh survey` once after changes; compare with the baseline
- [x] 5.2 Browser check: an Arabic survey with an English browser — map control titles, thanks page, password gate
- [ ] 5.3 PR referencing #285, closing PR #310
