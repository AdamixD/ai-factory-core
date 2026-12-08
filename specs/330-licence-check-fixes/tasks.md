# Tasks: Licence check fixes from the first pilots

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [x] T001 Move the check to `stacks/fastapi/managed/api/scripts/check_licenses.py`; MIT-CMU, MPL-1.1, `load_exceptions`, `sides`, `problems` with exceptions (spec FR-001–FR-003)
- [x] T002 `stacks/fastapi/managed/api/tests/test_check_licenses.py`; trim the template's `tests/test_scripts.py` (spec US1, US2/3)
- [x] T003 `stacks/fastapi/template/licence-exceptions.toml` and the managed entries with `adopts` in `stacks/fastapi/stack.yaml` (spec FR-004, US2/1–2)
- [x] T004 The stack's tech and structure sections, `docs/structure.md`, `docs/runbooks/product-sync.md`, the roadmap (spec FR-005)
- [ ] T005 The checks of `AGENTS.md` (sync, unit tests, init smoke, the product's pytest, ruff and mypy) and the review round
