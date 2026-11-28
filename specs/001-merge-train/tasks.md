# Tasks: Merge train and branch protection by convention

**Input**: `specs/001-merge-train/` (plan.md, spec.md, research.md, contracts/, quickstart.md)

**Tests**: shell test for the hook, dry run of the script on this pull request, a
stale pull request for `base-is-current`, CI on this pull request.

## Format: `[ID] [P?] [Story] Description`

## Phase 1: Setup

- [ ] T001 Ignore `.specify/feature.json` in `.gitignore` (R1)

## Phase 2: Foundational

- [ ] T002 [P] Create `scripts/hooks/pre-push` (blocks updates and deletions of `main`/`develop`) – blocks US5, used by every later push

## Phase 3: User Story 1+2 – Merge train and dry run (P1) 🎯 MVP

**Goal**: one safe merge path with a read-only preview.
**Independent Test**: `scripts/merge-pr.sh <this PR> --dry-run` reports every step and changes nothing.

- [ ] T003 [US1] Create `scripts/merge-pr.sh` per `contracts/merge-pr-cli.md` (validation, base green, rounds, confirmation, `--match-head-commit`)
- [ ] T004 [US2] Implement `--dry-run` in `scripts/merge-pr.sh` (read-only steps run, write steps printed)
- [ ] T005 [P] [US1] Create skill source `skills/af-merge/SKILL.md` (dry run first, maintainer confirmation in session, then `--yes`)
- [ ] T006 [US1] Copy it to `.claude/skills/af-merge/SKILL.md` and add `scripts/ci/check_skill_copies.py`

## Phase 4: User Story 3 – Release mode (P2)

- [ ] T007 [US3] `--release` in `scripts/merge-pr.sh`: only `develop → main`, merge commit; `develop → main` without it refused

## Phase 5: User Story 4 – Stale pull requests fail CI (P2)

- [ ] T008 [US4] Add job `base-is-current` to `.github/workflows/ci.yml` (checks the PR head, R2)

## Phase 6: User Story 5 – Local push blocks (P2)

- [ ] T009 [P] [US5] Create `scripts/tests/test_pre_push.sh` (throwaway bare remote: push to `develop`, `HEAD:main`, delete `develop` rejected; work branch accepted)
- [ ] T010 [P] [US5] Create `.claude/settings.json` with deny rules (R5)
- [ ] T011 [US5] Add CI jobs `Skill copies` and `Pre-push hook` to `.github/workflows/ci.yml`

## Phase 7: User Story 6 – CI after push (P3)

- [ ] T012 [US6] Record the diagnosis in `research.md` R6 and `docs/tech.md`; verify on this PR's runs

## Phase 8: Polish – docs in the same PR

- [ ] T013 [P] `AGENTS.md`: hooks setup, merge only through `af-merge` / `scripts/merge-pr.sh`
- [ ] T014 [P] `docs/tech.md`: merge train, hooks, protection by convention, CI-after-push finding
- [ ] T015 [P] `docs/structure.md`: `scripts/hooks`, `scripts/tests`, `skills/`, `.claude/settings.json`, `feature.json`
- [ ] T016 [P] `docs/requirements/requirements.md`: NFR-03, NFR-04
- [ ] T017 `docs/adr/ADR-0002-branch-protection-by-convention-and-merge-train.md` + index row in `docs/adr/README.md`
- [ ] T018 Run all checks locally (doc IDs, drift `--offline` and online, skill copies, hook test, `bash -n`, shellcheck if available); dry run on the PR after it is opened

## Dependencies

T001 → T002 → (T003 → T004 → T007) ∥ (T005 → T006) ∥ T008 ∥ (T009, T010) → T011 → T012 → T013–T017 → T018.

## Implementation Strategy

MVP is Phase 3 (the train with a dry run). Everything lands in one pull request,
because the decision is only useful once all local and CI parts exist together.
