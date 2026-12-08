# Tasks: Review rules

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [x] T001 Check: resolved merges after the last reviewed SHA on the full and the lean path, with tests in `scripts/tests/test_check_review_record.py` (clean merge, conflict, edit in a merge, lean) (spec FR-002; plan 2, 4)
- [x] T002 Check: `Kind:` line, review and technical counts, narrow and escalation rules by count, previous round not blocked, `base merge` delta without own commits; tests per rule (spec FR-003 to FR-007; plan 3)
- [x] T003 Summary: the technical kind on the round line; test in `scripts/tests/test_review_summary.py` (spec FR-009; plan 5)
- [x] T004 [P] `axis-spec.md` A-8 severities (spec FR-001; plan 1)
- [x] T005 [P] `af-code-review` SKILL and `references/review-record.md`: technical rounds, merge resolution review, the question before a third technical round; `af-pr`: a resolved base merge needs a round; `factory sync` (spec FR-008; plan 6)
- [x] T006 [P] ADR-0071 and its index row; CR-010 and FR-43 through `af-requirements`; `docs/tech.md` (spec FR-010; plan 7)
- [x] T009 Router: `covers_head` false after a resolved merge, test in `scripts/tests/test_factory_status.py`; `skills/af-factory/references/status.md`, GLOSSARY (spec SC-003; plan 8)
- [x] T007 Evals: fixture states `scope-drift`, `ci-fix`; evals `en-scope-drift`, `en-technical-round`; run them, results in `evals-results.md` (spec US1, US3; plan 9)
- [ ] T008 Checks of `AGENTS.md` (doc IDs, sync, unit tests, spec artefacts, commits)
