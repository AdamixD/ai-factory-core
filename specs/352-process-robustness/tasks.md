# Tasks: Process robustness

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [x] T001 Helper in `scripts/ci/process_rules.py` (`QuotedPath`, `git_text`, `plain_path`, `git_paths`, `git_status_paths`; `existing_spec_dirs` uses it) with tests in `scripts/tests/test_process_rules.py`: a non-ASCII name, a quoted name, an empty diff, a C locale (spec FR-001, US1, US2; plan 1)
- [x] T002 Call sites: `factory_status.py`, `check_spec_artifacts.py`, `ci_scope.py`, `check_review_record.py` (not the FR-30 citation lines), `review_summary.py` (the `QuotedPath` message), `check_contract.py`, `factory_dashboard.py`, `next_id.py`; `update-pr-branch.sh` inline; one non-ASCII test per reader in its test file (spec FR-002, FR-004, US1; plan 2)
- [x] T003 Pins in `scripts/tests/test_process_rules.py`: the standalone copies (`check_catalogue_changes.py`, `sync_exemption.py`, `ci_scope.py`) keep the inline option; a source scan finds no unprotected path read in `scripts/` (spec FR-003, SC-002; plan 3)
- [x] T004 `core_commit()` with `-dirty` and one warning; tests in `generator/tests/test_init.py` (clean, modified, untracked, ignored-only, no git) and `factory_stack.py add` (spec FR-005, FR-006, US3; plan 4)
- [x] T005 Router: `profile.core_commit` from `.factory/factory.lock`, the `factory sync` step beside the next work for `-dirty`; tests in `scripts/tests/test_factory_status.py`; `skills/af-factory/references/status.md`; `factory sync` (spec FR-007; plan 5)
- [x] T006 [P] `docs/tech.md` (helper, `-dirty`); `docs/roadmap.md` row T-25 (spec FR-008; plan 6)
- [ ] T007 Checks of `AGENTS.md` (doc IDs, sync, unit tests, generator tests, update-branch test, spec artefacts, commits)
