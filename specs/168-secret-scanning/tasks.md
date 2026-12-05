# Tasks: Secret scanning check for GR-SEC-001 and GR-SEC-002

**Input**: [spec.md](spec.md), [plan.md](plan.md)

## Phase 1: Setup

- [x] T001 Confirm the baseline: the script tests pass on the branch before any change; a full gitleaks 8.30.1 scan of the branch finds nothing (plan Technical Context)

## Phase 2: Foundational

- [x] T002 Write `scripts/tests/test_check_env_files.py` and see it fail (no script) (spec FR-005; plan decision 2)

## Phase 3: User Story 2 – A tracked `.env` file stops the pull request (P1)

**Independent test**: the script tests pass.

- [x] T003 [US2] `scripts/ci/check_env_files.py`: the three conditions of FR-004 and the output format (spec FR-004; plan decision 1)
- [x] T004 [P] [US2] `.gitignore` of core and `stacks/common/template/.gitignore`: ignore `.env`, `.env.*`, keep `.env.example` (spec FR-008; plan decision 5)

## Phase 4: User Story 1 – A committed secret stops the pull request (P1)

**Independent test**: the job's bash run locally finds nothing on the branch and finds the assembled key in the self-test repository without printing it.

- [x] T005 [US1] `.github/workflows/ci.yml`: job `Secrets` – install with checksum, scan of the event's range through `scripts/ci/scan_secrets.sh` (tested by `scripts/tests/test_scan_secrets.sh`, review R1-1), self-test, the `.env` check (spec FR-001, FR-002, FR-003, FR-006; plan decision 3)

## Phase 5: User Story 3 – A new product is protected from its first commit (P2)

**Independent test**: Init smoke's new lines pass in a product made by `factory init`.

- [x] T006 [US3] `stacks/common/managed/ci.yml` job `Secrets` (no self-test), `stacks/common/stack.yaml` managed entry and `scripts/tests/test_secrets_job.py` (the two jobs stay equal) (spec FR-007; plan decision 4)
- [x] T007 [US3] `.github/workflows/ci.yml` Init smoke: the job and the script in the product (spec FR-009; plan decision 6)
- [x] T008 [P] [US3] `stacks/common/template/docs/runbooks/bootstrap.md`: the secret scanning step (spec FR-010; plan decision 7)

## Phase 6: Polish

- [x] T009 [P] ADR-0057 (`proposed`) and its index row (spec FR-011; plan decision 8)
- [x] T010 [P] `docs/tech.md`, `docs/structure.md`, `AGENTS.md`, `stacks/common/template/AGENTS.md`, `stacks/common/template/docs/tech.md` (spec FR-011; plan decision 9)
- [x] T011 Every check of `AGENTS.md`; local run of the job's bash; a `factory init` product passes `check_env_files.py` (plan decision 10; spec SC-001–SC-004)
  - 2026-12-05: every check of `AGENTS.md` passes (script tests 360 + 4, generator tests 154, shell tests, `factory sync --check`, drift `--offline`); ShellCheck runs in CI only (not installed locally).
  - The job's scan step, run locally with the darwin build of gitleaks 8.30.1: the pull request range of this branch, a push range, a new branch and a manual run (whole history, 479 commits) find nothing; an unknown `before` falls back to the whole history.
  - Manual check of AC US1/1 and US1/2: a key added in one commit and removed in the next is found in the range `base..HEAD` (exit 1, rule `aws-access-token`, file and commit printed), and the key is not in the output. The self-test step passes locally.
  - A product made by `factory init --skip-speckit` has the job and the managed script, passes `check_env_files.py`, and ignores `.env` and `web/.env.local` but not `api/.env.example`.
  - SC-003 (under one minute) is read from the job's duration in the pull request's CI.
