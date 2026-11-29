---

description: "Task list for F1.3 – issue-numbered work branches and spec directories"
---

# Tasks: Work branches and spec directories named after the GitHub issue

**Input**: Design documents from `specs/012-branch-template/`

**Prerequisites**: plan.md, spec.md, research.md, contracts/create-feature-branch-cli.md

**Tests**: requested (ADR-0004 Confirmation): one offline test script; drift test online.

**Organization**: grouped by user story; the PoC ran before planning and is recorded as done.

## Format: `[ID] [P?] [Story] Description`

## Phase 1: Setup and PoC

- [x] T001 Create issue #12, branch `chore/12-branch-template` from `develop` (PoC script) and `specs/012-branch-template/` (spec, checklist)
- [x] T002 Read the pinned `git` extension and specify command; run the template experiments and the PoC extension in throwaway clones; record R1–R5 in specs/012-branch-template/research.md
- [x] T003 Write docs/adr/ADR-0004-issue-numbered-branches-via-core-extension.md, ask the maintainer the decision questions and record the answers (research.md R6)

## Phase 2: User Story 1 – Start a feature from an issue (P1) 🎯 MVP

**Independent test**: `bash scripts/tests/test_create_feature_branch.sh` (naming and base cases) passes.

- [x] T004 [US1] Add the extension source speckit/extensions/ai-factory/ (extension.yml, commands/speckit.ai-factory.feature.md, scripts/bash/create-feature-branch.sh)
- [x] T005 [US1] Install it with `specify extension add --dev` at the pin and commit the installed files (.specify/extensions.yml, .specify/extensions/, .claude/skills/speckit-ai-factory-feature/)

## Phase 3: User Story 2 – Wrong input is refused (P1)

- [x] T006 [US2] Write scripts/tests/test_create_feature_branch.sh (names, bases, refusals, dry run) and add it and the extension script to CI `Shell scripts` in .github/workflows/ci.yml

## Phase 4: User Story 3 – Spec Kit stays pinned and unforked (P1)

- [x] T007 [US3] List core extensions in .factory/speckit.lock.json; extend scripts/ci/check_speckit_drift.py (offline copy check, upstream reinstall and compare)
- [x] T008 [US3] Run the drift test online and offline; verify a hand edit of the installed script fails it

## Phase 5: Polish – docs in the same pull request

- [x] T009 [P] Update docs/structure.md, docs/tech.md, AGENTS.md, .factory/factory.yaml (comment), docs/roadmap.md (F1.3, F1.9, F1.10 done)
- [x] T010 [P] Append NFR-06 to docs/requirements/requirements.md and ADR-0004 to docs/adr/README.md
- [x] T011 Run all checks from AGENTS.md; open the pull request; merge through the merge train after the maintainer's yes

## Dependencies

T001–T003 → T004 → T005 → T006, T007 → T008 → T009–T010 → T011.
