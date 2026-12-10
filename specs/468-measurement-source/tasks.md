# Tasks: A pluggable measurement source for the execution record

**Input**: Design documents from `specs/468-measurement-source/` (spec.md, plan.md, research.md, data-model.md,
quickstart.md)
**Tests**: `scripts/tests/test_session_sources.py` on synthetic fixtures, written with each story.

## Format: `[ID] [P?] [Story] Description`

## Phase 1: Setup

- [X] T001 The package skeleton `scripts/session_sources/` (`__init__.py`, `__main__.py`) and the types,
  protocol and registry of data-model.md in `scripts/session_sources/model.py`
- [X] T002 [P] Synthetic fixtures in `scripts/tests/fixtures/session_sources/`: `repo.json` (root, worktrees,
  fork time), Claude Code records (a session moving from `develop` to the branch with a subagent and Spec
  Kit invocations; a session in a second worktree; a session of another clone; a sentinel text in every
  prompt and answer), Copilot records in the assumed format (a session with per-call usage in the branch's
  worktree; a session with only shutdown totals; a session with no usage), each Copilot file labelled
  "assumed format"

## Phase 2: Foundational

- [X] T003 The worktrees and the fork point from `git` in `scripts/session_sources/repo.py`, and loading a
  repository description from JSON (`--repo-map`) for fixtures
- [X] T004 Attribution, the time model, usage sums with unknowns, step starts and the summary of
  data-model.md in `scripts/session_sources/aggregate.py`

## Phase 3: User Story 1 – Measure a branch worked in Claude Code (P1)

- [X] T005 [US1] Tests US1/1–5 (dedupe per API message, requests, unattributed before the branch, subagent
  tokens without time, first step invocation, active / waiting / away) in `scripts/tests/test_session_sources.py`
- [X] T006 [US1] The Claude Code adapter (research.md R1) in `scripts/session_sources/claude_code.py`

## Phase 4: User Story 2 – Measure a branch worked in the Copilot harness (P1)

- [X] T007 [US2] Tests US2/1–3 (usage and requests, gaps for steps and subagents, no usage → `null` with a gap,
  no store → `unavailable`) and the worktree and overlap rules of FR-004 in `scripts/tests/test_session_sources.py`
- [X] T008 [US2] The Copilot adapter (research.md R2, assumed format) in `scripts/session_sources/copilot.py`

## Phase 5: User Story 3 – One interface for every tool (P2)

- [X] T009 [US3] Test of a third adapter registered in the test (SC-003) and the command's output on the
  fixtures, and the sentinel check over the output (SC-004), in `scripts/tests/test_session_sources.py`
- [X] T010 [US3] The command `python3 scripts/session_sources` (`--branch`, `--repo`, `--repo-map`, `--tool`,
  `--base`, `--away-minutes`, `--claude-home`, `--copilot-home`, `--now`) in `scripts/session_sources/cli.py`

## Phase 6: Polish

- [X] T011 [P] ADR-0095 (proposed) and its index row in `docs/adr/`
- [X] T012 [P] A section "Session sources for the execution record" in `docs/tech.md` and the package in
  `docs/structure.md`
- [X] T013 [P] `docs/roadmap.md`: T-68 `done`, the follow-up Task T-73 (#495, verify the Copilot adapter on a
  real session; its issue created through `af-roadmap`), US-20's note names ADR-0095
- [X] T014 Run quickstart.md and the local checks of `AGENTS.md`; record the results in plan.md "Validation"

## Dependencies

T001 before everything; T002 before T005, T007, T009; T003 and T004 before T005–T010; each story's tests
before its code; T014 last. T011–T013 are independent of the code.
