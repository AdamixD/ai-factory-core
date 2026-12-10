---
description: "Tasks of US-42: the copilot target of factory sync"
---

# Tasks: The `copilot` target of `factory sync`

**Input**: Design documents from `specs/462-copilot-target/`

**Prerequisites**: plan.md, spec.md

**Tests**: the spec asks for checks (FR-005, FR-006, FR-008, SC-001 to SC-004), so generator tests
and the init smoke are tasks.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can run in parallel (different files, no dependencies)
- **[Story]**: the user story of spec.md the task serves

## Phase 1: Setup

- [x] T001 Add `agents:` to `.factory/factory.yaml` (both) and `agents: {{agents}}` to `stacks/common/template/.factory/factory.yaml`

## Phase 2: Foundational (the profile key and target selection)

- [x] T002 Add `AGENT_TOOLS`, `parse_agents` and `Profile.agents` in `generator/factory/profile.py`
- [x] T003 Return both targets from `targets()` in `generator/factory/targets/__init__.py`; render only the selected ones and collect every target's files in `build()` of `generator/factory/__init__.py`; move `.factory/file-classes.json` there from `generator/factory/targets/claude.py`
- [x] T004 Split `rules_body` out of `render_rules` in `generator/factory/targets/claude.py`

**Checkpoint**: `factory sync --check` passes in core with only the Claude target selected.

## Phase 3: User Story 1 – Core's skills, rules and agents in the Copilot harness (P1) 🎯 MVP

- [x] T005 [US1] Keep `description`, `tools` and `body` on `Agent` in `generator/factory/agents.py`
- [x] T006 [US1] Write `generator/factory/targets/copilot.py`: instructions with `applyTo`, skills, agents with `TOOL_NAMES` and `include-custom-instructions: true`
- [x] T007 [US1] Run `uv run generator/factory_sync.py` in core and commit `.github/instructions/`, `.github/skills/af-*`, `.github/agents/`
- [x] T008 [P] [US1] Tests of the output (instructions, skills, agents, tool names) in `generator/tests/test_copilot.py`

## Phase 4: User Story 2 – Checked and cleaned like the Claude files (P1)

- [x] T009 [US2] Remove empty directories of an orphaned skill below `.github/skills` in `sync()` of `generator/factory/__init__.py`
- [x] T010 [P] [US2] Tests of `--check`, orphans and foreign files in `generator/tests/test_copilot.py`; adapt the product-sync test that wrote `.github/skills/af-demo` by hand in `generator/tests/test_product_sync.py`
- [x] T011 [US2] Assert the Copilot files of the default product in the init smoke of `.github/workflows/ci.yml`

## Phase 5: User Story 3 – A product worked only in Claude Code (P2)

- [x] T012 [US3] `integrations()` and `install_speckit(..., agents)` in `generator/factory/init.py`, `Request.agents`, `{{agents}}` in `render_profile`; `speckit.fresh(..., agents)` in `generator/factory/speckit.py`; `Expected.agents` in `generator/factory/product.py`
- [x] T013 [US3] `--agents` in `generator/factory_init.py`
- [x] T014 [P] [US3] Tests: selection by `agents` in `generator/tests/test_copilot.py`; integrations and `--agents` in `generator/tests/test_init.py`; product sync with `agents: [claude]` in `generator/tests/test_product_sync.py`
- [x] T015 [US3] Create the react product with `--agents claude` in the init smoke of `.github/workflows/ci.yml` and assert the absence of every Copilot file and a passing product-mode `--check`
- [x] T016 [US3] Run a real `factory init` of both shapes and both product-mode `--check --unreleased` locally

## Phase 6: Polish & cross-cutting

- [x] T017 [P] Update `docs/tech.md` (generator section, agent tools, both outputs, init step 2, the Spec Kit row, #474 R3-1), `docs/structure.md`, the generated-file lists of `AGENTS.md` and the `generator/factory_sync.py` docstring
- [x] T018 [P] Set US-42 `done` in `docs/roadmap.md` with the note of the grilling
- [ ] T019 Run the checks of `AGENTS.md` (unit tests, generator tests, `factory_sync.py --check`, doc IDs, sources, spec artefacts, MUST coverage)

## Dependencies

- T001 → T002 → T003 → T004; US1 (T005–T008) after T004; US2 (T009–T011) after T006; US3
  (T012–T016) after T002.
- Polish after all stories.

## Parallel examples

- T008, T010 and T014 (test files) once their code exists.
- T017 and T018 (documents).

## Implementation strategy

MVP is US1 on top of Phases 1–2; US2 and US3 ship in the same pull request, since the init smoke
asserts both product shapes.
