# Tasks: Agent target of `factory sync`

**Input**: `specs/052-agent-target/spec.md`, `plan.md`, `research.md`.

## Phase 1: Setup

- [x] T001 Create issue #52 and branch `feat/52-agent-target` (core extension script)
- [x] T002 Record the maintainer's decisions (spec, Clarifications) and the format facts (research.md)

## Phase 2: Tests first (US1, US2, US3)

- [ ] T003 [US1] [US2] [US3] `generator/tests/helpers.py`: `AGENT` fixture and `agent()` helper; `generator/tests/test_agents.py`: selection and copy, every validation case, `--check` and orphans (plan §5) – fail before T004–T006

## Phase 3: Generator (US1, US2, US3)

- [ ] T004 [US1] [US2] `generator/factory/agents.py`: `Agent`, `load_agents()` with the checks of plan §1 (FR-001, FR-003…FR-009)
- [ ] T005 [US1] [US2] `generator/factory/__init__.py`: load agents in `build()`, check that a selected agent's skills are selected (plan §2) (FR-002, FR-007, FR-009)
- [ ] T006 [US1] [US3] `generator/factory/targets/__init__.py` and `targets/claude.py`: render and own `.claude/agents/af-*` (plan §3) (FR-001, FR-010)
- [ ] T007 `generator/factory_sync.py` docstring (FR-011)

## Phase 4: Documents

- [ ] T008 [P] `docs/tech.md`, `docs/structure.md`, `AGENTS.md` (plan §4) (FR-011)
- [ ] T009 [P] `docs/adr/ADR-0029-tool-neutral-agent-sources-and-the-claude-agents-target.md` (proposed; refines ADR-0008, ADR-0017, ADR-0020, ADR-0026) + index row (FR-011)

## Phase 5: Verification

- [ ] T010 Every check in `AGENTS.md`: document IDs, Spec Kit drift (offline and online), `factory_sync.py --check` in core (no change, SC-003), sources, script tests, generator tests, commits, spec artefacts, shell tests
- [ ] T011 `Init smoke` locally: `factory_init.py --product smoke --ui none` with Spec Kit and the steps of `.github/workflows/ci.yml`; a scratch run of sync with a temporary `agents/af-demo.md` into that product (byte copy in `.claude/agents/`, then removed as an orphan) (SC-001, SC-004)

## Dependencies

T003 → T004 → T005 → T006 → T007; T008 and T009 after T004 (in parallel); T010 and T011 last.
