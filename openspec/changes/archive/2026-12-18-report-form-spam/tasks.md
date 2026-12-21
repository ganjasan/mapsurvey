## 1. Implementation

- [x] 1.1 Add the `website` honeypot field to `ReportForm` and render it off-screen in `abuse/report.html`
- [x] 1.2 Add `_drop_reason(request)` and the drop path (count, `AbuseEvent`, thank-you page) to `survey_report` and `site_report`, before form validation

## 2. Tests

- [x] 2.1 `test_respondent_abuse_report.py`: honeypot, link, honeypot with an invalid reason, budget, plain report unchanged
- [x] 2.2 Site report with a link (`SiteScreeningTest` in `test_survey_sites.py`, next to the existing site report test)
- [x] 2.3 Run `survey.tests.test_respondent_abuse_report`, `survey.tests.test_survey_sites`, `survey.tests.test_test_suite`, `survey.tests.test_translation_completeness`
