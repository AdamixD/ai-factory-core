# Tasks: The execution record at af-pr

**Input**: Design documents from `specs/238-execution-record/` (spec.md, plan.md, research.md, data-model.md,
contracts/usage-line.md, quickstart.md)
**Tests**: `scripts/tests/test_execution_record.py` on a temporary git repository with synthetic session
records; `scripts/tests/test_check_review_record.py` for the record commit.

## Format: `[ID] [P?] [Story] Description`

## Phase 1: Setup

- [X] T001 ADR-0096 (proposed) and its index row in `docs/adr/` (the decision comes first, roadmap note)

## Phase 2: Foundational

- [X] T002 The record builder in `scripts/execution_record.py`: the feature directory (research R4), the
  measurement through `session_sources.measure` with `--base`, the envelope of data-model.md, the step rules
  1–4 with the commit fallback (research R3) and the gaps

## Phase 3: User Story 1 – Record a feature branch at af-pr (P1)

- [X] T003 [US1] Tests US1/1–3 and US1/5, SC-001, SC-002, SC-004 (the expected record on a fixture branch with
  synthetic Claude Code records, the record with no store, refusals on `develop`, a detached head and a branch
  without or with two spec directories, no sentinel, session id or temporary path in the output) in
  `scripts/tests/test_execution_record.py`
- [X] T004 [US1] The command `write` (`--base`, `--claude-home`, `--copilot-home`, `--now`, `--repo`) and
  `check` in `scripts/execution_record.py`
- [X] T005 [US1] Tests US1/4 and SC-003 (a round followed by a commit that changes only `usage.json`, or
  `review.md` and `usage.json`, covers the head; one that also changes code does not; a `fixed in` commit that
  changes only `usage.json` fixes nothing; `factory_status` `covers_head`) in
  `scripts/tests/test_check_review_record.py` and `scripts/tests/test_factory_status.py`
- [X] T006 [US1] `usage.json` beside `review.md` in `commits_after` and `fix_problem` of
  `scripts/ci/check_review_record.py` (research R2), its docstring
- [X] T007 [US1] `af-pr`: the execution-record step after the review gate, the `Usage:` line in the
  description, the gotcha on the record commit, in `skills/af-pr/SKILL.md`; `.github/pull_request_template.md`
  and `stacks/common/template/.github/pull_request_template.md` name the line; regenerate with
  `uv run generator/factory_sync.py`

## Phase 4: User Story 2 – Record a lean-path branch in its description (P2)

- [X] T008 [US2] Tests US2/1–3 (one measured tool, `unknown` for `null`, no measured tool) in
  `scripts/tests/test_execution_record.py`
- [X] T009 [US2] The command `line` and the line of contracts/usage-line.md in `scripts/execution_record.py`

## Phase 5: User Story 3 – The record in every product (P2)

- [ ] T010 [US3] `scripts/execution_record.py` and the 8 files of `scripts/session_sources/` in `managed:` of
  `stacks/common/stack.yaml`; the init smoke of `.github/workflows/ci.yml` runs `python3
  scripts/execution_record.py --help` in the product; run the init smoke locally

## Phase 6: Polish

- [ ] T011 [P] `docs/tech.md`: a section "Execution record" and the review-record rule; `docs/structure.md`:
  the script, session sources managed
- [ ] T012 [P] `docs/roadmap.md`: US-20 `done`, After without T-21, its note names ADR-0096 and spec 238
- [ ] T013 Run quickstart.md and the local checks of `AGENTS.md`; record the results in plan.md "Validation"

## Dependencies

T001 first; T002 before T003–T004 and T008–T009; each story's tests before its code; T005 before T006;
T007 after T004 and T009; T010 after T004; T013 last. T011–T012 are independent of the code.
