# Tasks: A product sets the fixed time of its end-to-end tests

**Input**: [spec.md](spec.md), [plan.md](plan.md)

## Phase 1: Setup

- [x] T001 Confirm the baseline: `npm test` in `stacks/react/template` passes on the branch before any change (plan decision 8)

## Phase 2: Foundational

- [x] T002 Write `stacks/react/template/clock.rules.test.ts` and list it in `stacks/react/template/tsconfig.node.json`; run it and see it fail (no `e2e/clock.ts`, no check) (spec FR-005, SC-001; plan decision 3)

## Phase 3: User Story 1 – A product runs every end-to-end test at its own date (P1) 🎯 MVP

**Independent test**: the rule test's value case passes; in a scratch product another time in `e2e/clock.ts` reaches the clock test; the `Catalogue` check accepts the change.

- [x] T003 [US1] Add `stacks/react/template/e2e/clock.ts` with the default time and the comment (spec FR-001; plan decision 1)
- [x] T004 [US1] `stacks/react/template/e2e/state.ts`: import the time from `./clock`, export `FIXED_TIME` with it, header comment (spec FR-002; plan decision 2)
- [x] T005 [P] [US1] `stacks/react/template/e2e/check-state.spec.ts`: compare the page's time with `FIXED_TIME` from `./clock` (spec FR-005; plan decision 4)
- [x] T006 [P] [US1] `scripts/tests/test_check_catalogue_changes.py`: a change of `web/e2e/clock.ts` alone passes (spec FR-004, SC-004; plan decision 5)
- [x] T007 [P] [US1] `.github/workflows/ci.yml` Init smoke: `test -f web/e2e/clock.ts` (spec FR-007; plan decision 6)

## Phase 4: User Story 2 – An invalid time fails loudly (P2)

**Independent test**: the rule test's invalid cases pass.

- [x] T008 [US2] `stacks/react/template/e2e/state.ts`: `fixedTime(value)` – pattern, round-trip of the fields, the error naming `e2e/clock.ts` and the value; `FIXED_TIME = fixedTime(…)` (spec FR-003; plan decision 2)

## Phase 5: User Story 3 – The agent building a prototype sets the time (P3)

**Independent test**: the rule appears in `af-prototype` and the stack sections name the file.

- [x] T009 [P] [US3] `skills/af-prototype/references/build.md`: the end-to-end row sets `e2e/clock.ts` after the last sample event (spec FR-007)
- [x] T010 [P] [US3] `stacks/react/sections/tech.md` and `stacks/react/sections/structure.md`: name `e2e/clock.ts` (spec FR-007)

## Phase 6: Polish

- [x] T011 [P] Core `docs/tech.md`, `docs/structure.md`, `docs/runbooks/visual-baselines.md`: the time comes from `web/e2e/clock.ts` (spec FR-007; plan decision 7)
- [x] T012 Template: `npm run lint`, `npm run typecheck`, `npm test` in `stacks/react/template` (spec FR-006: no lint change needed)
- [x] T013 Core checks: `check_doc_ids.py`, `factory_sync.py --check`, `check_sources.py`, the script and generator unit tests
- [x] T014 Template smoke locally (factory init + `stack_smoke.py --stack react`), no baseline changed; in the scratch product another `clock.ts` time passes `e2e/check-state.spec.ts`, an invalid one stops the run (spec SC-002, SC-003)

## Dependencies

- T002 before T003–T008 (red first). T003 before T004; T004 before T005 and T008.
- US1 is the MVP; US2 extends `state.ts` after US1; US3 and Polish are independent of US2.

## Parallel examples

- After T004: T005, T006, T007, T009, T010 and T011 touch different files.

## Results (2026-12-04)

- T002: `clock.rules.test.ts` failed without `e2e/clock.ts` (import error) and with `clock.ts` and the old `state.ts` (3 of 4); it passes 4 of 4 after T004 and T008.
- T012: lint, typecheck and unit tests pass in a product made by `factory init`. Review R1-1: `eslint.rules.test.ts` proves that lint lets a test and a helper move the page clock (`page.clock.setFixedTime`, `fastForward`); it passes.
- T013: `check_doc_ids`, `factory_sync --check`, `check_sources`, script tests (342) and generator tests (154) pass.
- T014: template smoke passes (306 unit tests, 78 end-to-end tests); baselines are compared only in the container, so CI `Template smoke` confirms that none changed. With `clock.ts` at `2026-12-15T10:00:00+01:00` the clock test passes; with `2026-12-15T09:00:00` the run stops: `e2e/clock.ts: FIXED_TIME must be an ISO 8601 date and time with Z or an offset, got "2026-12-15T09:00:00"`.
