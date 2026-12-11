---

description: "Tasks of #635: a release branch when main holds a hotfix that develop later extended"
---

# Tasks: A release branch when main holds a hotfix that develop later extended

**Input**: `specs/635-release-branch-after-hotfix/` (spec.md, plan.md; research, data model and
contracts are sections of plan.md)

**Tests**: requested (the coordinator's brief: "the runbook and the scripts updated, with tests";
spec SC-002, SC-003).

**Gate**: T003 and later edit `scripts/merge-pr.sh`, `scripts/release.py` and
`scripts/ci/check_base_is_current.py`, which the coordinator uses from `develop` for `v0.4.0`;
start them only after the coordinator confirms the release is published.

## Format: `[ID] [P?] [Story] Description`

## Phase 1: Setup

- [X] T001 Record the ADR and CR numbers allocated by the coordinator in `specs/635-release-branch-after-hotfix/spec.md` (Clarifications, FR-009) and in plan.md's Files table
- [X] T002 Confirm the gate: the coordinator reported PR #636 merged and `release.py publish` of `v0.4.0` done; rebase nothing (the branch starts at develop `7d9e4a47`), check `git fetch origin && git log -1 origin/develop`

## Phase 2: Foundational (blocking)

- [X] T003 Implement `provenance(develop, main)` in `scripts/ci/check_base_is_current.py`: L by the first-parent walk, `adds_nothing(L, develop)`, each later commit one parent with the hotfix subject, its twin in `L..develop` by plan.md's data model (Twin), patch-id equality per hotfix; returns ok, reason and lines (plan.md Data model: L, Hotfix, Twin, Proof)
- [X] T004 Write the provenance tests in `scripts/tests/test_check_base_is_current.py`: a scratch history with the v0.4.0 topology (release merge L, hotfix on main, twin on develop, later develop change of the same lines) holds; a hotfix without twin, a non-hotfix commit after L, no merge on main, a twin committed after the hotfix fail with the cause; `fix!:` twins and differing patches hold and report the difference

**Checkpoint**: the proof is tested on its own.

## Phase 3: User Story 1 - Release through the merge train (Priority: P1) MVP

**Goal**: refusal names the command; the command creates the branch; the train merges it; `publish` tags it.

**Independent Test**: the v0.4.0 topology in scratch repositories through refusal, `release-branch`, the train merge and `publish`.

