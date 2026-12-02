# Tasks: Review rounds on the delta, deferred findings, a strict review gate and a review comment

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [x] T001 [US1] Strict gate in `scripts/ci/check_review_record.py`: rounds, lines, verdict, statuses, `fixed in` by git, carried, last round, axes by file classes (FR-001)
- [x] T002 [US1] Tests per rule in `scripts/tests/test_check_review_record.py`, including the record of spec 061 (#74) (SC-001)
- [x] T003 [US2] Lean path: the `Review:` line from `PR_BODY`, with tests (FR-001)
- [x] T004 [US4] `scripts/ci/review_summary.py` and `scripts/tests/test_review_summary.py`: deterministic, never "approved" (FR-005)
- [x] T005 [US2, US4] `.github/workflows/review.yml` and `stacks/common/managed/review.yml`; job removed from both `ci.yml`; managed list; Init smoke checks the product's gate and comment (FR-005)
- [x] T006 [US3] `af-code-review` (rounds, delta, previous findings, new lines), `references/review-record.md`, `agents/af-reviewer.md`, `af-pr` (deferral, lean line); `factory sync` (FR-002, FR-003, FR-004)
- [x] T007 [US3] Fixture states `delta`, `round3`, `remarks`; evals `en-delta-round`, `pl-delta-round`, `en-round-limit`, `en-defer-remarks`, `en-lean-review-line`
- [x] T008 `docs/tech.md`, `docs/structure.md`, product template `AGENTS.md` and `docs/tech.md`; FR-25 and CR-001 (FR-006)
- [x] T009 Run the new evals; results in `evals-results.md`
- [ ] T010 Every check in `AGENTS.md`; review with `af-code-review` in the new format (SC-002); `af-pr`; the comment appears and is edited on a second run (SC-003)
