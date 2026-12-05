# Tasks: User-visible defects at least P1, and narrow review rounds after the third

**Input**: [spec.md](spec.md), [plan.md](plan.md)

## Phase 1: Setup

- [x] T001 Confirm the baseline: `python3 -m unittest discover -s scripts/tests -p 'test_*review*.py'` passes before any change (plan decision 9)

## Phase 2: Foundational

- [x] T002 `scripts/tests/test_check_review_record.py` and `scripts/tests/test_review_summary.py`: the cases of plan decision 3; run them and see the new ones fail (spec FR-005, FR-006, SC-001)
- [x] T003 `scripts/ci/check_review_record.py`: `Scope: narrow`, the escalation of rounds 4–5 and after 5, `bug:` (P1 only, issue and words, resolves a blocked last round), P2/P3 statuses after round 3, the lean path (spec FR-005; plan decision 1)
- [x] T004 `scripts/ci/review_summary.py`: the scope and the bugs in the comment (spec FR-006; plan decision 2)

## Phase 3: User Story 1 – A defect the user sees blocks its pull request (P1) 🎯 MVP

**Independent test**: evals `en-pilot-defects` and `en-planned-gap` pass.

- [x] T005 [US1] `skills/af-code-review/SKILL.md` severity (the user-visible defect and the planned gap), `references/axis-ui.md` steps 5–6, `agents/af-reviewer.md` (spec FR-001, FR-002; plan decision 4)
- [x] T006 [P] [US1] `skills/af-code-review/evals/fixture.py` state `ui-pilot`; `evals.json` evals `en-pilot-defects` and `en-planned-gap` (spec FR-009; plan decision 8)

## Phase 4: User Story 2 – A P1 may move to a Bug only on the maintainer's words (P1)

**Independent test**: the `bug:` tests pass; evals `pl-bug-question` and `en-bug-not-a-bug` pass.

- [x] T007 [US2] `skills/af-code-review/SKILL.md` status `bug:` and "Overrides and bugs"; `references/review-record.md` (spec FR-003; plan decision 4)
- [x] T008 [US2] `skills/af-pr/SKILL.md` step 5: the `bug:` check and the three ways for an open P1 (spec FR-007; plan decision 5)
- [x] T009 [P] [US2] fixture state `bug-task`; eval `pl-bug-question` (`af-code-review`) and `en-bug-not-a-bug` (`af-pr`) (spec FR-009; plan decision 8)

## Phase 5: User Story 3 – A long review ends by rule (P1)

**Independent test**: the round tests pass; eval `en-narrow-round` passes.

- [x] T010 [US3] `skills/af-code-review/SKILL.md` "Rounds", steps 1 and 5–8; `references/review-record.md`; `af-pr` step 5 deferral after round 3 (spec FR-004, FR-007; plan decisions 4–5)
- [x] T011 [P] [US3] fixture states `round4` and `round4-remarks`; evals `en-narrow-round` (`af-code-review`) and `en-defer-narrow-remarks` (`af-pr`) (spec FR-009; plan decision 8)

## Phase 6: Requirements and docs

- [x] T012 `af-requirements`: CR-004 in `docs/requirements/changes.md`, FR-30 in `docs/requirements/requirements.md` (spec FR-008; plan decision 6)
- [x] T013 [P] `docs/tech.md`, `AGENTS.md`, `docs/GLOSSARY.md` (spec FR-008; plan decision 7)

## Phase 7: Polish

- [x] T014 `uv run generator/factory_sync.py` (generated skills and agent), then the checks: script and generator tests, `factory_sync --check`, `check_doc_ids`, `check_sources` (plan decision 9)
- [x] T015 Build each new fixture state; capture the `ui-pilot` screenshots once and see the clipped button (plan risks)
- [ ] T016 Run the six evals in fresh fixture products by subagents and grade them; record the results in `specs/170-defects-p1-narrow-rounds/evals-results.md` (spec FR-009, SC-002, SC-003)

## Dependencies

- T002 before T003 and T004 (red first). T005, T007, T010 before the evals that test them (T016).
- T006, T009, T011 touch the same fixture file: one after another.

## Parallel examples

- After T004: T005–T008 and T012–T013 touch different files.
