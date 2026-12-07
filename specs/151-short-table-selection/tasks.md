---
description: "Tasks for the short mode of the data-table block"
---

# Tasks: Short-table selection with a maximum number of rows

**Input**: [spec.md](spec.md), [plan.md](plan.md), [research.md](research.md),
[data-model.md](data-model.md), [contracts/short-mode-api.md](contracts/short-mode-api.md),
[quickstart.md](quickstart.md)

**Tests**: Requested (spec SC-003, issue done criteria): Vitest tests next to the block,
written first and failing before the implementation; the showcase end-to-end states.

Paths: catalogue = `stacks/react/catalogue/`, template = `stacks/react/template/`.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can run in parallel (different files, no dependency on an unfinished task)
- **[Story]**: US1–US3 of spec.md

---

## Phase 1: Setup

- [x] T001 Verify research R5 in a scratch product (`factory_init` + `npm ci` in `web/`): does `ButtonLink to="/a?b=1"` of TanStack Router 1.170.46 navigate to path `/a` with search `b=1`? Record the answer as a line under R5 in `specs/151-short-table-selection/research.md` (decides whether T006 changes `ButtonLink`)

---

## Phase 2: Foundational (blocking)

- [x] T002 [P] Add `SHORT_MODE_LIMIT = 25` with its doc comment beside `CLIENT_MODE_LIMIT` in `stacks/react/catalogue/blocks/data-table/search.ts` (data-model.md `SHORT_MODE_LIMIT`)
- [x] T003 [P] Add the keys `table.selectCount(min, max)`, `table.selectedOfMax(n, max)` and `table.selection` in `stacks/react/catalogue/blocks/i18n/en.ts` and `stacks/react/catalogue/blocks/i18n/pl.ts` with the texts of contracts/short-mode-api.md › Dictionary keys (research R7)
- [x] T004 Create `stacks/react/catalogue/blocks/data-table/short-table.tsx` with the types `ShortAction`, `ShortSelection`, `ShortTableProps` of contracts/short-mode-api.md (data-model.md `ShortTableProps.mode`, `ShortTableProps.label`, `ShortTableProps.columns`, `ShortTableProps.data`, `ShortTableProps.getRowId`, `ShortTableProps.rowLabel`, `ShortTableProps.empty`, `ShortTableProps.error`, `ShortTableProps.onRetry`, `ShortTableProps.selection`) and a `ShortTable` that renders every row with the column helpers, the table `aria-label`, no toolbar, footer or bulk bar (plan design 2)
- [x] T005 Make `DataTableProps` the union of client, server and `ShortTableProps`, rename the present body to an internal `PagedTable` without behaviour change, and dispatch `mode: "short"` to `ShortTable` before any hook in `stacks/react/catalogue/blocks/data-table/data-table.tsx`; export `StateRow` and `LoadingRows` for reuse; update the header comment (plan design 1, research R1)
  - Done with one change: `MotionRow`, `StateRow`, `LoadingRows` and the state fade moved to a shared `blocks/data-table/body-rows.tsx` (plan design 2's shared module), because exporting them from `data-table.tsx` to `short-table.tsx` would be an import cycle (`import-x/no-cycle`); the registry lists the new file.
- [x] T006 [P] Export `SHORT_MODE_LIMIT`, `ShortAction`, `ShortSelection`, `ShortTableProps` from `stacks/react/catalogue/blocks/data-table/index.ts`; if T001 found that `to` does not take a query string, add optional `search` and `hash` to `ButtonLink` in `stacks/react/catalogue/blocks/navigation.tsx` (contracts › Navigation block)
  - T001 found that `to` takes a query string and a hash: `ButtonLink` is unchanged.

**Checkpoint**: the paged tests in `data-table.test.tsx` pass unchanged; `DataTable mode="short"` typechecks.

---

## Phase 3: User Story 1 – Tick a fixed number of rows and open the action (P1) 🎯 MVP

**Goal**: selection of at most `max` rows with one navigating action and its visible reason.

**Independent Test**: spec US1 – four rows, max 2, min 2: tick two, others disabled, hint "Select 2 · 2 of 2 selected", the link opens the path built from the rows in table order.

### Tests (write first, must fail)

- [x] T007 [US1] Create `stacks/react/catalogue/blocks/data-table/short-table.test.tsx` (router + `LocaleProvider` harness like `data-table.test.tsx`) with: "disables the unticked rows at the maximum and says why next to the action" (spec US1 scenarios 1–3), "opens the action's link with the ticked rows in table order" (scenario 4, including a `href` with a query string), "says Select 1 to 3 and links from one ticked row" (scenario 5), "says the hint, the count and the checkbox names in Polish" (scenario 6), "drops a ticked row that leaves the data", "keeps the action disabled while loading, after a failure and with fewer rows than min"

### Implementation

- [x] T008 [US1] Add the selection column (sr-only header `table.selection`, `selectRow` names, `disabled` from `row.getCanSelect()`, `aria-describedby` to the hint) and `enableRowSelection` limited by `ShortSelection.max` (data-model.md `ShortSelection.max`) in `stacks/react/catalogue/blocks/data-table/short-table.tsx` (plan design 3, research R3)
- [x] T009 [US1] Add the action row in `stacks/react/catalogue/blocks/data-table/short-table.tsx`: `ButtonLink` to `ShortAction.href(rows)` with rows in table order when `min ≤ n ≤ max`, otherwise a disabled `Button` with the same label and icon and `aria-describedby`; the `aria-live` hint `selectCount · selectedOfMax` (data-model.md `ShortAction.label`, `ShortAction.icon`, `ShortAction.min`, `ShortAction.href`; plan design 4, research R4, R5)
- [x] T010 [US1] Prune ticked IDs that are no longer in `data` and count only rows of the row model in `stacks/react/catalogue/blocks/data-table/short-table.tsx` (data-model.md › In-memory state, row selection)

**Checkpoint**: T007 passes; US1 works on its own.

---

## Phase 4: User Story 2 – A short read-only list (P2)

**Goal**: no toolbar, no paging, local sorting, the UX states.

**Independent Test**: spec US2 – a short table without selection shows every row, sorts ascending first without changing the address, and shows loading, error with retry and empty.

### Tests (write first, must fail)

- [x] T011 [US2] Add to `stacks/react/catalogue/blocks/data-table/short-table.test.tsx`: "shows every row of a short table without a toolbar, selection or paging" (spec US2 scenario 1), "sorts a short table ascending first without changing the address" (scenario 2), "keeps the selection of a short table when it is sorted" (spec FR-007), "shows the loading, error and empty states of a short table" (scenario 3: one `status` announcement, the default error text without search or filters, retry calls `onRetry`)

### Implementation

- [x] T012 [US2] Add local `sorting` state with `enableMultiSort: false` and `sortDescFirst: false`, and keep `rowSelection` across sorts, in `stacks/react/catalogue/blocks/data-table/short-table.tsx` (research R2)
- [x] T013 [US2] Render the loading rows (`LoadingRows`, 3 rows, `states.loading`), `ErrorState` with its default text and `ShortTableProps.onRetry`, and `ShortTableProps.empty` through `StateRow`, with the paged table's row motion, in `stacks/react/catalogue/blocks/data-table/short-table.tsx` (data-model.md `ShortTableProps.data`, `ShortTableProps.error`, `ShortTableProps.empty`; plan design 2)

**Checkpoint**: T011 passes; US1 tests still pass.

---

## Phase 5: User Story 3 – Rule, limit and example (P3)

**Goal**: the limit is reported, the UX standard and registry name the mode, the showcase shows it with baselines.

**Independent Test**: spec US3 – 26 rows report a development error and show 26 rows; the design-rules test passes; the showcase states pass axe and match their baselines.

### Tests (write first, must fail)

- [x] T014 [US3] Add to `stacks/react/catalogue/blocks/data-table/short-table.test.tsx`: "reports a short table above the limit in development and still shows every row" (spec US3 scenario 2, `vi.spyOn(console, "error")`) and "reports an invalid min or max in development" (spec edge case)
- [x] T015 [P] [US3] Add "Short table" to the at-rest loop and the state "short table at the maximum" (tick two versions, expect the link "Compare" and two disabled checkboxes, then untick) in `stacks/react/template/e2e/catalogue.spec.ts` (plan design 10)

### Implementation

- [x] T016 [US3] Add the development effect for `data.length > SHORT_MODE_LIMIT`, `max < 1` and `min > max`, with the normalisation of `ShortSelection.max` and `ShortAction.min`, in `stacks/react/catalogue/blocks/data-table/short-table.tsx` (data-model.md `ShortTableProps.data`, `ShortSelection.max`, `ShortAction.min`; research R6)
- [x] T017 [P] [US3] Add the section "Short table" after "Data table" (four versions of FM-1042, `max: 2`, action "Compare" with `GitCompareIcon`, `min: 2`) in `stacks/react/template/src/app/CatalogueShowcase.tsx` (plan design 9)
- [x] T018 [P] [US3] Add `short-table.tsx` and `short-table.test.tsx` (`registry:block`, targets under `src/components/blocks/data-table/`) and the short mode in the description of the `data-table` item in `stacks/react/catalogue/registry.json` (plan design 7)
- [x] T019 [P] [US3] Update UX-TABLE-01, UX-TABLE-02 (rule), UX-TABLE-06 (rule), UX-TABLE-07, UX-ACT-04 and UX-ACT-05 (Implemented by, Checked by with the exact test titles of T007, T011, T014) in `design/UX.md` (plan design 8)
- [x] T020 [P] [US3] Map "a short list of one parent record (≤ 25 rows) → `DataTable` `mode: \"short\"`" in step 1 of "Build a screen" in `skills/af-ui/SKILL.md` (plan design 12)

**Checkpoint**: unit tests, design-rules test and the local end-to-end run (axe, no comparison on macOS) pass.

---

## Phase 6: Polish and cross-cutting

- [x] T021 Run `python3 -m unittest scripts/tests/test_design_rules.py`, `python3 -m unittest discover -s scripts/tests -p 'test_*.py'`, `uv run generator/factory_sync.py --check`, the generator tests, `python3 scripts/ci/check_sources.py`, `check_spec_artifacts.py` and the Template smoke (`factory_init` + `stack_smoke.py --stack react`) per `AGENTS.md` › Checks and quickstart.md §1, §4
- [ ] T022 Commit the implementation; with the maintainer's yes push `feat/151-short-table-selection`, run `gh workflow run ci.yml --ref feat/151-short-table-selection`, then in `stacks/react/template/` `npm run e2e:accept -- <run id>`; review and commit the new `stacks/react/template/e2e/__screenshots__/catalogue.spec.ts/at-rest-short-table-{light,dark}.png`, `short-table-at-the-maximum-{light,dark}.png` and any changed capture (ADR-0053, plan design 13, quickstart.md §3)
- [ ] T023 Review the branch with `af-code-review` (axes incl. `ui` on the accepted baselines) and record the round in `specs/151-short-table-selection/review.md`

---

## Dependencies and execution order

- T001 → T006 (whether `ButtonLink` changes) and T009.
- Phase 2: T002, T003 in parallel; T004 → T005 → T006.
- US1 (T007 → T008 → T009 → T010) and US2 (T011 → T012 → T013) both need Phase 2; they touch the same two files, so run them one after the other (US1 first).
- US3: T014 → T016 after US2; T015, T017, T018, T019, T020 in parallel once T009 exists (T019 needs the final test titles of T007, T011, T014).
- Polish: T021 after all stories; T022 after T021; T023 after T022.

## Parallel example

```text
Phase 2: T002 (search.ts) ‖ T003 (en.ts, pl.ts)
US3:     T015 (catalogue.spec.ts) ‖ T017 (CatalogueShowcase.tsx) ‖ T018 (registry.json) ‖ T019 (UX.md) ‖ T020 (af-ui SKILL.md)
```

## Implementation strategy

MVP = Phase 1–3 (US1): the pilot's "tick two, then compare" table. Then US2 (read-only and
states), then US3 (limit, rules, registry, showcase, baselines). One pull request for all three:
the baselines need one CI run, and UX.md names tests of every story.
