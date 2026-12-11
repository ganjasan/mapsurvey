## 1. Core

- [x] 1.1 Registry: opened features on both plans, `pro_help` relabelled, `TRIAL_ALLOWANCES`/`TRIAL_DAYS` gone
- [x] 1.2 `Entitlements`: drop `may`/`trial`/`allowances`; `covers` = plan or held by a live grant
- [x] 1.3 Delete `billing/trial.py`, claim view + URL, trial tasks/mails/command, `reclaim.sh` line, trial events
- [x] 1.4 Every `trial.may` / `trial.use` / `Entitlements.may` call site asks `has` (API gates and views, MCP, reports, sites, map styles, budget, operator entry, settings form, pro help, agent page, changelog audience, app nav)
- [x] 1.5 Admin: grants read-only

## 2. Surfaces

- [x] 2.1 `{% pro_badge %}` two states; marks removed from opened features; `{% pro_nav_mark %}` and sidebar marks removed; TRIAL chip removed
- [x] 2.2 Plan & billing, help page, refusal page, settings switch hints without trial; delete `_trial_band`, `_trial_offer`, `pro_trial.css`
- [x] 2.3 Plan cards (registry-driven Free and Pro bullets), `/pricing/` copy and FAQ
- [x] 2.4 Changelog: drop "Part of Pro" notes; new What's new card

## 3. Documents

- [x] 3.1 Help centre pages (upgrade-to-pro, plans-and-billing, opened features)
- [x] 3.2 Marketing copy and vendor facts that mention our trial or Pro-only API/Sites/Reports
- [x] 3.3 `billing/README.md`, `.claude/architecture/billing.md`, `CLAUDE.md`
- [x] 3.4 Translations into the offered catalogs, compile

## 4. Verification

- [x] 4.1 Delete `test_trial_allowances.py`; rewrite trial-based tests in billing, api, mcp, survey (GIVEN/WHEN/THEN)
- [x] 4.2 Full suite (one pre-existing failure, ReportsCatalogTest, also on master) + rendered plan cards checked
- [x] 4.3 Follow-up issue #824: drop `EntitlementGrant` / `GrantAllowance`
