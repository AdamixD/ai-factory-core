# Tasks: Review rules

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [ ] T001 Check: resolved merges after the last reviewed SHA on the full and the lean path, with tests in `scripts/tests/test_check_review_record.py` (clean merge, conflict, edit in a merge, lean) (spec FR-002; plan 2, 4)
- [ ] T002 Check: `Kind:` line, review and technical counts, narrow and escalation rules by count, previous round not blocked, `base merge` delta without own commits; tests per rule (spec FR-003 to FR-007; plan 3)
- [ ] T003 Summary: the technical kind on the round line; test in `scripts/tests/test_review_summary.py` (spec FR-009; plan 5)
- [ ] T004 [P] `axis-spec.md` A-8 severities (spec FR-001; plan 1)
- [ ] T005 [P] `af-code-review` SKILL and `references/review-record.md`: technical rounds, merge resolution review, the question before a third technical round; `af-pr`: a resolved base merge needs a round; `factory sync` (spec FR-008; plan 6)
- [ ] T006 [P] ADR-0071 and its index row; FR-25 through `af-requirements`; `docs/tech.md`; `CHANGELOG.md` (spec FR-010; plan 7)
- [ ] T007 Evals: fixture states `scope-drift`, `ci-fix`; evals `en-scope-drift`, `en-technical-round`; run them, results in `evals-results.md` (spec US1, US3; plan 8)
- [ ] T008 Checks of `AGENTS.md` (doc IDs, sync, unit tests, spec artefacts, commits)
