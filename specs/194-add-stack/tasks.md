# Tasks: Add a stack to an existing product

**Input**: [spec.md](spec.md), [plan.md](plan.md)

Tests come first: write them, see them fail, then implement.

## Setup

- [x] T001 Spec, FR-41, plan and tasks (spec Input; plan Project Structure)

## Generator (owner: `generator/factory_stack.py`, `generator/factory/stack.py`, `generator/factory/init.py`, `generator/tests/test_add_stack.py`)

- [x] T010 Tests first: `generator/tests/test_add_stack.py` with the cases of plan "Tests" (spec SC-001)
- [x] T011 Extract `section_text()` in `generator/factory/init.py`; `add_sections()` uses it (spec FR-003, FR-006; plan Design 3)
- [x] T012 `generator/factory/stack.py`: validation and refusals before writing (spec FR-002; plan Design 1–7)
- [x] T013 `generator/factory/stack.py`: one-time files, sections, profile line, then product sync's apply and report (spec FR-003, FR-004, FR-005; plan Design 8)
- [x] T014 CLI `generator/factory_stack.py` per plan "Interface" (spec FR-001, FR-005)

## Documents

- [x] T020 `docs/tech.md` (command, refusals, exit codes), `stacks/README.md` (adding a package to a product), `docs/runbooks/product-sync.md` (adding a stack after a sync), `docs/roadmap.md` US-03 row (spec FR-007)

## Verification

- [x] T030 Every check of `AGENTS.md` passes locally (generator tests, `factory_sync.py --check`, doc IDs, spec artefacts) (spec SC-002)
