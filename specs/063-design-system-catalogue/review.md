# Review record: 063-design-system-catalogue

## Round 1 – 2026-12-01 – `a8ad4c2`

Axes: spec, standards

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | design/DESIGN.md:266 | AC US5/2, FR-009 | No check fails on a seeded icon-only button without an accessible name or a status shown by colour alone in a feature; E7 and E10 rely on positive tests and the axe scan of the showcase. | open |
| R1-2 | P1 | spec | – | AC US7/2 | No test or recorded check shows that a link to a route that does not exist fails the type check. | open |
| R1-3 | P1 | spec | stacks/react/template/src/app/CatalogueShowcase.tsx:85 | FR-010, T015 | The showcase does not render the data-table block, the form-page block or `NotFound`, `RoutePending`, `RouteError`, although it and `e2e/catalogue.spec.ts` claim every block; the deviation is not recorded. | open |
| R1-4 | P1 | spec | design/UX.md:23 | Clarifications, FR-008 | The clarification says GOV.UK rules are quoted with the OGL v3 attribution; UX.md adapts them instead (licence-compliant, but a departure from a confirmed clarification without a spec change). | open |
| R1-5 | P1 | spec | stacks/react/catalogue/blocks/data-table/data-table.tsx:232 | SC-003, UX-TABLE-07 | "Ascending first" sorting has no test; the rule's named check would not fail if numbers sorted descending on the first click. | open |
| R1-6 | P2 | standards | scripts/ci/check_catalogue_changes.py:44 | VI | `web/vite.config.ts` names the motion chunk and writes the module list the motion budget relies on, but the `Catalogue` job does not protect it, while docs/tech.md says the budget is protected. | open |
| R1-7 | P2 | standards | stacks/react/template/eslint.config.js:64 | AC US7/1, ADR-0035 | The router lint message names `useTableUrlState`, which does not exist (the adapter is `useUrlState`); the same stale name is in plan.md decision 4 and tasks.md T013. | open |
| R1-8 | P2 | standards | stacks/react/catalogue/postprocess.py:71 | – | The patch parser and applier, its error paths, the unused `React` import removal and the `@/hooks/` detection have no tests; only `--check` on the current tree runs. | open |
| R1-9 | P2 | standards | stacks/react/catalogue/blocks/form-page/form-page.tsx:142 | – | An `onSubmit` that throws becomes an unhandled rejection with no form error or summary; the block's contract does not say products must catch. | open |
| R1-10 | P2 | spec | specs/063-design-system-catalogue/evals-results.md:20 | AC US8/1 | The list evals are recorded at 47/48 and 46/48 e2e; no re-run after the fix shows the list scenario passing. | open |
| R1-11 | P2 | spec | stacks/react/catalogue/blocks/data-table/search.ts:38 | Spec edge cases | The URL schema caps `q` at 200 characters with `.catch("")` while the search field has no limit: a longer search is lost on reload or when shared. | open |
| R1-12 | P3 | standards | stacks/react/template/e2e/motion.ts:30 | – | `bodyRows` is a table helper kept in the motion helper module. | open |
| R1-13 | P3 | standards | docs/tech.md:43 | ADR-0023 | The heading adds Polish vault note titles to an English doc. | open |
| R1-14 | P3 | spec | specs/063-design-system-catalogue/plan.md:131 | – | Plan decision 9 numbers the aesthetic rules differently from DESIGN.md. | open |
| R1-15 | P3 | spec | specs/063-design-system-catalogue/tasks.md:39 | – | T018 names `settings-page.tsx`; `SettingsPage` lives in `form-page/form-page.tsx`, not recorded in the implementation notes. | open |
| R1-16 | P3 | spec | docs/tech.md:23 | II | The "Organisation design source" row lists `design/UX.md` but cites only ADR-0031 and ADR-0032. | open |

Verdict: blocked
