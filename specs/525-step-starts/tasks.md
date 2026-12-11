---

description: "Tasks of T-82: better step starts and the Spec Kit step gate"
---

# Tasks: Better starts for Spec Kit steps measured from commits, and invoked steps enforced

**Input**: Design documents from `specs/525-step-starts/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Tests**: requested (spec Independent Tests, issue #525 "Tests on US-19's record"): unit tests in
`scripts/tests/`, dashboard tests and e2e baselines.

**Organization**: by user story; the record's rules (Phase 2) come first because the gate, the writer and the
dashboard all read them.

## Format: `[ID] [P?] [Story] Description`

## Phase 1: Setup

- [X] T001 Add `scripts/ci/record_rules.py` to the managed list in `stacks/common/stack.yaml` and copy it next to `check_review_record.py` in both jobs of `stacks/common/managed/review.yml` (research R1, R9); regenerate `.github/workflows/review.yml` with `uv run generator/factory_sync.py`

## Phase 2: Foundational (the record's rules)

- [X] T002 Create `scripts/ci/record_rules.py`: `SCHEMA`, `VERSIONS = (1, 2)`, the step lists per version (`STEPS_V1`, `STEPS_V2`), `SPEC_KIT_STEPS`, `problems(record)` accepting versions 1 and 2 (`contracts/execution-record-v2.md` "Validation"; the other rules unchanged from `scripts/execution_record.py`), and `step_states(record)` → `{step: "invoked" | "unverified" | "not invoked"}` for the six Spec Kit steps (`data-model.md` "Invocation evidence")
- [X] T003 Make `scripts/execution_record.py` import `SCHEMA`, `problems` and the step lists from `record_rules` (keep the names `SCHEMA`, `STEPS`, `problems` it exposes for `scripts/factory_dashboard.py`), and set `VERSION = 2`
- [X] T004 [P] Create `scripts/tests/test_record_rules.py`: versions 1 and 2 valid, wrong version or step list invalid; `step_states` on `specs/237-delivery-metrics/usage.json` gives specify, plan, tasks, analyze, implement `not invoked` and clarify `invoked` (SC-001); a measured tool with `steps: null` makes unseen steps `unverified`; a tool with status `none` contributes nothing; `ai-factory-feature` and `review` never count

**Checkpoint**: one definition of the record and of invoked steps, importable from the CI copy.

## Phase 3: User Story 1 - A Spec Kit step done by hand blocks the pull request (P1) 🎯 MVP

**Goal**: CI `Review record` fails a full-path pull request whose record shows a Spec Kit step not invoked, unless overridden.

**Independent Test**: `test_check_review_record.py`: a record with plan from commits fails naming plan; the override line passes.

- [X] T005 [US1] Add the step gate to `check_dir` in `scripts/ci/check_review_record.py` (`contracts/step-gate.md`): require a valid `usage.json` at the head, parse the `## Spec Kit steps` section of `review.md` (`data-model.md` "Step override"), fail steps not invoked and not overridden, fail malformed, unknown, empty-reason and duplicate lines and a second section, print `::warning` for unverified steps and notes for overrides; update the module docstring
- [X] T006 [US1] Give every full-path fixture of `scripts/tests/test_check_review_record.py` a valid all-invoked `usage.json` (a helper), and adapt the tests that write `{}` as `usage.json` so they still test the record-only commit rule
- [X] T007 [US1] Add tests in `scripts/tests/test_check_review_record.py`: missing and invalid record; a step from commits fails with its remedy; override passes and prints; malformed line, unknown step, empty reason, duplicate, two sections fail; unverified warns and passes; no measured tool fails all six; override of an invoked step is a note; the `## Spec Kit steps` section after the last round does not change round parsing; lean path untouched; a version 1 record is gated too
- [X] T008 [US1] Make `scripts/execution_record.py write` print, after `wrote …`, each Spec Kit step not invoked and each unverified step (`contracts/execution-record-v2.md` "The writer"), exit 0; test it in `scripts/tests/test_execution_record.py`
- [X] T009 [US1] Update `skills/af-pr/SKILL.md` step 6 (stop on steps not invoked: redo through the skill and write again, or the maintainer's override in `review.md` `## Spec Kit steps`, verbatim, in the lead's session) and step 7's note on `check_review_record.py`; update the evals of `skills/af-pr/evals/evals.json` that cover step 6; regenerate with `uv run generator/factory_sync.py`

**Checkpoint**: the gate works on any record, version 1 or 2.

## Phase 4: User Story 2 - Steps measured from commits start where the previous step ended (P2)

**Goal**: commit-measured starts per `data-model.md` "Step start rules" (R3) and the hook fallback (R4).

