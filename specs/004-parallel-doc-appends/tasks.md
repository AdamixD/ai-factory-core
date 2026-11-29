---

description: "Task list for F1.10 – parallel appends to shared registers"
---

# Tasks: Parallel pull requests that append to shared registers

**Input**: Design documents from `specs/004-parallel-doc-appends/`

**Prerequisites**: plan.md, spec.md, research.md, contracts/update-pr-branch-cli.md, quickstart.md

**Tests**: requested (ADR-0003 Confirmation): one offline test script.

**Organization**: grouped by user story; the PoC phase (US3) ran before planning and is recorded as done.

## Format: `[ID] [P?] [Story] Description`

## Phase 1: Setup

- [x] T001 Create issue #4, branch `chore/4-parallel-doc-appends` from `develop` and `specs/004-parallel-doc-appends/` (spec, checklist)

## Phase 2: User Story 3 – Know what GitHub actually does (P2, run first: it decides the design)

- [x] T002 [US3] Run the PoC with throwaway draft PRs `chore/4-poc-…` (#5–#10) and record evidence in specs/004-parallel-doc-appends/research.md (R1–R5)
- [x] T003 [US3] Close the PoC PRs with `--delete-branch`, delete the remaining PoC branches, confirm none remain (research.md Setup)
- [x] T004 [US3] Write docs/adr/ADR-0003-union-merge-for-shared-registers.md, ask the maintainer the decision questions and record the answers (research.md R6)

## Phase 3: User Story 1 – Parallel appends merge through the train (P1) 🎯 MVP

**Independent test**: `bash scripts/tests/test_update_branch.sh` (different IDs case) passes.

- [x] T005 [P] [US1] Add .gitattributes with `merge=union` for docs/requirements/requirements.md and docs/adr/README.md
- [x] T006 [US1] Implement scripts/update-pr-branch.sh per specs/004-parallel-doc-appends/contracts/update-pr-branch-cli.md
- [x] T007 [US1] Write scripts/tests/test_update_branch.sh: bare remote, different IDs update cleanly with base rows first, up-to-date head pushes nothing, conflict outside the two files exits 3 and leaves the remote head unchanged, caller's branch untouched, expected-SHA mismatch exits 1
- [x] T008 [US1] Change the update step of scripts/merge-pr.sh: into `develop` call scripts/update-pr-branch.sh with the base and head SHAs; `--release` keeps `gh pr update-branch`; dry-run names the method; header comment updated
- [x] T009 [US1] Run the test and ShellCheck in the `Shell scripts` job of .github/workflows/ci.yml

## Phase 4: User Story 2 – Duplicate IDs are caught (P1)

**Independent test**: the duplicate case of the test script fails `check_doc_ids.py` on the updated head.

- [x] T010 [US2] Add the duplicate-ID case (one requirement ID and one ADR number added twice; the test uses `NFR-90` and `ADR-9001`) to scripts/tests/test_update_branch.sh, asserting the update succeeds and scripts/ci/check_doc_ids.py exits 1 reporting both duplicates

## Phase 5: Polish & docs (FR-007, FR-008)

- [x] T011 [P] Add NFR-05 to docs/requirements/requirements.md (source ADR-0003, status implemented)
- [x] T012 [P] Add ADR-0003 to the index in docs/adr/README.md
- [x] T013 [P] ADR-0002 "More Information": PR #2 was merged through the merge train; F1.10 risk resolved by ADR-0003, in docs/adr/ADR-0002-branch-protection-by-convention-and-merge-train.md
- [x] T014 [P] Update docs/tech.md (merge train row, `.gitattributes`, no "Update branch") and docs/structure.md (new files)
- [x] T015 [P] Update skills/af-merge/SKILL.md and copy it to .claude/skills/af-merge/SKILL.md; add the "Update branch" rule to AGENTS.md
- [x] T016 Run all checks from AGENTS.md and the quickstart; commit

## Dependencies

T001 → T002–T004 → T005–T009 → T010 → T011–T016. T005 and T011–T015 touch different files and can run in parallel.

## Implementation Strategy

MVP is US1 (attribute + local update + train change). US2 needs no new code (the existing check), only test coverage. Docs land in the same pull request.
