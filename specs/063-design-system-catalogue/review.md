# Review record: 063-design-system-catalogue

## Round 1 – 2026-12-01 – `a8ad4c2`

Axes: spec, standards

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | design/DESIGN.md:266 | AC US5/2, FR-009 | No check fails on a seeded icon-only button without an accessible name or a status shown by colour alone in a feature; E7 and E10 rely on positive tests and the axe scan of the showcase. | fixed in `21d806c` |
| R1-2 | P1 | spec | – | AC US7/2 | No test or recorded check shows that a link to a route that does not exist fails the type check. | fixed in `21d806c` |
| R1-3 | P1 | spec | stacks/react/template/src/app/CatalogueShowcase.tsx:85 | FR-010, T015 | The showcase does not render the data-table block, the form-page block or `NotFound`, `RoutePending`, `RouteError`, although it and `e2e/catalogue.spec.ts` claim every block; the deviation is not recorded. | fixed in `21d806c` |
| R1-4 | P1 | spec | design/UX.md:23 | Clarifications, FR-008 | The clarification says GOV.UK rules are quoted with the OGL v3 attribution; UX.md adapts them instead (licence-compliant, but a departure from a confirmed clarification without a spec change). | fixed in `459cc81` |
| R1-5 | P1 | spec | stacks/react/catalogue/blocks/data-table/data-table.tsx:232 | SC-003, UX-TABLE-07 | "Ascending first" sorting has no test; the rule's named check would not fail if numbers sorted descending on the first click. | fixed in `21d806c` |
| R1-6 | P2 | standards | scripts/ci/check_catalogue_changes.py:44 | VI | `web/vite.config.ts` names the motion chunk and writes the module list the motion budget relies on, but the `Catalogue` job does not protect it, while docs/tech.md says the budget is protected. | fixed in `21d806c` |
| R1-7 | P2 | standards | stacks/react/template/eslint.config.js:64 | AC US7/1, ADR-0035 | The router lint message names `useTableUrlState`, which does not exist (the adapter is `useUrlState`); the same stale name is in plan.md decision 4 and tasks.md T013. | fixed in `21d806c` |
| R1-8 | P2 | standards | stacks/react/catalogue/postprocess.py:71 | – | The patch parser and applier, its error paths, the unused `React` import removal and the `@/hooks/` detection have no tests; only `--check` on the current tree runs. | fixed in `21d806c` |
| R1-9 | P2 | standards | stacks/react/catalogue/blocks/form-page/form-page.tsx:142 | – | An `onSubmit` that throws becomes an unhandled rejection with no form error or summary; the block's contract does not say products must catch. | fixed in `21d806c` |
| R1-10 | P2 | spec | specs/063-design-system-catalogue/evals-results.md:20 | AC US8/1 | The list evals are recorded at 47/48 and 46/48 e2e; no re-run after the fix shows the list scenario passing. | fixed in `7a8b8dc` |
| R1-11 | P2 | spec | stacks/react/catalogue/blocks/data-table/search.ts:38 | Spec edge cases | The URL schema caps `q` at 200 characters with `.catch("")` while the search field has no limit: a longer search is lost on reload or when shared. | fixed in `21d806c` |
| R1-12 | P3 | standards | stacks/react/template/e2e/motion.ts:30 | – | `bodyRows` is a table helper kept in the motion helper module. | fixed in `21d806c` |
| R1-13 | P3 | standards | docs/tech.md:43 | ADR-0023 | The heading adds Polish vault note titles to an English doc. | fixed in `21d806c` |
| R1-14 | P3 | spec | specs/063-design-system-catalogue/plan.md:131 | – | Plan decision 9 numbers the aesthetic rules differently from DESIGN.md. | fixed in `21d806c` |
| R1-15 | P3 | spec | specs/063-design-system-catalogue/tasks.md:39 | – | T018 names `settings-page.tsx`; `SettingsPage` lives in `form-page/form-page.tsx`, not recorded in the implementation notes. | fixed in `21d806c` |
| R1-16 | P3 | spec | docs/tech.md:23 | II | The "Organisation design source" row lists `design/UX.md` but cites only ADR-0031 and ADR-0032. | fixed in `21d806c` |

Verdict: blocked

## Round 2 – 2026-12-01 – `459cc81`

