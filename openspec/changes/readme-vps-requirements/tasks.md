# Tasks

## 1. README and overview

- [x] 1.1 Add the "Minimum VPS requirements" section to `README.md` beside the Docker production install, link that install to the section, and verify the heading, table, and link are present
- [x] 1.2 Point `docs/OVERVIEW.md` "Run it yourself" at the README requirements and verify the link is present

## 2. Help FAQ

- [x] 2.1 Update the English and German self-host FAQ answers to mention the README requirements, keep each answer at most three sentences, and verify both files

## 3. Tests

- [x] 3.1 Add `survey/tests/test_project_governance_docs.py` covering the README and overview requirements, remove `project-governance-docs` from `SPECS_WITHOUT_SURVEY_TESTS`, and verify `./run_tests.sh survey.tests.test_project_governance_docs survey.tests.test_test_suite` passes
- [x] 3.2 Extend the help-site tests so the English and German self-host FAQ answers mention the README requirements, and verify `./run_tests.sh survey.tests.test_help_site` passes

## Workflow follow-up

- Archive the change after the project's review requirements are satisfied.
