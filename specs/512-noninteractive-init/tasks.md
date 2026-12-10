---

description: "Tasks of the non-interactive factory init (#512)"
---

# Tasks: Non-interactive `factory init`

**Input**: Design documents from `/specs/512-noninteractive-init/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/cli.md, quickstart.md

**Tests**: requested by the spec (FR-011, FR-012): generator tests and the CI init smoke.

**Organization**: tasks are grouped by the spec's user stories. All code tasks touch
`generator/factory_init.py` or `generator/tests/test_init.py`, so they run in order; the CI and docs
tasks are independent files.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can run in parallel (different files, no dependencies)
- **[Story]**: the spec's user story (US1–US5)

---

## Phase 1: Setup

**Purpose**: nothing to install: PyYAML 6.0.4 is already in the script header of
`generator/factory_init.py` (plan, Technical Context).

- [ ] T001 Confirm the baseline: run the generator tests (`generator/tests/`) and note they are green before any change

---

## Phase 2: Foundational (blocking prerequisites)

**Purpose**: the gathering function every story uses (research.md R1, R2, R4).

- [ ] T002 In `generator/factory_init.py`, give `--stack` and `--agents` the `argparse` default `None`, add `--answers <file>` (type `Path`), and add test helpers in `generator/tests/test_init.py` that run `factory_init.main` in-process with a patched `sys.stdin` (`isatty` true or false) and patched `builtins.input`, capturing stdout and the exit code
- [ ] T003 In `generator/factory_init.py`, add a pure function that merges, per parameter of data-model.md `Parameter` (product, target, stacks, agents, skip-speckit), flag over the answers mapping over the default, applies data-model.md `Parameter.agents` default `claude, copilot` and `Parameter.stacks` default `[]` only after the merge, treats `--skip-speckit` as "flag or file", and returns the values with the list of missing required parameters (`Parameter.product`, `Parameter.target`); rewire `main` to build `Request` from it with exit codes unchanged (FR-005, FR-014)

**Checkpoint**: existing tests still green; behaviour unchanged for flag-only callers.

---

## Phase 3: User Story 1 – an agent creates a product from an answers file (P1) 🎯 MVP

**Goal**: init runs from `--answers` without a terminal and asks nothing.

**Independent Test**: an answers file with every key gives the same product as the same flags.

### Tests for User Story 1

- [ ] T004 [US1] In `generator/tests/test_init.py`, add tests: a full answers file without a terminal creates the product with its stacks, agents (`agents: [claude]` in the profile) and skip-speckit, exit 0; a file with only `product` and `target` gives no stacks and both agents; `--stack` on the command line replaces the file's `stacks`; `--product` and `--agents` beat the file; a relative `target` resolves against the current directory, not the file's (FR-001, FR-003, FR-004, FR-005)

### Implementation for User Story 1

- [ ] T005 [US1] In `generator/factory_init.py`, read the answers file with `yaml.safe_load` and feed its mapping to the merge of T003, resolving a relative `target` against the current directory (data-model.md `Answers file`, `Parameter.target`)

**Checkpoint**: US1 tests green.

---

## Phase 4: User Story 2 – without a terminal, a missing parameter is a clear error (P1)

**Goal**: the missing-parameters block, exit 64, nothing written, never a prompt.

**Independent Test**: run without a terminal with neither required value; check the lines, exit 64, no target.

### Tests for User Story 2

- [ ] T006 [US2] In `generator/tests/test_init.py`, add tests: no terminal and neither required value prints the exact header of contracts/cli.md and the lines `  - --product (answers: product)` and `  - <target> (answers: target)`, exit 64, target absent, `input` never called; only the product missing lists only it and leaves the given target absent; a missing product plus `--agents claude,cursor` reports both in one run; one subprocess test runs `generator/factory_init.py` with stdin from `/dev/null` and a target only, and checks exit 64, the product line and the absent target (FR-006, FR-007, FR-009)

### Implementation for User Story 2

- [ ] T007 [US2] In `generator/factory_init.py`, collect the answers errors, the `--agents` errors and the missing parameters before any prompt or write; print one `[FAIL]` block per kind with the messages of contracts/cli.md and exit 64; prompt only when `sys.stdin.isatty()` and no such error (research.md R4)

**Checkpoint**: US2 tests green.

---

## Phase 5: User Story 3 – a wrong answers file is refused before anything is written (P1)

**Goal**: every problem of the file named in one run, exit 64, nothing written.

**Independent Test**: each kind of wrong file gives exit 64, its errors and no target.

### Tests for User Story 3

- [ ] T008 [US3] In `generator/tests/test_init.py`, add tests: an unknown key (`stack`) is named with the known keys; `stacks` as a string, `skip-speckit: "yes"` and `product: 12` are each named with the expected type in one run; a missing file, invalid YAML, an empty file and a top-level list are each refused; `agents: [cursor]` gives the `parse_agents` error; every case exits 64 and leaves the target absent (FR-002, FR-010)

### Implementation for User Story 3

- [ ] T009 [US3] In `generator/factory_init.py`, validate the answers mapping per data-model.md `Answers file` rules and the types of data-model.md `Parameter.product`, `Parameter.target`, `Parameter.stacks`, `Parameter.agents` (through `factory.profile.parse_agents` with the file as `where`) and `Parameter.skip-speckit` (a real boolean), collecting every error with the file and key named

**Checkpoint**: US3 tests green.

---

## Phase 6: User Story 4 – a human at a terminal is still asked (P2)

**Goal**: today's prompts plus one for the agent tools, never for a given value.

**Independent Test**: a simulated terminal with scripted answers produces the product.

### Tests for User Story 4

- [ ] T010 [US4] In `generator/tests/test_init.py`, add tests with a simulated terminal: a target only asks the product, the stacks and the agent tools (scripted answers end up in the profile); an empty agent tools answer gives both; an answers file with product and target asks nothing; stacks or agents given by flag or file are not asked, `stacks: []` included (FR-008)

### Implementation for User Story 4

- [ ] T011 [US4] In `generator/factory_init.py`, in the interactive pass ask the product name, the stacks, the agent tools (`ask("Agent tools, comma-separated", "claude,copilot")`, validated by `parse_agents`, exit 64 on an invalid answer) and the target, each only when not given (data-model.md `Parameter` prompts)

**Checkpoint**: US4 tests green.

---

## Phase 7: User Story 5 – CI runs init without a terminal (P2)

**Goal**: the `Init smoke` job proves the non-interactive path.

**Independent Test**: the two steps' commands run locally as in quickstart.md.

- [ ] T012 [P] [US5] In `.github/workflows/ci.yml`, job `init-smoke`: make the first init step write `$RUNNER_TEMP/smoke-answers.yaml` (`product: smoke`, absolute `target`) and run `uv run generator/factory_init.py --answers "$RUNNER_TEMP/smoke-answers.yaml" </dev/null`; add a step after it that runs init with a target but no product, stdin from `/dev/null`, and asserts exit 64, the line `  - --product (answers: product)` and the absent target (FR-012, research.md R6)

---

## Phase 8: Polish & cross-cutting

- [ ] T013 [P] Update the docstring and `--help` of `generator/factory_init.py`: `--answers`, its keys and types, flags over the file, the error without a terminal (FR-013)
- [ ] T014 [P] Update only the `factory init v0` section of `docs/tech.md` (its usage line and the paragraph under it): `--answers`, its keys, flags over the file, prompts only at a terminal, the missing-parameters error with exit 64; no reflow of neighbouring lines (FR-013)
- [ ] T015 [P] Set the roadmap row US-47 in `docs/roadmap.md` to `done` (only that row)
- [ ] T016 Run quickstart.md steps 1–4 and the checks of `AGENTS.md` that the change touches (generator tests, `check_doc_ids.py --base origin/develop`, `factory_sync.py --check`, `check_spec_artifacts.py`, `check_commits.py`)

---

## Dependencies & Execution Order

- T001 → T002 → T003 → (US1: T004–T005) → (US2: T006–T007) → (US3: T008–T009) → (US4: T010–T011):
  all in `generator/factory_init.py` and `generator/tests/test_init.py`, so in order.
- T012 (CI) needs only the behaviour of T005 and T007; T013–T015 need the final behaviour but touch
  other files and can run in parallel with each other.
- T016 last.

## Parallel Example

```text
After T011: T012 (ci.yml), T013 (factory_init.py docstring), T014 (docs/tech.md), T015 (docs/roadmap.md)
```

## Implementation Strategy

MVP = Phases 1–3 (US1): an agent can init from an answers file. US2 and US3 make it safe (clear
errors, nothing written), US4 keeps the human path, US5 proves it in CI; then the docs.