- [X] T005 [US1] Add the release branch case to `check()` in `scripts/ci/check_base_is_current.py` (before the plain ancestry pass): base `main` and head matching `RELEASE_BRANCH` (a copy of `process_rules.RELEASE_BRANCH`, commented) passes only when the head contains `main` and `develop`, its tree is `develop`'s tree and the proof holds; `--develop REV` (default `origin/develop`, exit 2 when unresolvable for this case); messages per plan.md Contracts
- [X] T006 [US1] Change the `develop → main` refusal in `scripts/ci/check_base_is_current.py`: when the proof holds, name `scripts/release.py release-branch --issue <R> --version <X.Y.Z>` and `docs/runbooks/release.md`; otherwise the current back-merge message plus the proof's cause; never "Update branch"; update the module docstring
- [X] T007 [US1] Extend `scripts/tests/test_check_base_is_current.py`: develop refused with the command; the release branch passes; release branch stale after `develop` or `main` moved, with another tree, or without proof fails; the next release from `develop` after the branch release passes as usual; another head into `main` and every head into `develop` unchanged
- [X] T008 [US1] Add `release-branch` to `scripts/release.py` (parser, docstring, `release_branch()`): the refusals and the `git commit-tree` branch of plan.md Contracts, proof lines printed, next steps, nothing pushed; import the proof from `check_base_is_current`; the checklist of `.github/PULL_REQUEST_TEMPLATE/release.md` names head `develop` or the release branch (analyze C1)
- [X] T009 [US1] Extend `is_release_merge` in `scripts/release.py` to accept GitHub's default merge subject from head `chore/<R>-release-vX.Y.Z` of that version (merged into `main` at the commit, release title)
- [X] T010 [US1] Extend `scripts/tests/test_release.py`: `release-branch` creates the branch (two parents, develop's tree, subject `chore: #R merge main into the release vX.Y.Z`, nothing pushed) and refuses without the section or the prep commit, with an existing tag or branch, when the merge is clean, and without the proof; `publish` tags a release merge of the branch (train and GitHub subjects); `HOTFIX_SUBJECT` equals the check's hotfix pattern
- [X] T011 [US1] Accept the release branch head in `scripts/merge-pr.sh --release`: title `chore(release): #R vX.Y.Z` with the branch's R and version; per round fetch `main` and `develop` and run the check with `--head-ref` and `--develop`; never update; a moved `develop` after the head checks starts a new round; fill `<R>` and `<X.Y.Z>` in the develop refusal from the title; header comment and usage
- [X] T012 [US1] Extend `scripts/tests/test_merge_pr_release.sh`: the release branch merges with a merge commit at the checked head and no update; a title of another issue or version, a stale branch and a missing proof refuse and merge nothing; the develop head refusal names `release.py release-branch --issue 7 --version 1.2.0`

**Checkpoint**: US1 works end to end in tests.

## Phase 4: User Story 2 - CI checks the release branch like the train (Priority: P2)

**Goal**: CI `Base is current` gives the train's answer without a workflow change.

**Independent Test**: the check run as CI runs it (`--head HEAD`, no `--develop`, `origin/develop` present) on a correct and a wrong release branch.

- [X] T013 [US2] Add a test in `scripts/tests/test_check_base_is_current.py` that runs the check the way `.github/workflows/ci.yml` does (a clone with `origin/develop`, no `--develop`): a correct branch passes, a branch with another tree fails; confirm `.github/workflows/ci.yml` and `stacks/common/managed/ci.yml` need no change and update only their ADR comment if it names the release exception

## Phase 5: User Story 3 - Runbook and decision record (Priority: P2)

**Goal**: every refusal points at a runbook subsection; the ADR and the CR record the decision.

**Independent Test**: read §2 of the runbook against the refusal messages of T006 and T005.

- [X] T014 [P] [US3] Write the new ADR (proposed, MADR 4.0, refines ADR-0060, ADR-0066, ADR-0085) with `af-adr` in `docs/adr/` and its row in `docs/adr/README.md`
- [X] T015 [P] [US3] Add the CR (proposed) amending FR-32 with `af-requirements` in `docs/requirements/changes.md`, with FR-32's new wording in it; FR-32 in `docs/requirements/requirements.md` is amended in place on the CR's acceptance (review R1-3)
- [X] T016 [US3] Rewrite §2 "`main` ahead of `develop`" of `docs/runbooks/release.md`: the usual case, the back-merge (main adds content), and the new "Release branch" subsection with `release-branch`, push, pull request, closing the develop pull request, `af-merge --release`, `publish`, and its refusals
- [X] T017 [P] [US3] Update `docs/tech.md` (train row, `Base is current` row, rulesets row note) and `docs/runbooks/merge-train.md`
- [X] T018 [P] [US3] Update `skills/af-merge/SKILL.md` (a `--release` refusal that names `release-branch`) and run `uv run generator/factory_sync.py`

## Phase 6: Polish & Cross-Cutting

- [X] T019 Validate the quickstart of plan.md on the real history in a scratch clone (read-only)
- [ ] T020 Run every check of `AGENTS.md` ("Checks"), including `check_commits.py`, `check_spec_artifacts.py`, `check_doc_ids.py --base origin/develop`, `factory_sync.py --check`, `check_must_coverage.py --list`, the unit tests and the shell tests
- [ ] T021 Commit on `fix/635-release-branch-after-hotfix` (`fix: #635 …`, Co-Authored-By Claude), push nothing

## Dependencies & Execution Order

- T001–T002 before T003; T003 → T004 → T005–T007 (same file) → T008–T010 (release.py imports the check) → T011–T012.
- T013 after T005. T014–T018 after T001; T016 after T006 and T008 (it quotes their messages).
- T019–T021 last.

## Parallel Opportunities

- T014, T015, T017 and T018 touch different files and can run in parallel with T008–T012.

## Implementation Strategy

MVP is US1 (T003–T012): it removes the stop for the next release. US2 is one test on top; US3 is the
record and the runbook, required in the same pull request (constitution II).
