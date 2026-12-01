# Tasks: Catalogue loading and error states, and a stricter visual baseline gate

**Input**: [spec.md](spec.md), [plan.md](plan.md)

**Tests**: regression tests first (af-triage defect path); they fail on the current code.

## Phase 1: Regression tests (red)

- [x] T001 [US1] Write the regression tests against the decided interfaces (plan decision 8): `data-table/data-table.test.tsx` – no row count, no "Page x of y" and no page buttons while the first server page loads; none after a failed client load; the table error text mentions search and filters; `states.test.tsx` – the default `ErrorState` text does not mention filters; `form-page/form-page.test.tsx` – `FormPageLoading` renders one status, the given number of section headings' skeletons and a footer; a template test for `WorkspaceSettingsPage` while `getSettings` is pending. Run them in a scratch product (`factory_init` + `npm test`) and record that they fail (SC-001)

## Phase 2: User Story 1 – blocks and the reference page (P1)

- [x] T002 [US1] `form-page/form-page.tsx` + `index.ts`: `FormPageLoading` in the section layout with the form footer (FR-001, plan decision 1)
- [x] T003 [P] [US1] `data-table/pagination.tsx` + `data-table.tsx`: `PaginationSkeleton` while loading, no footer after a failed load, `table.errorDescription` passed to `ErrorState` (FR-002, FR-003, plan decisions 2–3)
- [x] T004 [P] [US1] `i18n/en.ts`, `i18n/pl.ts`: neutral `states.errorDescription`, new `table.errorDescription` (FR-003)
- [x] T005 [US1] `WorkspaceSettingsPage.tsx` uses `FormPageLoading`; `CatalogueShowcase.tsx` shows it in "Page states"; `registry.json` description of the form-page block (FR-001)
- [x] T006 [US1] T001 passes; lint, typecheck, unit tests and build in the scratch product

## Phase 3: User Story 2 – the gate (P2)

- [x] T007 [US2] `e2e/state.ts`: round the inline `top` / `left` of open Base UI positioners to whole pixels before the capture (FR-005, plan decision 5)
- [x] T008 [P] [US2] `e2e/tasks.spec.ts`: "after delete" and "outdated URL defaults" scroll the footer into view (FR-006, plan decision 7)
- [x] T009 [P] [US2] `stacks/react/managed/ci.yml` (job `Web`) and `.github/workflows/ci.yml` (`Template smoke`): re-render step without `|| true`, `continue-on-error`, job summary line, `if-no-files-found: warn`, an error annotation when the re-render fails (FR-004, plan decision 4)
- [x] T010 [US2] `playwright.config.ts`: `maxDiffPixels: 25` and the comment (FR-005)
- [x] T011 [US2] Local run in the scratch product: `npm run e2e` (axe, no comparison) and `npm run e2e:shots` for the review; every check in `AGENTS.md`, Init smoke steps, Template smoke (`stack_smoke.py`)

## Phase 4: Baselines and the CI record (CI; each push approved by the maintainer)

- [x] T012 [US1] [US2] Push; `Template smoke` fails on the changed states and uploads `baselines`; `npm run e2e:accept -- <run id>` in `stacks/react/template/`; review the images; commit (SC-002)
- [ ] T013 [US2] Verification run green; control series of three `workflow_dispatch` runs green at the final configuration; a one-token change on a throwaway branch fails; record run ids, limits and the noise measured in `review.md` "CI record" (SC-003, SC-004)

## Phase 5: Docs and review

- [x] T014 [P] `design/UX.md` (UX-STATE-03, UX-STATE-04, UX-TABLE-02: "Implemented by" and "Checked by"), `docs/tech.md`, `docs/runbooks/visual-baselines.md`, ADR-0037 consequences line with a dated note (plan decision 6) (FR-007)
- [ ] T015 `af-code-review` with axes spec, standards and ui (screenshots of the changed states); rounds in `review.md` until a round without P0/P1 (SC-002)

## Records

- T001 red (2026-12-01, scratch product from `e258a71` with the new tests): 6 of 47 block and
  settings tests failed – the five new regression tests (form-page loading shape, settings
  page while loading, table footer while loading and after a failed load, the default error
  text) and the existing "shows the loading state until the page arrives", which passed when
  run alone (a timing flake of the first parallel run). After T002–T005: 284 of 284 passed.
- T011 (2026-12-01): every check in `AGENTS.md` green except `Review record` (no round yet);
  fresh `factory_init` + `stack_smoke.py`: 74 e2e tests passed (axe; no comparison on macOS).
- T012: CI run 46752181497 failed in `Template smoke` on 16 states (32 images: the changed
  states, the two tasks states and the catalogue showcase below the new cell) and uploaded
  `baselines`; accepted in `8af3327`.

- T009 checked by `scripts/tests/test_render_baselines_step.py` (review R2-1): the render
  step of both workflows runs with a stub `npx` for new images, no images, a failed re-render
  and a run without `test-results`; the summary line, the `images` output, the annotation and
  the step's exit code are asserted.

## Dependencies

T001 → Phase 2 → T007–T010 (parallel by file) → T011 → T012 → T013; T014 with Phase 4;
T015 after T012 (needs the new screenshots) and again after fixes.
