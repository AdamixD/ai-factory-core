# Tasks: Catalogue loading and error states, and a stricter visual baseline gate

**Input**: [spec.md](spec.md), [plan.md](plan.md)

**Tests**: regression tests first (af-triage defect path); they fail on the current code.

## Phase 1: Regression tests (red)

- [ ] T001 [US1] Write the regression tests against the decided interfaces (plan decision 8): `data-table/data-table.test.tsx` – no row count, no "Page x of y" and no page buttons while the first server page loads; none after a failed client load; the table error text mentions search and filters; `states.test.tsx` – the default `ErrorState` text does not mention filters; `form-page/form-page.test.tsx` – `FormPageLoading` renders one status, the given number of section headings' skeletons and a footer; a template test for `WorkspaceSettingsPage` while `getSettings` is pending. Run them in a scratch product (`factory_init` + `npm test`) and record that they fail (SC-001)

## Phase 2: User Story 1 – blocks and the reference page (P1)

- [ ] T002 [US1] `form-page/form-page.tsx` + `index.ts`: `FormPageLoading` in the section layout with the form footer (FR-001, plan decision 1)
- [ ] T003 [P] [US1] `data-table/pagination.tsx` + `data-table.tsx`: `PaginationSkeleton` while loading, no footer after a failed load, `table.errorDescription` passed to `ErrorState` (FR-002, FR-003, plan decisions 2–3)
- [ ] T004 [P] [US1] `i18n/en.ts`, `i18n/pl.ts`: neutral `states.errorDescription`, new `table.errorDescription` (FR-003)
- [ ] T005 [US1] `WorkspaceSettingsPage.tsx` uses `FormPageLoading`; `CatalogueShowcase.tsx` shows it in "Page states"; `registry.json` description of the form-page block (FR-001)
- [ ] T006 [US1] T001 passes; lint, typecheck, unit tests and build in the scratch product

## Phase 3: User Story 2 – the gate (P2)

- [ ] T007 [US2] `e2e/state.ts`: round the inline `top` / `left` of open Base UI positioners to whole pixels before the capture (FR-005, plan decision 5)
- [ ] T008 [P] [US2] `e2e/tasks.spec.ts`: "after delete" and "outdated URL defaults" scroll the footer into view (FR-006, plan decision 7)
- [ ] T009 [P] [US2] `stacks/react/managed/ci.yml` (job `Web`) and `.github/workflows/ci.yml` (`Template smoke`): re-render step without `|| true`, `continue-on-error`, job summary line, `if-no-files-found: warn`, an error annotation when the re-render fails (FR-004, plan decision 4)
- [ ] T010 [US2] `playwright.config.ts`: `maxDiffPixels: 25` and the comment (FR-005)
- [ ] T011 [US2] Local run in the scratch product: `npm run e2e` (axe, no comparison) and `npm run e2e:shots` for the review; every check in `AGENTS.md`, Init smoke steps, Template smoke (`stack_smoke.py`)

## Phase 4: Baselines and the CI record (CI; each push approved by the maintainer)

- [ ] T012 [US1] [US2] Push; `Template smoke` fails on the changed states and uploads `baselines`; `npm run e2e:accept -- <run id>` in `stacks/react/template/`; review the images; commit (SC-002)
- [ ] T013 [US2] Verification run green; control series of three `workflow_dispatch` runs green at the final configuration; a one-token change on a throwaway branch fails; record run ids, limits and the noise measured in `review.md` "CI record" (SC-003, SC-004)

## Phase 5: Docs and review

- [ ] T014 [P] `design/UX.md` (UX-STATE-03, UX-STATE-04, UX-TABLE-02: "Implemented by" and "Checked by"), `docs/tech.md`, `docs/runbooks/visual-baselines.md`, ADR-0037 consequences line with a dated note (plan decision 6) (FR-007)
- [ ] T015 `af-code-review` with axes spec, standards and ui (screenshots of the changed states); rounds in `review.md` until a round without P0/P1 (SC-002)

## Dependencies

T001 → Phase 2 → T007–T010 (parallel by file) → T011 → T012 → T013; T014 with Phase 4;
T015 after T012 (needs the new screenshots) and again after fixes.
