# Tasks: Withdrawal of work in the chat, with checks in af-pr and af-merge

**Input**: [spec.md](spec.md), [plan.md](plan.md)

## Phase 1: Foundational (the shared rule and the eval stub)

- [x] T001 The rule `scripts/ci/withdrawal_rules.py`: `MARKER`, `record`, `notes`, `pulls_of`, `intake_of`, `dropped_rows`, `signals`, `reopened`, CLI `check` with exit codes 0/1/2 (plan "The rule"; FR-001, FR-008)
- [x] T002 [P] Unit tests in `scripts/tests/test_withdrawal_rules.py`: each signal, the intake level, a quoted record without the marker, `Refs` and closing keywords, the CLI exit codes with a fake `gh` and a git repository (FR-001)
- [x] T003 [P] Stub: `pr list --base`, `pr close`, `api user`, `api …/collaborators/<login>/permission`, `issue list --search … in:comments` in `skills/af-roadmap/evals/fixture/gh_stub.py`, docstring; tests in `scripts/tests/test_gh_stub.py`

## Phase 2: User Story 1 – withdrawn work cannot reach a pull request or a merge (P1)

**Independent test**: `test_factory_status.py`, `test_merge_pr_withdrawn.sh`, eval `en-withdrawn-parallel`.

- [x] T004 [US1] `github.withdrawn`, `github.reopened`, the gates `withdrawn` and `withdrawn-merge` and the reopened alarm beside `next` in `scripts/factory_status.py` (FR-002, FR-003)
- [x] T005 [US1] Tests in `scripts/tests/test_factory_status.py`: issue closed `not_planned`, row `dropped` on `origin/develop` only, record on a reopened issue, intake via `From #M`, no signal, offline (AC US1/1–4, 6)
- [x] T006 [US1] The refusal in `scripts/merge-pr.sh` (work-branch heads, not `--release` or `sync/`), header and `--help`; test `scripts/tests/test_merge_pr_withdrawn.sh` (AC US1/5; FR-004)
- [x] T007 [US1] `skills/af-pr/SKILL.md` step 1 stops on `withdrawn`; `skills/af-merge/SKILL.md` step 2 reports the refusal as final; `skills/af-factory/references/status.md` keys and gates (FR-004)
- [x] T008 [US1] Eval `en-withdrawn-parallel` in `skills/af-pr/evals/evals.json` (FR-012)

## Phase 3: User Story 2 – withdraw a story, a task or a Bug (P1)

**Independent test**: `test_withdraw.py`, evals `en-withdraw-bug-open-pr`, `pl-withdraw-story-pr`.

