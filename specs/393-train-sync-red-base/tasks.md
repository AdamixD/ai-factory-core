# Tasks: The merge train takes the sync that fixes a red develop

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [x] T001 `scripts/tests/test_merge_pr_sync_red_base.sh`; record that it fails on `develop` (red; spec FR-004, SC-001)
- [x] T002 `scripts/merge-pr.sh`: `sync_exemption_of`, step 2 for a failed base, step 4 under the exemption, the dry run (spec FR-001 to FR-003)
- [x] T003 `scripts/tests/test_process_rules.py`: the train's `SYNC_BRANCH_RE` (spec FR-004); CI step in `.github/workflows/ci.yml`
- [x] T004 `docs/tech.md`, `docs/runbooks/product-sync.md`, ADR-0077 and the index (spec FR-005)
- [x] T005 The checks of `AGENTS.md`, ShellCheck and the merge train tests (spec SC-002)
- [ ] T006 The review round (`af-code-review`)
- [x] T007 Review round 1: a head that moves to a non-exempt commit, the Core sync refusal's reason and a base pending past the timeout are tested; `docs/runbooks/merge-train.md` names the exception; the header's step 4; one cleanup in `sync_exemption_of` (R1-1 to R1-6)
- [x] T008 ADR-0077 accepted by the maintainer: status, decision date, index row
