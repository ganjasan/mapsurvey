## 1. Implementation

- [x] 1.1 `survey/abuse.py`: empty choice "Choose an option" instead of "Choose one (optional)"
- [x] 1.2 Replace the entry in every catalog that had it (en, de, es, et, fi, fr, id, it, nl, pl, pt, ru); recompile `.mo`
- [x] 1.3 Test (GIVEN/WHEN/THEN) in `survey/tests/test_signup_attribution.py`: the form shows no "optional" mark and a blank answer still registers

## 2. Verification

- [x] 2.1 `./run_tests.sh survey.tests.test_signup_attribution`
- [x] 2.2 `openspec validate signup-heard-from-no-optional-mark --strict`