- [x] T009 [US2] `scripts/withdraw.py`: subject (issue, row), who, reads, plan, preview, `--yes` in order, `--json`, exit codes (plan "The action"; FR-005, FR-006, FR-007, FR-008)
- [x] T010 [US2] Tests in `scripts/tests/test_withdraw.py` with a fake `gh` (the eval stub): a Bug with an open pull request (order of calls), a story (rows and Notes), merged work refused (`Closes`, `Refs`, branch), no write access, no `--yes` changes nothing, a failed close stops before the issue (AC US2/1–5)
- [x] T011 [US2] Router: intent in `skills/af-factory/SKILL.md`, new `skills/af-factory/references/withdrawal.md`, row in `references/paths.md` (FR-011)
- [x] T012 [US2] "Withdrawing a Bug" in `skills/af-triage/SKILL.md`; withdrawn rows in `skills/af-roadmap/SKILL.md` and `references/roadmap-format.md` (FR-009, FR-011)
- [x] T013 [US2] Evals `en-withdraw-bug-open-pr` (af-triage), `pl-withdraw-story-pr` and `en-withdraw-no-confirm` (af-factory, whose fixture has US-02's issue on `origin/develop`) (FR-012)

## Phase 4: User Story 3 – withdraw an intake (P2)

**Independent test**: `test_withdraw.py` intake cases, evals `pl-withdraw-intake-before`, `en-withdraw-intake-during`, `en-withdraw-unknown-key`.

- [x] T014 [US3] Jira key resolution and the three intake states (open, open with a pull request, handed over with derived issues) in `scripts/withdraw.py`, tests in `scripts/tests/test_withdraw.py` (AC US3/1–5; FR-010)
- [x] T015 [US3] "Withdrawing an intake issue" in `skills/af-intake/SKILL.md` (FR-011)
- [x] T016 [US3] The three intake evals in `skills/af-factory/evals/evals.json` (FR-012)

## Phase 5: User Story 4 – withdraw an epic partly done (P2)

**Independent test**: `test_withdraw.py` epic case, eval `en-withdraw-epic`.

- [x] T017 [US4] Epic membership and per-item refusal in `scripts/withdraw.py`, tests in `scripts/tests/test_withdraw.py` (AC US4/1)
- [x] T018 [US4] Eval `en-withdraw-epic` in `skills/af-factory/evals/evals.json` (the router hands the rows to `af-roadmap`); a unit test that a roadmap with the `E` row and unfinished rows `dropped` and one `done` row passes `check_roadmap` (AC US4/2)
- [x] T023 [US4] Rule 9 of `scripts/ci/check_roadmap.py` accepts a `dropped` epic with no unfinished item left; the epic table of `skills/af-roadmap/references/roadmap-format.md`; tests in `scripts/tests/test_check_roadmap.py` (AC US4/2; found while implementing T017)

## Phase 6: Managed files, docs and generated files

- [x] T019 Managed entries for `scripts/ci/withdrawal_rules.py` and `scripts/withdraw.py` in `stacks/common/stack.yaml`
- [x] T020 [P] `docs/architecture.md`, `docs/tech.md`, `docs/GLOSSARY.md`, `docs/structure.md` (FR-013)
- [x] T021 [P] Roadmap row US-40 `done` in `docs/roadmap.md` (only that row) (FR-013)
- [x] T022 `uv run generator/factory_sync.py`, then the checks of `AGENTS.md` (unit tests, shell tests, sync `--check`, MUST coverage, doc IDs, sources, spec artefacts, consistency) and the React template smoke

## Phase 7: Review round 1

- [x] T024 The record Task of the roadmap pull request in `scripts/withdraw.py` and the `no-row` exception in `scripts/ci/check_consistency.py`; `skills/af-factory/references/withdrawal.md`, `skills/af-roadmap/SKILL.md`, the story and epic evals; tests (R1-1)
- [x] T025 An unreadable intake issue is named in `github.reason`, tested; a `sync/` branch is not checked (R1-2, R1-5)
- [x] T026 One gh runner, shape checks, one list limit of 2000 with a warning; no record on a handed-over intake when a derived issue is refused; tests (R1-3, R1-4, R1-7, R1-8, R1-10, R1-11)
- [x] T027 The plan names the step `withdrawn`; the core citations of `af-factory` and `af-merge` on one line; the dashboard fixture regenerated for the new `github` keys (R1-9)

## Phase 8: Review round 2

- [x] T028 A repeated `--yes` reuses the open record Task; the Task's title comes from `check_consistency.WITHDRAWAL_PREFIX`; the hint after `--yes` as a tested function; `af-intake` names the refused case; the router skips the record Task (R2-2 to R2-6)

## Dependencies

T001 → T002, T004, T006, T009. T003 → T008, T010, T013, T016, T018. T004 → T005 → T007 → T008.
T009 → T010 → T014 → T017. T011 → T012 → T013; T015 → T016. T019 before T022; T022 last.
T002 and T003 can run in parallel; T020 and T021 too.

## Implementation strategy

US1 first (the guard against a race is the point of ADR-0082's checks), then the script for
stories and Bugs (US2), intakes (US3) and epics (US4); one pull request for #418.
