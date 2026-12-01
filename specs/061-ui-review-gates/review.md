# Review record: 061-ui-review-gates

## Round 1 – 2026-12-01 – `858b0e6`

Axes: spec, standards, ui

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | stacks/react/template/e2e/__screenshots__ | AC US3/2, AC US3/5, AC US6/2, SC-003, SC-006 | No baselines are committed (T014 open) and no container run is recorded; with `AF_BASELINES=1` and `updateSnapshots: "none"` Template smoke and the product job `Web` fail on every checked state until they land. | open |
| R1-2 | P1 | ui | stacks/react/template/e2e/state.ts:102 | SC-003, FR-006, AC US6/2 | `checkState` compares the viewport while axe scans the whole page; the lower sections of the catalogue showcase (Route views, the rest of the Form and Data cards) are never in a baseline, so a change there passes the visual gate. | fixed in `0957a2a` |
| R1-3 | P1 | spec | specs/061-ui-review-gates/evals-results.md | AC US2/4 | No eval or recorded check shows that the review stops and says why when the screenshots cannot be captured. | fixed in `500e5b9` |
| R1-4 | P1 | spec | skills/af-code-review/evals/evals.json | AC US3/4 | No eval or recorded check covers a branch that changes baselines: nothing shows the `ui` reviewer getting before and after pairs. | fixed in `500e5b9` |
| R1-5 | P1 | spec | specs/061-ui-review-gates/evals-results.md | AC US8/2 | No check that the `standards` axis reports no language finding for a Polish `overridden:` reason. | fixed in `500e5b9` |
| R1-6 | P1 | standards | stacks/react/template/scripts/baselines.mjs:44 | FR-006 | `baselines.mjs` (`copyChanged`, argument checks of `accept`, the stop without docker in `update`) and `e2e-shots.mjs` (failure when the tests fail) have no test. | fixed in `0957a2a` |
| R1-7 | P1 | standards | stacks/react/template/e2e/state.ts:71 | FR-006 | The guards of `checkState` (a name without letters or digits, a state checked twice in one test, a state name shared by two tests of a file) have no test. | fixed in `0957a2a` |
| R1-8 | P2 | standards | stacks/react/template/scripts/e2e-shots.mjs:25 | – | `rmSync` of the directory the user passes deletes any path without a check (`-- .` deletes `web/`). | fixed in `0957a2a` |
| R1-9 | P2 | standards | stacks/react/template/scripts/baselines.mjs:77 | – | `update` checks only `docker --version`; with the CLI but no running daemon the message blames the tests. | fixed in `0957a2a` |
| R1-10 | P2 | spec | docs/tech.md:412 | II | The baseline path is documented as `<spec>/<state>-…`; `snapshotPathTemplate` writes `<spec>.spec.ts/<state>-<project>.png` (also `stacks/react/sections/structure.md`). | fixed in `0957a2a` |
| R1-11 | P2 | ui | stacks/react/catalogue/blocks/i18n/en.ts:31 | UX-TEXT-02, UX-STATE-04 | The settings loading error says "Your filters are kept." on a page without filters (catalogue text, not introduced by this range; the first baselines would approve it). | open |
| R1-12 | P2 | ui | stacks/react/template/e2e/states.spec.ts | UX-STATE-03, UX-TABLE-02 | While loading and after a failed load the table footer shows "0 rows" and "Page 1 of 1" (not introduced by this range). | open |
| R1-13 | P2 | ui | stacks/react/template/e2e/tasks.spec.ts:101 | UX-TEXT-01 | The Polish state mixes Polish block texts with English page texts (reference application, not introduced by this range). | open |
| R1-14 | P3 | spec | stacks/react/template/scripts/e2e-shots.mjs:2 | – | Header says "full-page screenshot"; `checkState` captures the viewport (also T005's wording). | fixed in `0957a2a` |
| R1-15 | P3 | spec | stacks/react/sections/tech.md:18 | – | The End-to-end row still says every page test ends with the axe scan; no `checkState` or baselines. | fixed in `0957a2a` |
| R1-16 | P3 | spec | skills/af-roadmap/evals/fixture/prototype/web/src/mocks/handlers.ts | – | The af-roadmap fixture change is not named in plan or tasks, only in evals-results.md. | fixed in `0957a2a` |
| R1-17 | P3 | ui | stacks/react/template/e2e/state.ts:102 | – | The mouse stays where the last click left it, so screenshots capture hover styles (for example "Create task" in new-task error summary). | open |
| R1-18 | P3 | standards | generator/tests/test_sync.py:318 | – | Three blank lines before `class UiFileClass`. | fixed in `0957a2a` |

Verdict: blocked

## Round 2 – 2026-12-01 – `500e5b9`

Axes: spec, standards, ui

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P1 | spec | stacks/react/template/e2e/__screenshots__ | AC US3/2, AC US3/5, AC US6/2, SC-003, SC-006 | Still no baselines and no recorded container run (R1-1, T014): Template smoke and the product job `Web` fail on every checked state until they are committed. | open |
| R2-2 | P1 | standards | stacks/react/template/e2e/state.ts:22 | FR-006 | No test covers the extended `test` fixture (failure on an uncaught page error, the fixed clock) or the copy of the screenshot to `AF_SCREENSHOTS`; removing them fails nothing. | fixed in `43e6b63` |
| R2-3 | P2 | spec | .factory/factory.yaml:9 | FR-001 | Core's class `ui` leaves out `stacks/react/template/playwright.config.ts`, which the stack's class includes; a change to the viewport or snapshot settings gets no `ui` axis. | fixed in `43e6b63` |
| R2-4 | P2 | standards | stacks/react/template/e2e/check-state.spec.ts:18 | – | The cross-test guard test depends on test order and on the worker's module state; it fails when run alone or on a retry in a fresh worker. | fixed in `43e6b63` |
| R2-5 | P2 | ui | stacks/react/template/e2e/states.spec.ts | UX-STATE-03 | While loading, the table footer shows "0 rows" and "Page 1 of 1" and the skeleton columns do not match the table (R1-12; catalogue behaviour, not introduced by this range). | open |
| R2-6 | P2 | ui | stacks/react/catalogue/blocks/i18n/en.ts:31 | UX-TEXT-02 | The settings loading error says "Your filters are kept." (R1-11; catalogue text, not introduced by this range). | open |
| R2-7 | P2 | ui | stacks/react/template/e2e/tasks.spec.ts:101 | UX-TEXT-01 | The Polish state mixes Polish block texts with English page texts (R1-13; reference application, not introduced by this range). | open |
| R2-8 | P3 | standards | stacks/react/template/scripts/baselines.mjs:66 | – | `fail()` exits inside `try`, so the scratch directory is not removed when `gh` is missing or the download fails. | fixed in `43e6b63` |
| R2-9 | P3 | standards | .github/workflows/ci.yml:269 | – | The failure steps of `Template smoke` run on any failure (`if: failure()`), unlike the product job's `steps.e2e.outcome` condition. | fixed in `43e6b63` |
| R2-10 | P3 | ui | stacks/react/template/e2e/catalogue.spec.ts:11 | – | "Route views" cannot scroll to the top, so its state equals "Page sections": two baselines of one view. | fixed in `43e6b63` |
| R2-11 | P3 | ui | stacks/react/template/e2e/check-state.spec.ts:15 | – | The guard test writes a product baseline that duplicates the settings page at rest. | open |
| R2-12 | P3 | spec | specs/061-ui-review-gates/tasks.md:23 | – | T005 still says "full page"; only the plan's implementation notes record the viewport. | open |
| R2-13 | P3 | spec | stacks/react/template/e2e/state.ts:105 | AC US2/1 | Reviewer screenshots are named by spec file and state, the spec says "by test and state" (state names are unique per file). | open |
| R2-14 | P3 | ui | stacks/react/template/e2e/state.ts:102 | – | The mouse stays where the last click left it, so screenshots capture hover styles (R1-17). | open |

Verdict: blocked

## Round 3 – 2026-12-01 – `43e6b63`

Axes: spec, standards, ui

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P1 | spec | stacks/react/template/e2e/__screenshots__ | AC US3/2, AC US3/5, AC US6/2, SC-003, SC-006, SC-007 | Still no baselines and no recorded container run (R2-1, T014). | open |
| R3-2 | P1 | standards | stacks/react/template/e2e/check-state.spec.ts:17 | FR-006 | The page-error test checks only that the error is collected and then empties the list, so the failure itself (the fixture's assertion) is never tested. | fixed in `790c94c` |
| R3-3 | P2 | standards | stacks/react/template/e2e/state.ts:20 | FR-008 | The protected helper exposes `uncaughtErrors` as a mutable fixture array; any product spec can empty it and switch the page-error gate off. | fixed in `790c94c` |
| R3-4 | P2 | standards | stacks/react/template/eslint.config.js:199 | FR-008 | e2e lint misses `testInfo.skip()`, `test.info().fail()` and a destructured `skip`. | fixed in `790c94c` |
| R3-5 | P2 | ui | stacks/react/template/playwright.config.ts:21 | UX-TABLE-02, SC-003 | The comment says the viewport holds a whole page; states with 25 rows (tasks after create, bulk action bar, activity server mode) end inside the table, so their paging footer is not compared. | fixed in `790c94c` |
| R3-6 | P2 | ui | stacks/react/template/src/app/CatalogueShowcase.tsx:273 | UX-FORM-03 | The showcase's invalid Concentration field shows its error below the input, not between label and control (showcase code, not introduced by this range; the first baselines would approve it). | open |
| R3-7 | P2 | ui | stacks/react/catalogue/blocks/data-table/data-table.tsx:276 | UX-STATE-03 | While loading, the footer shows "0 rows" and "Page 1 of 1" (R2-5; catalogue behaviour, not introduced by this range). | open |
| R3-8 | P2 | ui | stacks/react/catalogue/blocks/i18n/en.ts:31 | UX-TEXT-02 | "Your filters are kept." on the settings loading error (R2-6; not introduced by this range). | open |
| R3-9 | P2 | ui | stacks/react/template/e2e/tasks.spec.ts:101 | UX-TEXT-01 | The Polish state mixes Polish and English texts (R2-7; not introduced by this range). | open |
| R3-10 | P3 | standards | stacks/react/template/e2e/state.ts:20 | – | The `uncaughtErrors` fixture pulls in `browserName` only to have a destructured argument. | fixed in `790c94c` |
| R3-11 | P3 | ui | stacks/react/template/e2e/state.ts:85 | – | Hover styles from the last pointer position stay in the screenshots (R2-14). | fixed in `5477ae0` |
| R3-12 | P3 | ui | stacks/react/template/e2e/catalogue.spec.ts:11 | – | The lower-section states of the showcase overlap (Form page and Page sections show almost the same view). | open |
| R3-13 | P3 | ui | stacks/react/template/e2e/check-state.spec.ts:15 | – | The guard test writes a baseline that duplicates the settings page at rest (R2-11). | open |
| R3-14 | P3 | spec | specs/061-ui-review-gates/tasks.md:23 | – | T005 still says "full page" (R2-12). | open |
| R3-15 | P3 | spec | stacks/react/template/e2e/state.ts:107 | AC US2/1 | Reviewer screenshots are named by spec file and state, not test and state (R2-13). | open |

Verdict: blocked

## Round 4 – 2026-12-01 – `e51b2d6`

Axes: spec, standards, ui

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R4-1 | P1 | spec | specs/061-ui-review-gates/tasks.md:32 | AC US3/2, AC US3/5, AC US6/2, SC-003, SC-006 | The baselines are committed, but T014 is open and the spec directory records no CI run (failing on a missing or changed baseline with the artefacts, three runs without differences). | fixed in `6fefb5d` |
| R4-2 | P1 | ui | stacks/react/template/e2e/__screenshots__/new-task.spec.ts/after-create-light.png | SC-006, FR-006 | The Linux baselines of "after create" show row TSK-1012 highlighted as if hovered (not selected); the macOS screenshot has no highlight. | fixed in `3a15ef9` |
| R4-3 | P1 | ui | stacks/react/template/e2e/settings.spec.ts:17 | AC US3/1, UX-FORM-12 | The result state "Changes saved" has no `checkState` (test from #63). | fixed in `2e511e6` |
| R4-4 | P1 | ui | stacks/react/template/e2e/tasks.spec.ts:78 | AC US3/1, UX-FEED-01, UX-ACT-03 | The results of the confirmed delete ("2 tasks deleted", 118 rows) and of an outdated URL ("Page 1 of 5") have no `checkState` (tests from #63). | fixed in `2e511e6` |
| R4-5 | P1 | ui | stacks/react/template/e2e/__screenshots__/states.spec.ts/settings-loading-light.png | UX-STATE-03 | The settings loading skeleton has the shape of a table, not of the settings page (catalogue behaviour from #63, now baselined). | overridden: Separate issue (Recommended) – AdamixD/ai-factory-core#70 |
| R4-6 | P2 | spec | specs/061-ui-review-gates/evals-results.md:15 | SC-002, SC-001 | SC-002 rests on one run of one case, not "4 of 5"; en-clean was not rerun after its expectations changed. | open |
| R4-7 | P2 | standards | stacks/react/template/e2e/state.ts:35 | FR-006 | The page-error helpers are tested on their own, not their wiring in the `test` fixture. | open |
| R4-8 | P2 | ui | stacks/react/template/e2e/__screenshots__/states.spec.ts/tasks-loading-light.png | UX-STATE-03 | The loading and error footers show "0 rows" and "Page 1 of 1" (R3-7; catalogue behaviour from #63). | open |
| R4-9 | P2 | ui | stacks/react/template/e2e/__screenshots__/states.spec.ts/settings-error-light.png | UX-STATE-04 | "Your filters are kept." on the settings error (R3-8; catalogue text from #63). | open |
| R4-10 | P3 | spec | skills/af-prototype/SKILL.md:36 | – | `af-prototype` changed (points to `checkState`); plan and tasks do not name it. | open |
| R4-11 | P3 | spec | specs/061-ui-review-gates/tasks.md:23 | – | T005 still says "full page" (R3-14). | open |
| R4-12 | P3 | spec | stacks/react/template/e2e/state.ts:432 | AC US2/1 | Reviewer screenshots named by spec file and state (R3-15). | open |
| R4-13 | P3 | spec | docs/tech.md:40 | II | The template smoke paragraph does not mention the container and the baseline comparison. | open |
| R4-14 | P3 | standards | stacks/react/catalogue/ui/sidebar.tsx:612 | – | The fixed skeleton width reads `` `${70}%` `` inside `useState`. | open |
| R4-15 | P3 | ui | stacks/react/template/e2e/tasks.spec.ts:16 | – | Three states scroll the title to the very top, so their baselines cut off the shell header. | open |
| R4-16 | P3 | ui | stacks/react/template/e2e/__screenshots__/check-state.spec.ts/guard-settings-light.png | – | The helper self-test commits a baseline that duplicates the settings page (R3-13). | open |
| R4-17 | P3 | ui | stacks/react/template/e2e/__screenshots__/activity.spec.ts/server-mode-filtered-light.png | – | The facet "Action" filters the column "What"; "Reset" and "Clear filters" name related actions differently (reference application, #63). | open |
| R4-18 | P3 | ui | stacks/react/template/e2e/__screenshots__/catalogue.spec.ts/at-rest-data-table-light.png | UX-TABLE-03 | The showcase data table shows mixed precision for % w/w (showcase data, #63). | open |
| R4-19 | P3 | ui | stacks/react/template/e2e/__screenshots__/tasks.spec.ts/polish-table-light.png | UX-TEXT-01 | The Polish state mixes Polish and English texts (R3-9; reference application, #63). | open |

Verdict: blocked

## Round 5 – 2026-12-01 – `6fefb5d`

Axes: spec, standards, ui

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R5-1 | P1 | spec | specs/061-ui-review-gates/tasks.md:32 | SC-006, T014 | T014 is ticked, but no control series is recorded at the final configuration (`maxDiffPixels: 250`); the series at `6bdd4d5` had one failing run. | open |
| R5-2 | P1 | standards | stacks/react/template/e2e/state.ts:93 | FR-006 | Pausing open toasts before a capture has no test: removing it fails nothing deterministically. | fixed in `82f069f` |
| R5-3 | P2 | spec | specs/061-ui-review-gates/plan.md:197 | FR-006 | The plan notes record 25 pixels with the maintainer's consent; the raise to 250 is not recorded there (decision 3 still says 0). | fixed in `82f069f` |
| R5-4 | P2 | spec | stacks/react/template/playwright.config.ts:22 | SC-003 | No recorded check that a one-token change fails the comparison in core CI. | open |
| R5-5 | P2 | ui | stacks/react/template/playwright.config.ts:22 | SC-003, FR-006 | 250 pixels per capture let a one-digit change ("118 rows" → "119 rows") pass the visual comparison (the tests assert those texts). | open |
| R5-6 | P2 | ui | stacks/react/template/e2e/tasks.spec.ts:62 | SC-003, UX-TABLE-02 | The result states end in the middle of the table, so the asserted footer ("120 rows / Page 1 of 5", "118 rows", "121 rows") is not in their baselines. | open |
| R5-7 | P2 | standards | stacks/react/template/e2e/state.ts:30 | FR-006 | The fixture's `expectNoUncaughtErrors` after `use(context)` has no test (R4-7). | open |
| R5-8 | P2 | spec | specs/061-ui-review-gates/evals-results.md:15 | SC-002, SC-001 | SC-002 rests on one run of one case; en-clean not rerun (R4-6). | open |
| R5-9 | P2 | ui | stacks/react/template/e2e/__screenshots__/states.spec.ts/tasks-loading-light.png | UX-STATE-03 | "0 rows / Page 1 of 1" while loading (R4-8; #70). | open |
| R5-10 | P2 | ui | stacks/react/template/e2e/__screenshots__/states.spec.ts/settings-error-dark.png | UX-STATE-04 | "Your filters are kept." on settings (R4-9; #70). | open |
| R5-11 | P3 | ui | stacks/react/template/e2e/catalogue.spec.ts:15 | – | Scrolling the title to the top cuts the shell header off several baselines (R4-15). | open |
| R5-12 | P3 | ui | stacks/react/template/e2e/__screenshots__/check-state.spec.ts/guard-settings-light.png | – | The helper self-test baseline duplicates settings at rest (R4-16). | open |
| R5-13 | P3 | ui | stacks/react/template/e2e/__screenshots__/activity.spec.ts/server-mode-filtered-light.png | – | "Action" filters "What"; "Reset" vs "Clear filters" (R4-17). | open |
| R5-14 | P3 | ui | stacks/react/template/e2e/__screenshots__/catalogue.spec.ts/at-rest-data-table-light.png | UX-TABLE-03 | Mixed precision of % w/w in the showcase (R4-18). | open |
| R5-15 | P3 | ui | stacks/react/template/e2e/__screenshots__/tasks.spec.ts/polish-table-light.png | UX-TEXT-01 | The Polish state mixes Polish and English (R4-19). | open |
| R5-16 | P3 | spec | specs/061-ui-review-gates/tasks.md:20 | – | T005 says "full page" (R4-11). | open |
| R5-17 | P3 | spec | skills/af-prototype/SKILL.md | – | `af-prototype` changed; not named in plan or tasks (R4-10). | open |
| R5-18 | P3 | spec | stacks/react/template/e2e/state.ts:144 | AC US2/1 | Reviewer screenshots named by spec file and state (R4-12). | open |
| R5-19 | P3 | spec | docs/tech.md:40 | II | The template smoke paragraph omits the container and the comparison (R4-13). | fixed in `82f069f` |
| R5-20 | P3 | standards | stacks/react/catalogue/ui/sidebar.tsx:612 | – | `` `${70}%` `` inside `useState` (R4-14). | open |

Verdict: blocked

## Round 6 – 2026-12-01 – `82f069f`

Axes: spec, standards, ui

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R6-1 | P1 | spec | specs/061-ui-review-gates/tasks.md:32 | SC-006, T014 | No control series is recorded at the final configuration (R5-1); the series at `6bdd4d5` had one failing run. | fixed in `daf9dbd` |
| R6-2 | P2 | spec | stacks/react/template/playwright.config.ts:22 | SC-003 | No recorded check that a one-token change fails the comparison in core CI (R5-4). | fixed in `daf9dbd` |
| R6-3 | P2 | ui | stacks/react/template/playwright.config.ts:22 | SC-003, FR-006 | 250 pixels per capture let a one-digit change pass the visual comparison; the plan records the trade-off and the text assertions (R5-5). | open |
| R6-4 | P2 | ui | stacks/react/template/e2e/tasks.spec.ts:79 | SC-003, UX-TABLE-02 | "after delete" and "outdated URL defaults" end partway down the table; the asserted footer is not in their baselines (R5-6). | open |
| R6-5 | P2 | standards | stacks/react/managed/ci.yml:92 | – | The re-render step swallows its own failure (`\|\| true`, `if-no-files-found: ignore`); a missing `baselines` artefact has no explanation. | open |
| R6-6 | P2 | spec | specs/061-ui-review-gates/evals-results.md:15 | SC-002, SC-001 | SC-002 rests on one run of one case; en-clean not rerun (R5-8). | open |
| R6-7 | P2 | ui | stacks/react/template/e2e/__screenshots__/states.spec.ts/tasks-loading-light.png | UX-STATE-03 | "0 rows / Page 1 of 1" while loading (R5-9; #70). | open |
| R6-8 | P2 | ui | stacks/react/template/e2e/__screenshots__/states.spec.ts/settings-error-dark.png | UX-STATE-04 | "Your filters are kept." on settings (R5-10; #70). | open |
| R6-9 | P3 | spec | specs/061-ui-review-gates/plan.md:92 | FR-006 | Plan decision 3 and T006 still say `maxDiffPixels: 0`; the implementation notes record the change. | open |
| R6-10 | P3 | spec | specs/061-ui-review-gates/tasks.md:20 | – | T005 says "full page" (R5-16). | open |
| R6-11 | P3 | spec | skills/af-prototype/SKILL.md | – | `af-prototype` changed; not named in plan or tasks (R5-17). | open |
| R6-12 | P3 | spec | stacks/react/template/e2e/state.ts:143 | AC US2/1 | Reviewer screenshots named by spec file and state (R5-18). | open |
| R6-13 | P3 | standards | stacks/react/catalogue/ui/sidebar.tsx:612 | – | `` `${70}%` `` inside `useState` (R5-20). | open |
| R6-14 | P3 | standards | stacks/react/template/e2e/check-state.spec.ts:61 | – | The cross-test guard test cannot run alone (it relies on the earlier test in the worker). | open |
| R6-15 | P3 | ui | stacks/react/template/e2e/tasks.spec.ts:77 | – | Scrolling the title to the top cuts the shell header off several baselines (R5-11). | open |
| R6-16 | P3 | ui | stacks/react/template/e2e/__screenshots__/check-state.spec.ts/guard-settings-light.png | – | The helper self-test baseline duplicates settings at rest (R5-12). | open |
| R6-17 | P3 | ui | stacks/react/template/e2e/__screenshots__/activity.spec.ts/server-mode-filtered-light.png | – | "Action" filters "What"; "Reset" vs "Clear filters" (R5-13). | open |
| R6-18 | P3 | ui | stacks/react/template/e2e/__screenshots__/catalogue.spec.ts/at-rest-data-table-light.png | UX-TABLE-03 | Mixed precision of % w/w in the showcase (R5-14). | open |
| R6-19 | P3 | ui | stacks/react/template/e2e/__screenshots__/tasks.spec.ts/polish-table-light.png | UX-TEXT-01 | The Polish state mixes Polish and English (R5-15). | open |

Verdict: blocked

## CI record (T014, SC-003, SC-006)

Runs of `ci.yml` through `workflow_dispatch`, job `Template smoke` in the pinned container
(`https://github.com/AdamixD/ai-factory-core/actions/runs/<id>`):

- Control series at the final configuration (`82f069f`, `maxDiffPixels: 250`, `threshold: 0.01`):
  46730662501, 46730674860, 46730689415 – all green, no difference, no flaky test. The same
  limit at `6fefb5d`: 46729882152, 46729894754, 46729910517 – all green.
- One-token change (SC-003): branch `exp/61-token-change` (`primary` oklch(0.205 0 0) → oklch(0.25
  0 0) in `design/DESIGN.md` and the generated `tokens.css`), run 46730315785 – `Template smoke`
  failed, 18 tests, 2,295 to 3,000 differing pixels per capture; the branch was deleted afterwards.
- Earlier runs (missing baselines, changed screens, the unstable states and the data-table
  defect they found) are listed in `tasks.md` under "CI record".