Axes: spec, standards

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P1 | spec | design/UX.md:35 | SC-003, AC US4/3 | UX-FORM-01 (validate on submit; a corrected field clears its error as it changes) has no check that fails when the validation modes change; its named test never types after a failed submit. | fixed in `7a8b8dc` |
| R2-2 | P1 | spec | design/UX.md:249 | SC-003, AC US4/3 | UX-FILTER-03 (no history entry per keystroke; the field stops at the 200 characters the URL keeps) has no test of either part. | fixed in `7a8b8dc` |
| R2-3 | P2 | spec | stacks/react/template/e2e/motion.spec.ts:41 | AC US6/1 | Reduced-motion tests sample only the opening of the dialog, sheet and toast, not their closing. | fixed in `7a8b8dc` |
| R2-4 | P2 | spec | specs/063-design-system-catalogue/evals-results.md:62 | AC US8/1 | No recorded run shows the Polish list result passing e2e (48/50 in round 2). | fixed in `7a8b8dc` |
| R2-5 | P2 | standards | stacks/react/catalogue/blocks/confirm-dialog.tsx:46 | GR-ERR-001 | `ConfirmDialog` swallows an error thrown by `onConfirm` and relies on every caller to report it. | fixed in `7a8b8dc` |
| R2-6 | P2 | standards | stacks/react/template/src/features/tasks/TasksPage.tsx:83 | GR-ERR-001 | The row action "Mark as done" leaves a rejection unhandled; a failed single delete shows nothing. | fixed in `7a8b8dc` |
| R2-7 | P2 | standards | stacks/react/catalogue/postprocess.py:115 | – | A malformed patch named like an existing file crashes `process()` with a traceback instead of a problem. | fixed in `7a8b8dc` |
| R2-8 | P3 | spec | docs/tech.md:85 | II | The section "UI catalogue and organisation tokens" leaves out `web/src/components/blocks/` among the directories init writes. | fixed in `7a8b8dc` |
| R2-9 | P3 | spec | stacks/react/sections/tech.md:11 | II | The "Design tokens" row does not mention `src/styles/motion.ts` or the spring easings. | fixed in `7a8b8dc` |
| R2-10 | P3 | standards | stacks/react/catalogue/blocks/data-table/data-table.tsx:185 | GR-LOG-002 | A development diagnostic uses `console.warn`; the stack does not say this is the accepted way to warn in the browser. | fixed in `4765957` |
| R2-11 | P3 | standards | stacks/react/catalogue/blocks/states.tsx:130 | – | `RouteError` leaves a rejected `router.invalidate()` unhandled. | fixed in `7a8b8dc` |
| R2-12 | P3 | standards | stacks/react/catalogue/blocks/form-page/fields.tsx:213 | – | The "(optional)" marker is drawn in two ways with different spacing. | fixed in `7a8b8dc` |
| R2-13 | P3 | standards | stacks/react/catalogue/blocks/app-shell.tsx:245 | – | The children of `<Breadcrumb>` are not indented. | fixed in `7a8b8dc` |
| R2-14 | P3 | standards | scripts/tests/test_design_rules.py:40 | – | `parse()` keeps a string counter and the title in the rule's field dict. | fixed in `7a8b8dc` |

Verdict: blocked

## Round 3 – 2026-12-01 – `7a8b8dc`

Axes: spec, standards

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P1 | spec | design/UX.md:243 | SC-003, AC US4/3 | UX-FILTER-02 (counts of matching rows, a reset while anything filters) has no test of the counts or of the toolbar's Reset. | fixed in `4765957` |
| R3-2 | P2 | standards | stacks/react/catalogue/blocks/data-table/data-table.tsx:185 | GR-LOG-002 | The client-mode warning still uses `console.warn` in product source; a docs row is not a recorded exception to the logger rule. | fixed in `4765957` |
| R3-3 | P2 | spec | stacks/react/template/e2e/motion.spec.ts:51 | AC US6/1 | Nothing checks that a leaving toast does not slide under reduced motion. | fixed in `4765957` |
| R3-4 | P2 | spec | stacks/react/catalogue/blocks/data-table/data-table.test.tsx:170 | AC US2/3 | Server mode's loading state is never asserted. | fixed in `4765957` |
| R3-5 | P2 | spec | stacks/react/template/e2e/shell.spec.ts:91 | SC-003, UX-NAV-04 | The focus pass accepts any box-shadow as a ring, so a removed focus ring may pass. | fixed in `4765957` |
| R3-6 | P2 | spec | design/UX.md:84 | Clarifications | The clarification "long settings are split into sub-pages of the router" is in no rule, skill or doc. | fixed in `4765957` |
| R3-7 | P3 | standards | stacks/react/catalogue/postprocess.py:9 | – | The docstring says the script moves the `use-mobile` hook; it only rewrites the import. | fixed in `4765957` |
| R3-8 | P3 | standards | stacks/react/template/src/app/routes.test.tsx:12 | – | The runtime assertion of the typed-link test adds nothing to the `@ts-expect-error`. | fixed in `4765957` |
| R3-9 | P3 | standards | stacks/react/template/src/features/tasks/TasksPage.tsx:69 | – | The reference page rebuilds `columns`, `filters` and `rowLabel` on every render; the block does not say they should be stable. | fixed in `4765957` |
| R3-10 | P3 | standards | stacks/react/template/src/api/activity.ts:9 | – | The sort parameter is formatted by hand, duplicating `formatSort`, which the block does not export. | fixed in `4765957` |
| R3-11 | P3 | standards | stacks/react/template/e2e/axe.ts:15 | – | Fixed waits copy the spring settle time; a change of the motion tokens silently invalidates them. | fixed in `4765957` |
| R3-12 | P3 | spec | design/UX.md:259 | SC-003 | UX-NAV-01 does not name the test that checks the current item (`aria-current`). | fixed in `4765957` |
| R3-13 | P3 | spec | design/DESIGN.md:271 | FR-009 | E8's "state changes use the motion tokens" has no named check and no `review (#61)`. | fixed in `4765957` |

