# Review record: 061-ui-review-gates

## Round 1 – 2026-12-01 – `858b0e6`

Axes: spec, standards, ui

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | stacks/react/template/e2e/__screenshots__ | AC US3/2, AC US3/5, AC US6/2, SC-003, SC-006 | No baselines are committed (T014 open) and no container run is recorded; with `AF_BASELINES=1` and `updateSnapshots: "none"` Template smoke and the product job `Web` fail on every checked state until they land. | open |
| R1-2 | P1 | ui | stacks/react/template/e2e/state.ts:102 | SC-003, FR-006, AC US6/2 | `checkState` compares the viewport while axe scans the whole page; the lower sections of the catalogue showcase (Route views, the rest of the Form and Data cards) are never in a baseline, so a change there passes the visual gate. | open |
| R1-3 | P1 | spec | specs/061-ui-review-gates/evals-results.md | AC US2/4 | No eval or recorded check shows that the review stops and says why when the screenshots cannot be captured. | open |
| R1-4 | P1 | spec | skills/af-code-review/evals/evals.json | AC US3/4 | No eval or recorded check covers a branch that changes baselines: nothing shows the `ui` reviewer getting before and after pairs. | open |
| R1-5 | P1 | spec | specs/061-ui-review-gates/evals-results.md | AC US8/2 | No check that the `standards` axis reports no language finding for a Polish `overridden:` reason. | open |
| R1-6 | P1 | standards | stacks/react/template/scripts/baselines.mjs:44 | FR-006 | `baselines.mjs` (`copyChanged`, argument checks of `accept`, the stop without docker in `update`) and `e2e-shots.mjs` (failure when the tests fail) have no test. | open |
| R1-7 | P1 | standards | stacks/react/template/e2e/state.ts:71 | FR-006 | The guards of `checkState` (a name without letters or digits, a state checked twice in one test, a state name shared by two tests of a file) have no test. | open |
| R1-8 | P2 | standards | stacks/react/template/scripts/e2e-shots.mjs:25 | – | `rmSync` of the directory the user passes deletes any path without a check (`-- .` deletes `web/`). | open |
| R1-9 | P2 | standards | stacks/react/template/scripts/baselines.mjs:77 | – | `update` checks only `docker --version`; with the CLI but no running daemon the message blames the tests. | open |
| R1-10 | P2 | spec | docs/tech.md:412 | II | The baseline path is documented as `<spec>/<state>-…`; `snapshotPathTemplate` writes `<spec>.spec.ts/<state>-<project>.png` (also `stacks/react/sections/structure.md`). | open |
| R1-11 | P2 | ui | stacks/react/catalogue/blocks/i18n/en.ts:31 | UX-TEXT-02, UX-STATE-04 | The settings loading error says "Your filters are kept." on a page without filters (catalogue text, not introduced by this range; the first baselines would approve it). | open |
| R1-12 | P2 | ui | stacks/react/template/e2e/states.spec.ts | UX-STATE-03, UX-TABLE-02 | While loading and after a failed load the table footer shows "0 rows" and "Page 1 of 1" (not introduced by this range). | open |
| R1-13 | P2 | ui | stacks/react/template/e2e/tasks.spec.ts:101 | UX-TEXT-01 | The Polish state mixes Polish block texts with English page texts (reference application, not introduced by this range). | open |
| R1-14 | P3 | spec | stacks/react/template/scripts/e2e-shots.mjs:2 | – | Header says "full-page screenshot"; `checkState` captures the viewport (also T005's wording). | open |
| R1-15 | P3 | spec | stacks/react/sections/tech.md:18 | – | The End-to-end row still says every page test ends with the axe scan; no `checkState` or baselines. | open |
| R1-16 | P3 | spec | skills/af-roadmap/evals/fixture/prototype/web/src/mocks/handlers.ts | – | The af-roadmap fixture change is not named in plan or tasks, only in evals-results.md. | open |
| R1-17 | P3 | ui | stacks/react/template/e2e/state.ts:102 | – | The mouse stays where the last click left it, so screenshots capture hover styles (for example "Create task" in new-task error summary). | open |
| R1-18 | P3 | standards | generator/tests/test_sync.py:318 | – | Three blank lines before `class UiFileClass`. | open |

Verdict: blocked
