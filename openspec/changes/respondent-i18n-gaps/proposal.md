## Why

A customer running a Polish survey reported that the "Other" write-in field says "Please specify"
in English (GitHub #285). Change `respondent-strings-i18n` (#385, archived 2026-10-22) has since
filled every respondent msgid in all 75 catalogs and added a guard that walks the respondent pages
and fails on any gettext string without a translation. Two gaps survived it, because that guard can
only see strings that go through gettext on the pages it walks:

- **Hard-coded English** on respondent surfaces never reaches gettext at all: the thanks-page share
  button (its own ru/ky/en dictionary, so an Arabic or Hindi respondent gets English), the "Locate
  me", zoom and layers control titles, basemap names, the dropdown search placeholder, file-upload
  errors, the password-gate error and the captions of public results.
- **Several respondent pages ignore the survey's language** and follow the browser instead: thanks,
  password gate, closed / not-yet-open / unavailable pages, the abuse report pages and the upload
  endpoint. A respondent with an English browser finishes an Arabic survey on an English page.

A customer asked on 2026-12-23 whether families who speak Arabic and Hindi can take their survey;
these are the parts of the respondent interface that would still greet them in English.

## What Changes

- **Mark hard-coded English for translation** on the surfaces above, through the existing channels
  (`{% trans %}`, `i18n_extras` keys, `data-msg-*` attributes, a `PR_I18N` object for the shared
  results renderer), and add the new msgids to all 74 non-English catalogs.
- **Render every respondent page in the survey's language** with one helper,
  `activate_survey_language(request, survey)`: session choice → browser language if the survey
  offers it → the survey's first language. It never writes the language cookie, so the creator's
  editor language is untouched.
- **Extend the #385 guard** to the pages it did not walk (password gate with an error, closed page,
  public results), so the new strings are held to the same rule.

Out of scope: creator/editor and billing strings, marketing pages, right-to-left page layout
(#865, separate change).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `ui-internationalization`: map controls, basemap names and respondent JavaScript messages are
  translatable.
- `survey-language-selection`: the selected survey language applies to every respondent page, not
  only the sections.

## Impact

- `survey/locale/*/LC_MESSAGES/django.po` and `.mo` (74 locales, new msgids only).
- Templates: `survey_thanks.html`, `base_survey_template.html`, `partials/basemap_layers.html`,
  `partials/reference_layers.html`, `choice_dropdown.html`, `file_upload.html`, `survey_password.html`,
  `public_results.html`.
- JS: `survey/assets/js/file_upload.js`, `survey/assets/js/public_results_render.js`.
- Python: `survey/respondent_language.py` (new), `survey/views.py`, `survey/access_control.py`,
  `survey/abuse_review_views.py`, `survey/basemaps.py`, `survey/content_screening.py`,
  `survey/templatetags/i18n_extras.py`.
- Tests: `survey/tests/test_survey_language_selection.py`, `survey/tests/test_ui_internationalization.py`.
