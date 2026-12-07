# Tasks: One source of process rules, hotfix through the merge train, sync branch name

**Input**: [spec.md](spec.md), [plan.md](plan.md)

Tests first in each phase: write them, see them fail, then implement. Skills are edited in
`skills/` and regenerated with `uv run generator/factory_sync.py`; never edit `.claude/` by hand.

## Phase 1: Setup

- [x] T001 Spec, plan, tasks and ADR-0065 in `specs/203-process-rules/` and `docs/adr/` (spec Clarifications; plan D7)

## Phase 2: Foundational – the module (blocks every story)

- [x] T002 Tests first: `scripts/tests/test_process_rules.py` – `BRANCH` accepts `chore/204-release-v0.2.0`, `sync/57-core-v0.2.0`, rejects padded issues, upper case, unknown types; `parse_branch`; `branch_base`; `SYNC_BRANCH`; `new_spec_dirs` (new, existing, `specs/x` without a file); `skip_reason` (target `main`, exempt sync, none, no `sync_exemption` importable) (spec FR-001; plan D1)
- [x] T003 `scripts/ci/process_rules.py` per plan D1 (spec FR-001)

## Phase 3: User Story 1 – one source of process rules (P1)

**Goal**: every consumer imports the module; the three standalone copies are pinned by tests.
**Independent test**: existing check and router tests pass unchanged; the drift tests of T004 fail on a changed copy.

- [x] T004 [US1] Tests first in `scripts/tests/test_process_rules.py`: `sync_exemption.SYNC_BRANCH` equals the module's; `check_catalogue_changes` `RELEASE_HEAD`/`SYNC_TARGET` and its skip on a (target, head) table agree with the module; `create-feature-branch.sh` `TYPES` equals `CREATED_TYPES` and its hotfix base equals `branch_base("hotfix")` (spec FR-003, FR-004; plan D1, D2)
- [x] T005 [US1] Tests first: `scripts/tests/test_factory_status.py` – `chore/204-release-v0.2.0` is a work branch of type `chore`, issue 204; `sync/57-core-v0.2.0` type `sync` (spec US1 scenarios 1–2)
- [x] T006 [P] [US1] `scripts/ci/check_commits.py`: branch rules from the module; docstring names the sync form (plan D2, D8)
- [x] T007 [P] [US1] `scripts/ci/check_spec_artifacts.py` and `scripts/ci/check_review_record.py`: `INTEGRATION`, `skip_reason`, `new_spec_dirs` from the module; output unchanged; `scripts/ci/review_summary.py` takes the target and the skip from the module instead of `record.CHECKED_TARGET` and its own `sync_exemption` import (plan D1, D2)
- [x] T008 [US1] `scripts/factory_status.py`: `BRANCH`, `ALLOWED_TYPES`, `branch_base` from the module; no `sync_exemption` import (plan D2)
- [x] T009 [P] [US1] Docstrings of `scripts/ci/check_catalogue_changes.py` and `scripts/ci/sync_exemption.py` name why each stays standalone; comment in `speckit/extensions/ai-factory/scripts/bash/create-feature-branch.sh` names the module; reinstall `.specify/extensions/ai-factory/` (plan D1, D2)
- [x] T010 [US1] Product CI: `stacks/common/managed/ci.yml` (`Spec artefacts`) and `stacks/common/managed/review.yml` (`Review record`, `Review summary`) copy `scripts/ci/process_rules.py` next to the copied check; `stacks/common/stack.yaml` manages `process_rules.py` (plan D1)

## Phase 4: User Story 2 – CI refuses an issue of the wrong type (P1)

**Goal**: a CI check with the router's table.
**Independent test**: `scripts/tests/test_check_issue_type.py` with a fake `gh`.

- [x] T011 [US2] Tests first: `scripts/tests/test_check_issue_type.py` – Bug on `fix/` passes, User Story on `fix/` fails naming issue, type and allowed types; untyped passes; `gh` error, timeout and bad output fail; head `develop` and an invalid name are not applicable; usage error exits 2 (spec US2, FR-005; plan D3)
- [x] T012 [US2] `scripts/ci/check_issue_type.py` per plan D3
- [x] T013 [US2] Job `Issue type` in `.github/workflows/ci.yml` and `stacks/common/managed/ci.yml` (`issues: read`, inputs through `env`); `stacks/common/stack.yaml` manages the script (spec FR-005; plan D3)

## Phase 5: User Story 3 – a hotfix reaches `main` through the train (P1)

**Goal**: two branches per hotfix (`hotfix/` into `main`, `fix/` into `develop` first), `merge-pr.sh --hotfix`, the router's `hotfix-develop` and `hotfix-main` steps and the skills that lead there.
**Independent test**: `scripts/tests/test_merge_pr_hotfix.sh`; router and review-record tests.