Verdict: blocked

## Round 4 – 2026-12-01 – `4765957`

Axes: spec, standards

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R4-1 | P1 | spec | stacks/react/catalogue/ui/sidebar.tsx:219 | ADR-0032, VII | The sidebar animates width, position, margin, height and padding on the spring easing, while accepted ADR-0032 and DESIGN.md say only transform and opacity animate; no ADR records the exception chosen in the motion lab. | fixed in `020a6a5` |
| R4-2 | P2 | spec | design/UX.md:221 | FR-008 | UX-TABLE-05 still names a development warning that commit `4765957` removed. | fixed in `020a6a5` |
| R4-3 | P2 | spec | stacks/react/template/src/app/routes.tsx:103 | Spec edge cases, FR-005 | No test throws from a route and checks the catalogue's error view and its retry inside the shell. | fixed in `020a6a5` |
| R4-4 | P2 | spec | specs/063-design-system-catalogue/tasks.md:63 | SC-008 | T030 is open and no run of every check, Init smoke and Template smoke is recorded. | fixed in `0a2b4f8` |
| R4-5 | P2 | standards | stacks/react/catalogue/blocks/states.tsx:131 | – | `RouteError` throws away a rejected `router.invalidate()` in an empty catch. | fixed in `020a6a5` |
| R4-6 | P3 | standards | scripts/tests/test_design_rules.py:97 | – | The rule check accepts any text containing "MUST" and any quoted string as a test title. | fixed in `020a6a5` |
| R4-7 | P3 | standards | stacks/react/catalogue/postprocess.py:99 | – | `apply_hunks` ignores the hunk line numbers, so a short-context hunk may land on an earlier duplicate. | fixed in `020a6a5` |
| R4-8 | P3 | standards | generator/factory/catalogue.py:136 | – | Nothing checks that a block's first file is the module the index names. | fixed in `020a6a5` |
| R4-9 | P3 | standards | stacks/react/catalogue/blocks/data-table/data-table.tsx:28 | – | A mis-indented import and a template-literal class name instead of `cn`. | fixed in `020a6a5` |

Verdict: blocked

## Round 5 – 2026-12-01 – `0a2b4f8`

