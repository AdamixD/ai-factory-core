# Tasks: The secret scan passes the file digests of the sync manifest

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [x] T001 `.gitleaks.toml` and its managed entry in `stacks/common/stack.yaml` (spec FR-001, FR-002)
- [x] T002 `--config` and the missing-file error in `scripts/ci/scan_secrets.sh`; `scripts/tests/test_scan_secrets.sh` (spec FR-003, SC-001)
- [x] T003 `scripts/tests/test_gitleaks_config.sh`; CI `Secrets` self-test with the configuration, which also runs the test; `Init smoke` checks the file (spec FR-004, SC-001, SC-002)
- [x] T004 `docs/tech.md`, `docs/structure.md`, `AGENTS.md`, ADR-0067 and its index row (spec FR-005)
