# Tasks: `factory sync` v0 with exported policies (Claude target)

**Input**: `specs/025-factory-sync-v0/spec.md`, `plan.md`.

## Phase 1: Setup

- [x] T001 Create issue #25 and branch `chore/25-factory-sync-v0` (core extension script)
- [x] T002 Record the maintainer's decisions (spec, Clarifications)
- [ ] T003 Create `generator/factory_sync.py` with the PEP 723 header and the package skeleton `generator/factory/`

## Phase 2: Foundation – policy source (US3)

- [ ] T004 [P] [US3] Export `policies/{logging,errors,secrets,git}/POLICY.md` and `policies/logging/log-entry.schema.json` from the reviewed drafts; GR-GIT-001 in the NFR-07 format (FR-001, FR-002)
- [ ] T005 [US3] `generator/factory/policies.py`: parse and validate policies (FR-003) + `generator/tests/test_policies.py` with defect fixtures

## Phase 3: Generation (US1)

- [ ] T006 [US1] `generator/factory/profile.py`: profile and `stacks/<stack>/stack.yaml`, selection by scope (FR-005)
- [ ] T007 [US1] `generator/factory/skills.py`: discover `skills/af-*`, validate with skills-ref (FR-010)
- [ ] T008 [US1] `generator/factory/targets/`: target protocol and the Claude target (FR-004, FR-006, FR-009) + `test_claude.py`

## Phase 4: Check and CI (US2)

- [ ] T009 [US2] Sync and `--check` with orphan removal (FR-007, FR-008) + `test_sync.py` (idempotence, edited / missing / orphaned files, nothing outside owned paths)
- [ ] T010 [US2] Run sync in core; commit `.claude/rules/af-git.md`, `.claude/rules/af-secrets.md`, `CLAUDE.md` (SC-001, SC-003)
- [ ] T011 [US2] CI job `Generated files` in `.github/workflows/ci.yml`; remove `scripts/ci/check_skill_copies.py` and the `Skill copies` job

## Phase 5: Documentation

- [ ] T012 [P] ADR-0020 (proposed) and its index row (FR-011)
- [ ] T013 [P] Update `docs/structure.md`, `docs/tech.md`, `AGENTS.md` (Checks, header), FR-03 note in the requirements register (FR-011)
- [ ] T014 Run every check from `AGENTS.md`; run `/speckit-analyze`-style consistency review of spec, plan and tasks
- [ ] T015 Open the pull request and merge through the merge train after the maintainer's yes