Axes: spec, standards

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R5-1 | P1 | spec | stacks/react/catalogue/blocks/data-table/data-table.tsx:262 | FR-006, Clarifications (motion lab), plan decision 6 | No block animates the switch between a state view and its content; the first rows after loading do not enter, and `StateTransition` is unused and not on a spring. | fixed in `764b686` |
| R5-2 | P1 | spec | stacks/react/catalogue/blocks/app-shell.tsx:296 | FR-007, US9, UX-TEXT-01 | With locale `pl` the app shell still shows English texts of the components it composes: the sidebar rail, the mobile sidebar sheet, the mode toggle and the toast close button. | fixed in `764b686` |
| R5-3 | P2 | spec | docs/adr/ADR-0036-catalogue-v1-operate-blocks-and-the-ux-standard.md:47 | II, ADR-0032 | The toast also animates its height, which ADR-0036 and E8 do not record as an exception. | fixed in `764b686` |
| R5-4 | P2 | standards | stacks/react/catalogue/blocks/i18n/pl.ts:1 | VIII, ADR-0023 | The Polish dictionary is justified as the language exception of ADR-0023, which covers only source material; the extension rests on proposed ADR-0036 and constitution VIII is not qualified. | fixed in `764b686` |
| R5-5 | P2 | standards | stacks/react/template/src/api/client.ts:20 | GR-ERR-001 | A JSON parse failure of a successful response is thrown away and resurfaces as a schema error about `undefined`. | fixed in `764b686` |
| R5-6 | P3 | spec | stacks/react/catalogue/blocks/form-page/form-page.tsx:295 | UX-ACT-05 | "Save changes" is disabled until a change without a visible reason, against UX-ACT-05. | fixed in `764b686` |
| R5-7 | P3 | standards | stacks/react/catalogue/blocks/data-table/bulk-actions.tsx:85 | – | `run` reports and re-throws; the direct path then swallows the re-thrown error. | fixed in `764b686` |
| R5-8 | P3 | standards | stacks/react/template/e2e/motion.spec.ts:53 | – | The reduced-motion close test passes when no frame was sampled. | fixed in `764b686` |
| R5-9 | P3 | standards | scripts/tests/test_design_rules.py:186 | – | A comment names a string the check does not use. | fixed in `764b686` |
| R5-10 | P3 | standards | design/tokens/motion.tokens.json:2 | ADR-0036 | The tokens' description still says only transform and opacity animate. | fixed in `764b686` |

Verdict: blocked

## Round 6 – 2026-12-01 – `5eb5adf`

Axes: spec, standards

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R6-1 | P1 | spec | stacks/react/template/e2e/activity.spec.ts:7 | FR-010, SC-002, AC US1/4 | Axe never scans several states composed in the pages: the table's loading rows, its error state (server mode) and its empty data set, the loading and error states of `/settings`, and the shell's route pending and error views. | fixed in `68563ee` |
| R6-2 | P1 | standards | stacks/react/catalogue/blocks/data-table/bulk-actions.tsx:45 | UX-ACT-03 | No test covers the failure paths of `BulkActionBar`: the direct path's error toast with the selection kept, and the confirmed path's dialog staying open. | fixed in `68563ee` |
| R6-3 | P2 | spec | stacks/react/template/e2e/motion.spec.ts:41 | AC US6/1, FR-006 | The alert dialog (its own motion patch, behind `ConfirmDialog` and the leave dialog) is not checked under reduced motion. | fixed in `68563ee` |
| R6-4 | P2 | standards | stacks/react/catalogue/README.md:24 | AGENTS.md, II, FR-013 | The README, `docs/structure.md` and the `postprocess.py` docstring describe patches as motion only and do not name `ui/labels.tsx`; `764b686` added the sidebar and toast patches and the labels file. | fixed in `68563ee` |
| R6-5 | P2 | standards | docs/adr/ADR-0036-catalogue-v1-operate-blocks-and-the-ux-standard.md:59 | VIII, Governance | The Polish dictionary rests on a proposed ADR and an `AGENTS.md` line; constitution VIII still says everything is in English and is not amended. | open |
| R6-6 | P3 | standards | stacks/react/catalogue/blocks/data-table/bulk-actions.tsx:60 | – | A failed confirmed bulk action is reported twice: an error toast and the dialog's alert. | fixed in `68563ee` |
| R6-7 | P3 | standards | stacks/react/template/src/features/activity/ActivityPage.tsx:40 | – | The server-mode reference page passes inline `getRowId`, `rowLabel` and `filters`, against the block's doc comment. | fixed in `68563ee` |
| R6-8 | P3 | spec | stacks/react/template/e2e/activity.spec.ts:7 | SC-004 | The server-mode copied-URL round trip never sorts. | fixed in `68563ee` |

Verdict: blocked

## Round 7 – 2026-12-01 – `063d1a7`

Axes: spec, standards

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R7-1 | P2 | spec | stacks/react/template/src/app/routes.tsx:50 | FR-010, SC-002, Clarifications (app shell) | The app shell's navigation counters, context switcher, header actions and open account menu are supported but rendered by no page, showcase or test, so axe never scans them. | open |
| R7-2 | P3 | standards | docs/tech.md:79 | II | The catalogue procedure regenerates only `tokens.css` (not `motion.ts`) and calls the patches motion patches only. | open |
| R7-3 | P3 | standards | stacks/react/template/eslint.config.js:64 | ADR-0035 | The router lint message and `docs/tech.md:120` leave out `useNavigateTo`. | open |

Verdict: pass with remarks
