# Tasks: Spec artefacts check

**Input**: `specs/023-spec-artifacts-check/` (spec, plan, research, contracts/check-cli.md).

## Phase 1: Setup

- [x] T001 Create issue #23 and branch `chore/23-spec-artifacts-check` (core extension script); feature grilling and clarify (spec, Clarifications)

## Phase 2: User stories 1–4 (P1, P2) – the check

- [x] T002 [US1] [US2] [US3] [US4] Write the test scripts/tests/test_check_spec_artifacts.sh: one throwaway repository per scenario of the spec (behaviour change without specs, incomplete specs, complete specs, two new directories, docs only, edit of an existing spec directory, rename out of docs/, a `docs-old/` prefix, target main, sync/ head, file directly in specs/, usage error); it fails before T003
- [x] T003 [US1] [US2] [US3] [US4] Write scripts/ci/check_spec_artifacts.py per contracts/check-cli.md and research R1–R4 until T002 passes
- [x] T004 Add the `Spec artefacts` job (pull requests, head checkout, full history) and the test step in `Shell scripts` to .github/workflows/ci.yml
- [x] T005 Validate history (research R5, SC-003): PR #22 lean (exit 0), PR #18 missing plan.md (exit 1)

## Phase 3: Process and documentation

- [x] T006 [P] Amend constitution I with the lean exception; version 1.1.0, Sync Impact Report, Last Amended (.specify/memory/constitution.md)
- [x] T007 [P] Add .github/pull_request_template.md with the lean record sections (what and why, IDs, decisions, how checked) and a line for the full path
- [x] T008 [P] Append NFR-08 to docs/requirements/requirements.md (status implemented, source ADR-0019)
- [x] T009 [P] Update docs/tech.md (section "Lean and full path (NFR-08)", local setup command), docs/structure.md (ci.yml jobs, PR template); docs/roadmap.md waits for the last F1.4 pull request (no `merge=union`, F1.5 appends in parallel)

- [x] T012 Add the lean rule, the new check and its test to AGENTS.md (hand-written until F2.3, decision in F1.5)

## Phase 4: Polish

- [x] T010 Run every check of AGENTS.md "Checks" plus the new test and check; ShellCheck on the new test (not installed locally; runs in CI `Shell scripts`)
- [ ] T011 Commit locally; open the pull request and merge through the merge train only after the maintainer's yes

## Dependencies

T002 → T003 → T004, T005. T006–T009 are independent of T002–T005. T010 after all, T011 last.
