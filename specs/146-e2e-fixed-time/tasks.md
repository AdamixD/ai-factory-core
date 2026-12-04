# Tasks: A product sets the fixed time of its end-to-end tests

**Input**: [spec.md](spec.md), [plan.md](plan.md)

## Phase 1: Setup

- [ ] T001 Confirm the baseline: `npm test` in `stacks/react/template` passes on the branch before any change (plan decision 8)

## Phase 2: Foundational

- [ ] T002 Write `stacks/react/template/clock.rules.test.ts` and list it in `stacks/react/template/tsconfig.node.json`; run it and see it fail (no `e2e/clock.ts`, no check) (spec FR-005, SC-001; plan decision 3)

## Phase 3: User Story 1 – A product runs every end-to-end test at its own date (P1) 🎯 MVP

**Independent test**: the rule test's value case passes; in a scratch product another time in `e2e/clock.ts` reaches the clock test; the `Catalogue` check accepts the change.

- [ ] T003 [US1] Add `stacks/react/template/e2e/clock.ts` with the default time and the comment (spec FR-001; plan decision 1)
- [ ] T004 [US1] `stacks/react/template/e2e/state.ts`: import the time from `./clock`, export `FIXED_TIME` with it, header comment (spec FR-002; plan decision 2)
- [ ] T005 [P] [US1] `stacks/react/template/e2e/check-state.spec.ts`: compare the page's time with `FIXED_TIME` from `./clock` (spec FR-005; plan decision 4)
- [ ] T006 [P] [US1] `scripts/tests/test_check_catalogue_changes.py`: a change of `web/e2e/clock.ts` alone passes (spec FR-004, SC-004; plan decision 5)
- [ ] T007 [P] [US1] `.github/workflows/ci.yml` Init smoke: `test -f web/e2e/clock.ts` (spec FR-007; plan decision 6)

## Phase 4: User Story 2 – An invalid time fails loudly (P2)

**Independent test**: the rule test's invalid cases pass.

- [ ] T008 [US2] `stacks/react/template/e2e/state.ts`: `fixedTime(value)` – pattern, round-trip of the fields, the error naming `e2e/clock.ts` and the value; `FIXED_TIME = fixedTime(…)` (spec FR-003; plan decision 2)

## Phase 5: User Story 3 – The agent building a prototype sets the time (P3)

**Independent test**: the rule appears in `af-prototype` and the stack sections name the file.

- [ ] T009 [P] [US3] `skills/af-prototype/references/build.md`: the end-to-end row sets `e2e/clock.ts` after the last sample event (spec FR-007)
- [ ] T010 [P] [US3] `stacks/react/sections/tech.md` and `stacks/react/sections/structure.md`: name `e2e/clock.ts` (spec FR-007)

## Phase 6: Polish

- [ ] T011 [P] Core `docs/tech.md`, `docs/structure.md`, `docs/runbooks/visual-baselines.md`: the time comes from `web/e2e/clock.ts` (spec FR-007; plan decision 7)
- [ ] T012 Template: `npm run lint`, `npm run typecheck`, `npm test` in `stacks/react/template` (spec FR-006: no lint change needed)
- [ ] T013 Core checks: `check_doc_ids.py`, `factory_sync.py --check`, `check_sources.py`, the script and generator unit tests
- [ ] T014 Template smoke locally (factory init + `stack_smoke.py --stack react`), no baseline changed; in the scratch product another `clock.ts` time passes `e2e/check-state.spec.ts`, an invalid one stops the run (spec SC-002, SC-003)

## Dependencies

- T002 before T003–T008 (red first). T003 before T004; T004 before T005 and T008.
- US1 is the MVP; US2 extends `state.ts` after US1; US3 and Polish are independent of US2.

## Parallel examples

- After T004: T005, T006, T007, T009, T010 and T011 touch different files.
