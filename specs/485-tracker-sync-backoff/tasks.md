# Tasks: tracker-sync backoff and diagnostics

**Input**: Design documents from `specs/485-tracker-sync-backoff/` (spec.md, plan.md)
**Tests**: `scripts/tests/test_tracker_sync.py` against the fake Jira, written first.

## Format: `[ID] [P?] [Story] Description`

## Phase 1: User Story 1 – A short incident does not fail the run (P1)

- [X] T001 [US1] Tests of the waits, the cap, `Retry-After` and a 30 s outage in `scripts/tests/test_tracker_sync.py`
- [X] T002 [US1] 6 attempts with jittered, capped waits in `scripts/tracker_sync.py`

## Phase 2: User Story 2 – A failure names its cause (P1)

- [X] T003 [US2] Tests of the final message, a refusal that ends the run and no credential in output, in `scripts/tests/test_tracker_sync.py`
- [X] T004 [US2] The diagnostic suffix in `scripts/tracker_sync.py`

## Phase 3: Polish

- [X] T005 [P] The retry sentence of "Bot `tracker-sync`" in `docs/tech.md`
- [X] T006 Run the local checks and record the results in plan.md "Validation"

## Dependencies

T001 before T002; T003 before T004; T006 last.