- [x] T014 [US3] Tests first: `scripts/tests/test_merge_pr_hotfix.sh` with a fake `gh` and a local clone – a merged pull request `fix/<N>-…` → `develop` (another head of the same issue N also counts) and a clean head merges with squash; no merged develop pull request for N (none, open, closed, another issue), wrong head, wrong base, wrong title or issue, a head that contains a develop-only commit refuse (exit 1); `--release --hotfix` is a usage error; a pull request into `main` without an option names both; `test_merge_pr_body.sh` and `test_merge_pr_core_sync.sh` still pass (spec US3 scenarios 1–5, FR-006; plan D5)
- [x] T015 [US3] `scripts/merge-pr.sh` `--hotfix` per plan D5; usage text; CI `Shell scripts` runs the new test in `.github/workflows/ci.yml`
- [x] T016 [US3] Tests first: `scripts/tests/test_factory_status.py` – `branch.target` for each type; a reviewed hotfix without a merged develop pull request for N → target `develop`, step `hotfix-develop` naming `fix/<N>-<slug>` and the merge of `develop`; with one (fake `gh`) → target `main`, step `hotfix-main`; offline → `develop`; after the merge into `main` → `done`; a `fix/<N>-<slug>` branch made from a reviewed hotfix plus a merge of `develop` has `covers_head` true; `scripts/tests/test_check_review_record.py` passes the same `fix/` branch without a new round (spec US3 scenarios 6–8, FR-007; plan D4)
- [x] T017 [US3] `scripts/factory_status.py`: `branch.target` (the merged develop pull request of issue N, the train's rule), `pull_request.base`, steps `hotfix-develop` and `hotfix-main` (plan D4)
- [x] T018 [US3] `skills/af-factory/references/status.md` (`target`, the two steps) and `references/paths.md` (row hotfix: the two branches, `develop` first, then `--hotfix`); `skills/af-pr/SKILL.md` (base from `factory_status --json`; on a hotfix: create `fix/<N>-<slug>` = hotfix plus a merge of `develop` for the pull request into `develop` with `Closes #N`, then the hotfix branch's pull request into `main` with `Refs #N`; titles `fix: #N …`; the hotfix branch never takes `develop`); `skills/af-code-review/SKILL.md` (base: the pull request's, else `branch.base`); `skills/af-merge/SKILL.md` (`--hotfix`); `skills/af-triage/SKILL.md`, `references/defect-spec.md`, `evals/evals.json` (two branches, two pull requests, `develop` first); regenerate `.claude/` (spec FR-008; plan D4, D5, D8)
- [x] T019 [US3] `.specify/memory/constitution.md` "Branching and Delivery" sentence, PATCH bump and Sync Impact Report (plan D8)

## Phase 6: User Story 4 – one sync branch name (P2)

**Goal**: `sync/<N>-core-vX.Y.Z` wherever the name appears.
**Independent test**: `git grep 'sync/core-'` finds only accepted ADRs and specs.

- [x] T020 [P] [US4] `scripts/tests/test_check_catalogue_changes.py` non-exempt sync head of the decided form; `scripts/tests/test_check_commits.sh` accepts `sync/57-core-v0.2.0` (spec FR-009; plan D8)
- [x] T021 [P] [US4] `docs/GLOSSARY.md` row "sync pull request"; `policies/git/POLICY.md` GR-GIT-003 sentence; regenerate `.claude/rules/af-git.md` (spec FR-009; plan D8)

## Phase 7: User Story 5 – the review comment of a pull request into `main` (P2)

**Goal**: a hotfix line; the release line unchanged.
**Independent test**: `scripts/tests/test_review_summary.py`.

- [x] T022 [US5] Tests first: `scripts/tests/test_review_summary.py` – `--target-branch main --head-branch hotfix/9-crash` gives the hotfix line without a gate line; head `develop` gives today's release text byte for byte (spec US5, FR-010; plan D6)
- [x] T023 [US5] `scripts/ci/review_summary.py` `HOTFIX_LINE` and docstring; `.github/workflows/review.yml` passes `--head-branch` (plan D6)

## Phase 8: Polish

- [x] T024 `docs/tech.md` (merge train `--hotfix`, Commit messages, Issue type, Spec artefacts, review comment) and `docs/structure.md` (new files) (constitution II; plan D8)
- [x] T025 Run every check and test: `python3 -m unittest discover -s scripts/tests`, the bash tests of CI `Shell scripts`, `python3 scripts/ci/check_doc_ids.py`, `python3 scripts/ci/check_spec_artifacts.py --base origin/develop`, `uv run generator/factory_sync.py --check`, Spec Kit drift; `uv run --with pytest pytest generator/tests -q` reported, not fixed (plan Risks)
- [x] T026 Review round 1 fixes: one helper `process_rules.develop_pull_request` with its CLI `develop-pr` for `scripts/merge-pr.sh --hotfix` and the router (R1-4), the open develop pull request in `hotfix-develop` (R1-2), the `gh` failure in the step (R1-8), `specKitPosition` for the hotfix steps in `dashboard/src/domain/dashboard.ts` (R1-1) (plan D1, D4, D5)

## Dependencies

- Phase 2 blocks all stories. US1 (Phase 3) before US2 and US3 (both import the module through
  their consumers). US2, US4 and US5 are independent of each other and of US3. T015 before
  T017 (the router names `--hotfix`); T017 before T018.

## Parallel opportunities

- US1: T006, T007, T009 touch different files.
- US4: T020 and T021.
- After Phase 3: US2, US4, US5 in parallel with US3.

## Implementation strategy

MVP: Phases 2–3 (the module and its consumers). Then US3 (the only route to production) and
US2, then US4, US5 and the polish. One pull request carries all phases.

## Not in this feature

- #203 Parts 2–5 (T-22 to T-25), bug #227, R8-1, the UI catalogue, `stacks/react/`, `web/`,
  `generator/`.
