---

description: "Tasks of #692: next_id.py also reserves the IDs taken on branches and worktrees"
---

# Tasks: next_id.py also reserves the IDs taken on branches and worktrees

**Input**: Design documents from `specs/692-next-id-branches/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/next-id-cli.md, quickstart.md

**Tests**: Requested by the spec (each user story's Independent Test, SC-001, SC-004) and by ADR-0069's
confirmation (`scripts/tests/test_next_id.py`), so each story has its tests.

**Organization**: Tasks are grouped by user story (spec.md: US1 a sibling's unpublished numbers are taken, US2 a
clash is named, US3 ended and stale work holds no numbers).

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1–US3)

## Phase 1: Setup

- [X] T001 Confirm the baseline: `python3 -m unittest scripts/tests/test_next_id.py` passes on the branch

---

## Phase 2: Foundational (the ledger of places)

- [X] T002 In `scripts/next_id.py` replace the highest-only record with a ledger of places: every ID per kind with the keys of the places holding it, labels (`<branch> (#N)`, `working tree`, the base ref) and the commits each place was read at (data-model.md Place.key, Place.label, Place.heads); the base is read first; `source` stays the label of the first place holding the highest
- [X] T003 In `scripts/next_id.py` add the commit reader: changed paths against the base (`git diff --name-only --no-renames <base>...<sha>`, `ls-tree -r` without a base), ADR numbers from them, a changed register read with `git show`, cached by SHA; heads not in the clone through `gh api …/contents` as today
- [X] T004 In `scripts/tests/test_next_id.py` extend the `gh` stub with `api …/branches` (lines `<sha> <name>`, or a failure) and `api …/compare/develop...<sha>` (one path a line), and add the helpers `branch()` and `changes()`; update the existing assertions for the added JSON keys (`taken`, the unread message)

**Checkpoint**: the existing cases pass with the ledger.

---

## Phase 3: User Story 1 – A sibling session's unpublished numbers are taken (Priority: P1) 🎯 MVP

**Goal**: local branches, other worktrees and remote branches count (spec FR-001, FR-002, FR-004).

**Independent Test**: a second branch without a pull request, or a second worktree's uncommitted file, moves the
next ID and is named as its place.

- [X] T005 [US1] Tests in `scripts/tests/test_next_id.py`: an unpushed local branch (ADR and CR, SC-001), another worktree's uncommitted ADR, live remote branches from GitHub (a fetched head and one read through `compare`), the fetched remote branches offline, a failing branch list falling back to the fetched ones, a remote head readable neither in the clone nor on GitHub (warned and skipped), a pull request head in the clone read without `…/contents`
- [X] T006 [US1] In `scripts/next_id.py` read local branches (`for-each-ref --no-merged=<base> refs/heads/`), other worktrees (`worktree list --porcelain`, their files) and pull request heads in the clone through the commit reader
- [X] T007 [US1] In `scripts/next_id.py` read remote branches: `gh api --paginate repos/{owner}/{repo}/branches` online (a head not in the clone through `gh api …/compare` and `…/contents`), else `refs/remotes/origin/*` `--no-merged`; a branch that is a pull request's head is read once; JSON `remote_branches` (contracts/next-id-cli.md); the unread message names open pull requests and live remote branches

**Checkpoint**: US1's tests pass; SC-001 replayed.

---

## Phase 4: User Story 2 – A clash is named before the pull request (Priority: P1)

**Goal**: taken IDs above the base with their places, and a warning on separate work (spec FR-005, FR-006, FR-007).

**Independent Test**: the same CR in the working tree and on a separate branch warns; a stacked branch and a
branch on the same commit do not.

- [X] T008 [US2] Tests in `scripts/tests/test_next_id.py`: the clash (JSON `clash: true`, the stderr warning, the text lines `  <ID> taken on …`), a branch made from another and a second name on the same commit (`clash: false`, no warning)
- [X] T009 [US2] In `scripts/next_id.py` list the taken IDs per kind (data-model.md Taken ID.id, Taken ID.on, Taken ID.clash) and group places into pieces of work by a shared head or a merge base holding the ID; print the text lines and the stderr warnings per contracts/next-id-cli.md; exit stays 0

**Checkpoint**: US2's tests pass.

---

## Phase 5: User Story 3 – Ended and stale work does not hold numbers (Priority: P2)

**Goal**: the skip rules (spec FR-003).

**Independent Test**: a branch whose upstream is gone and a detached worktree, each with an ADR above the base,
leave the next ADR unchanged.

- [X] T010 [US3] Test in `scripts/tests/test_next_id.py`: a local branch with a gone upstream and a detached worktree are skipped
- [X] T011 [US3] In `scripts/next_id.py` skip `develop`, `main`, `HEAD`, branches whose upstream track is `[gone]` (and their worktrees), detached worktrees other than the current one and missing worktree directories

**Checkpoint**: all stories pass.

---

## Phase 6: Polish & cross-cutting (docs, skills, decision)

- [X] T012 [P] ADR-0119 (`proposed`) in `docs/adr/ADR-0119-new-ids-also-come-from-local-branches-worktrees-and-remote-branches-and-a-clash-is-named.md`, its row in `docs/adr/README.md` and ADR-0069's "Refined by" cell (spec FR-009)
- [X] T013 [P] `docs/tech.md` (the script's paragraph) and `docs/structure.md` (its line): the new sources, skips, taken IDs and clash warning, the module docstring of `scripts/next_id.py` to match (spec FR-008)
- [X] T014 [P] AGENTS.md's ID rule and the template docs `stacks/common/template/AGENTS.md`, `stacks/common/template/docs/adr/README.md`, `stacks/common/template/docs/requirements/requirements.md`, `stacks/common/template/docs/requirements/changes.md` (spec FR-008)
- [X] T015 [P] Skills `skills/af-adr/SKILL.md`, `skills/af-requirements/SKILL.md`, `skills/af-roadmap/SKILL.md`, `skills/af-orchestrate/SKILL.md`, `skills/af-orchestrate/references/brief.md`: `git fetch --prune` before taking a number, the new sources, what to do on a clash warning; then `uv run generator/factory_sync.py` (spec FR-008)
- [X] T016 Checks: the unit tests, `uv run generator/factory_sync.py --check`, `python3 scripts/ci/check_doc_ids.py --base origin/develop`, `python3 scripts/ci/check_sources.py`, the generator tests, `check_must_coverage.py --list`; the init smoke for the template docs; quickstart.md steps 2–3 on core's clone (SC-003: 3.3 s online on 2026-12-12, with 9 worktrees and the open pull requests; step 3 replayed in a scratch clone: ADR-0118 and CR-032 offered, `feat/622` named)

---

## Dependencies & Execution Order

- Setup (T001) → Foundational (T002–T004) → US1 (T005–T007) → US2 (T008–T009) → US3 (T010–T011) → Polish.
- US2 needs the places of US1 to have clashes to find; US3 narrows US1's sources.
- T012–T015 touch separate files and can run in parallel once the behaviour is fixed; T016 runs last.

## Parallel Example

```text
T012 ADR-0119 | T013 docs/tech.md, docs/structure.md | T014 AGENTS.md and templates | T015 skills
```

## Implementation Strategy

MVP is US1 (the 2026-12-12 case). US2 makes the residual race visible; US3 keeps stale work from holding numbers.
All land in one pull request, since the docs describe the whole behaviour.
