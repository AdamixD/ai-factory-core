# Tasks: Triage of an intake issue yields a new issue

**Input**: [spec.md](spec.md), [plan.md](plan.md)

## Phase 1: Foundational (the eval stub)

- [x] T001 `issue comment` and `issue close` (with `--reason`, `--comment`; `stateReason`, `comments`) in `skills/af-roadmap/evals/fixture/gh_stub.py`, docstring updated (plan "Design")
- [x] T002 [P] Unit test of the stub: create, comment, close with a reason, view with `--json` in `scripts/tests/test_gh_stub.py`

## Phase 2: User Story 1 – a defect from an intake issue becomes a new Bug (P1)

**Independent test**: eval `en-intake-defect`.

- [x] T003 [US1] Step 1 reads the issue's labels and state; step 5 gets the three cases (no issue, issue without `af-intake`, intake issue) with the `From #<N>` body, one yes for create → comment → close, failed create, closed intake, core-owned defect; cite core FR-52 in `skills/af-triage/SKILL.md` (FR-001, FR-003, FR-004, FR-005)
- [x] T004 [US1] "Intake issue" section (new issue body template, closing comment) in `skills/af-triage/references/defect-spec.md` (FR-003)
- [x] T005 [US1] Eval `en-intake-defect` (state_setup: intake issue #11 with a `jira:` block) in `skills/af-triage/evals/evals.json` (FR-008)

## Phase 3: User Story 2 – a requirements change from an intake issue becomes a new Task (P1)

**Independent test**: eval `pl-intake-requirements-change`.

- [x] T006 [US2] Requirements-change hand-over names `af-roadmap` in core for an intake-born Task in `skills/af-triage/references/defect-spec.md` (FR-002)
- [x] T007 [US2] Eval `pl-intake-requirements-change` in `skills/af-triage/evals/evals.json` (FR-008)

## Phase 4: User Story 3 – other issues unchanged (P2)

- [x] T008 [US3] Check the existing evals' expectations still hold against the new step 5 (no edit expected) in `skills/af-triage/evals/evals.json` (FR-006)

## Phase 5: Registers, docs and generated files

- [x] T009 CR-017 in `docs/requirements/changes.md`; FR-52 appended and FR-27 `deprecated (→ FR-52)` in `docs/requirements/requirements.md` (IDs from `scripts/next_id.py`) (FR-007)
- [x] T010 [P] FR-27 → FR-52 in `scripts/tests/test_core_citations.py`, `docs/GLOSSARY.md` (triage, bug) and `docs/tech.md` (Router and triage row) (FR-007, SC-003)
- [x] T011 [P] Roadmap row US-39 `done`, FR column `FR-50, FR-52` in `docs/roadmap.md`
- [x] T012 `uv run generator/factory_sync.py` (regenerates `.claude/skills/af-triage/`), then the checks of `AGENTS.md` (unit tests, sync `--check`, doc IDs, sources, spec artefacts, consistency)

## Phase 6: Review rounds 1–2

- [x] T013 Evals `en-intake-no-yes`, `en-intake-closed`, `en-intake-create-fails` and `en-intake-core-defect` in `skills/af-triage/evals/evals.json`, the stub's `fail` list in `skills/af-roadmap/evals/fixture/gh_stub.py` and its test in `scripts/tests/test_gh_stub.py` (R1-1, R1-2, R2-1, R2-2; FR-004, FR-005, AC US1/2)

## Dependencies

T001 → T002, T005, T007. T003 → T004 → T005; T006 → T007. T009 → T010, T011. T012 last.
US1 and US2 touch the same files, so they run in order; T002, T010 and T011 can run in parallel.

## Implementation strategy

US1 (FR-50) first, US2 next, then the registers; one pull request for #417.