**Independent Test**: `test_execution_record.py` on temporary repositories.

- [X] T010 [US2] Rewrite `commit_starts` and `timeline` in `scripts/execution_record.py`: keep each artefact commit's index, start at the previous commit's author time, raise to the latest earlier start, cap at the artefact commit (`data-model.md` "Step start rules", R3); specify falls back to the earliest `ai-factory-feature` invocation of a measured tool with `source: "hook"` (R4); session starts are never moved
- [X] T011 [US2] Tests in `scripts/tests/test_execution_record.py`: commits A (spec.md), B (spec.md change), C (plan.md) → plan at B; a clamp to an earlier session start; the cap at the artefact commit; specify from the hook is `hook` and still not invoked; specify on the first commit; a session-invoked step unchanged; update the existing expectations of `test_record_from_sessions_and_commits` and `test_no_tasks_commit_takes_the_first_change_outside_the_spec`

## Phase 5: User Story 3 - Review rounds are measured apart from implement (P2)

**Goal**: the seventh step `review` in the record and on the card.

**Independent Test**: a record with a review round has a review step; the dashboard shows implement ending at review's start; version 1 still shows six steps.

- [X] T012 [P] [US3] Map the skill `af-code-review` (a `Skill` call or `/af-code-review` command) to the step `review` in `scripts/session_sources/claude_code.py`; test in `scripts/tests/test_session_sources.py`
- [X] T013 [US3] Add the `review` step to `scripts/execution_record.py` (`data-model.md` "Step start rules" row review, R5): the earliest `review` invocation of a measured tool not before implement's start, else the author time of round 1's commit in the feature's `review.md` (`source: "review.md"`), else null with a gap; tests in `scripts/tests/test_execution_record.py` (invocation, round fallback, invocation before implement, unknown commit, none)
- [X] T014 [US3] Read versions 1 and 2 in `scripts/factory_dashboard.py` (`usage_from_record` through `record_rules.problems`) and add `review` to `usageStep.step` in `dashboard/dashboard.schema.json`; tests in `scripts/tests/test_factory_dashboard.py`: a version 2 record gives seven steps with implement ending at review's start, version 1 keeps six (SC-004, SC-005)
- [X] T015 [US3] Dashboard text and labels: `review` in `execution.steps`, sources "from commits, approximate", "feature hook, approximate", "review record, approximate" in `dashboard/src/lib/text/en.ts` and `dashboard/src/lib/text/pl.ts`; the source mapping in `dashboard/src/features/delivery/ExecutionPage.tsx`; the step type in `dashboard/src/domain/dashboard.ts`; a review row in `dashboard/src/test/dashboard.fixture.json`; adapt unit tests in `dashboard/src/app/Delivery.test.tsx`
- [X] T016 [US3] Run the dashboard checks (lint, typecheck, test, build, e2e) and render the changed execution-card baselines in the pinned container (`npm --prefix dashboard run e2e:update`, `docs/runbooks/visual-baselines.md`) into `dashboard/e2e/__screenshots__/`

## Phase 6: Polish & cross-cutting

- [X] T017 [P] Write `docs/adr/ADR-0107-*.md` (proposed, refines ADR-0096 points 2–3) with the `af-adr` skill and add its row to `docs/adr/README.md` (and ADR-0096's "refined by" column)
- [X] T018 [P] Add FR-64 (proposed) to `docs/requirements/requirements.md` with the `af-requirements` skill
- [X] T019 [P] Update `docs/tech.md` (execution record version 2, the step starts, the review step, the step gate of `Review record`), `docs/structure.md` (`scripts/ci/record_rules.py`) and `docs/GLOSSARY.md` if a term changes
- [X] T020 Set roadmap row T-82 `done` with #525 in `docs/roadmap.md` (`af-roadmap`), in a commit of its own
- [X] T021 Run the repository checks of `AGENTS.md` (factory sync --check, check_doc_ids, check_must_coverage --list, check_sources, the unit tests of `scripts/tests` and `generator/tests`, the init smoke for `stacks/common`) and fix what fails

## Dependencies & Execution Order

- Phase 1 and Phase 2 first (T002 before T003–T016).
- US1 (T005–T009) needs T002–T003; US2 (T010–T011) needs T003; US3 (T012–T016): T012 independent, T013 needs T010, T014 needs T002, T015–T016 need T014.
- Polish after the stories; T020 last but one, T021 last.

## Parallel Opportunities

- T004 with T005; T012 with T010; T017, T018, T019 together.

## Implementation Strategy

MVP = Phases 1–3 (the gate on any record). Then US2 and US3 change the writer and the card; the docs and
records close the item.
