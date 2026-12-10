# Tasks: Task tickets wait for deployment

**Input**: Design documents from `specs/491-task-tickets-wait-for-deployment/` (spec.md, plan.md)

**Tests**: the spec asks for them (SC-002, SC-003): the cases of User Stories 1–4 on the fake
Jira and fake GitHub.

## Phase 1: Setup

- [x] T001 Take T-72 and ADR-0094 from `python3 scripts/next_id.py`; ADR-0094 `proposed` with its index row and the "Refined by" cell of ADR-0081 in `docs/adr/README.md`; roadmap row T-72 in `docs/roadmap.md`

## Phase 2: Foundational

- [x] T002 Extract "Done with code" of `of_issue()` into `shipped(number)` in `scripts/tracker_sync.py` (`compute()`), behaviour of `of_issue()` unchanged

## Phase 3: User Story 1 – A Task with merged work waits for the release (P1)

- [x] T003 [US1] Test in `scripts/tests/test_tracker_sync_projection.py`: a `T-` row `done` with its last merged pull request only on `develop` → Ready for Deployment; after the release → Done with the fixVersion; with its issue open → the same
- [x] T004 [US1] Test: a `T-` row `done` with a merged pull request before the first tag → Done
- [x] T005 [US1] In `compute()`, a `T-` row `done` uses `shipped(row.issue)` when it gives a result

## Phase 4: User Story 2 – A Task without code stays Done at once (P1)

- [x] T006 [US2] Test: a `T-` row `done` without a merged pull request (none, or one into another base) → Done, "roadmap row done"; a `T-` row `done` without an issue → Done

## Phase 5: User Story 3 – An Epic waits for its items (P2)

- [x] T007 [US3] Test: an `E` row `done` with an item in Ready for Deployment → Ready for Deployment; after the release → Done; replaces `test_e_row_done_is_done_whatever_its_issue`
- [x] T008 [US3] In the Epic pass of `compute()`, an `E` row `done` with an item computed Ready for Deployment → Ready for Deployment

## Phase 6: User Story 4 – Tickets already Done stay Done (P2)

- [x] T009 [US4] Test: a Task ticket registered Done stays Done when the new rule computes Ready for Deployment, and gets its fixVersion after the release

## Phase 7: Polish & cross-cutting

- [x] T010 [P] Update "Projection: what it computes" in `docs/tech.md` (ADR-0094)
- [x] T011 [P] Update the states in `docs/runbooks/jira-overlay.md`, with the transitional note for tickets set Done before the update
- [x] T012 Roadmap row T-72 `done` in `docs/roadmap.md` (the pull request closes #491)
- [x] T013 Check SC-001 against core without Jira: `read_repository()` of `scripts/tracker_sync.py` with `dry_run=True` and `GH_TOKEN` from `gh auth token` (GitHub and git read only), printing each Ref's computed state. Result on 2026-12-10 at `develop` `84d9a2f3`: T-56, T-57, T-59 and T-65 → Ready for Deployment (the old rule gave Done); T-62, the v0.3.5 release Task after a hotfix, → Ready for Deployment (the Clarification on ADR-0085); E1–E4 → Done
- [x] T014 Run the checks of `AGENTS.md` that the change touches (unit tests, doc IDs, roadmap, sources, spec artefacts, commits, breaking, `factory_sync.py --check`): 1302 unit tests OK (27 skipped) on 2026-12-10

## Dependencies

T001 first. T002 before T005 and T008. Tests before their implementation (T003, T004 before T005;
T007 before T008). T010–T013 after T008. T014 last.

## Parallel example

T010 and T011 touch different files and can be done together after T008.

## Implementation strategy

User Stories 1 and 2 are the minimum (the defect the dry-run showed); User Story 3 lands in the
same pull request so the release's Epic does not run ahead of its items; User Story 4 is a test
of behaviour that already exists.
