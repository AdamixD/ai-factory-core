# Tasks: tracker-sync resolves the tickets it moves to Done

**Input**: Design documents from `specs/493-done-resolution/` (spec.md, plan.md)
**Tests**: against `scripts/tests/fake_jira.py`, written first and seen red.

## Format: `[ID] [P?] [Story] Description`

## Phase 1: Setup

- [ ] T001 The fake Jira's JQL (issue type, status not equal, resolution empty or not, ORDER BY) and `seed()` in `scripts/tests/fake_jira.py`

## Phase 2: User Story 1 – bootstrap stops before the first write (P1)

- [ ] T002 [US1] Regression tests `DoneResolution` in `scripts/tests/test_tracker_sync.py`; record that they fail
- [ ] T003 [US1] The check "Resolution on Done" in `scripts/tracker_sync.py`

## Phase 3: User Story 2 – every Done move is resolved or explained (P1)

- [ ] T004 [US2] Regression tests `DoneWithoutResolution` in `scripts/tests/test_tracker_sync_projection.py`; record that they fail
- [ ] T005 [US2] The read-back, comment and alarm in `_move` of `scripts/tracker_sync.py`

## Phase 4: Polish

- [ ] T006 [P] "Bot `tracker-sync`" in `docs/tech.md`
- [ ] T007 [P] `docs/runbooks/jira-overlay.md`: step 2, section 4, the alarm row, the correction of tickets in Done, the trial's finding
- [ ] T008 Run the local checks and record the results in plan.md "Validation"

## Dependencies

T001 before T002 and T004; T002 before T003; T004 before T005; T008 last.
