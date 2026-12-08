# Implementation Plan: Licence check fixes from the first pilots

**Branch**: `chore/330-licence-check-fixes` | **Date**: 2026-12-08 | **Spec**: [spec.md](spec.md)

## Summary

Pillow's `MIT-CMU` and pyphen's disjunctive licence needed hand-made exceptions in report-service
run1, and the fix could never reach a product, because the check was a template file. The
check and its tests become managed files of stack `fastapi`. The exceptions move to a
product-owned `api/licence-exceptions.toml` with six checked fields, `MIT-CMU` becomes
permissive, and `MPL-1.1` joins the development-only list.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (`stacks/`) |
| II. `docs/` living state | Pass – the stack's tech and structure sections, `docs/structure.md`, `docs/runbooks/product-sync.md`, the roadmap |
| III. Stable IDs | Pass – no new ID |
| VI. `MUST` rules have checks | Pass – the licence gate stays a CI step (`fastapi.yml`, `API lint`) |

## Design

- `stacks/fastapi/managed/api/scripts/check_licenses.py` (moved from the template):
  - `PERMISSIVE` adds `MIT-CMU`; `DEV_ONLY` adds `MPL-1.1`; `TEXT` maps `mit-cmu`.
  - `load_exceptions(path)` reads `[[exception]]` tables and returns them by `name==version`,
    with one message per malformed entry (a missing field, `package` not `name==version`,
    `evidence` not `https://`, a duplicate, invalid TOML). No file means none.
  - `problems(distributions, runtime, exceptions=None)` accepts an excepted package only when
    its chosen `licence` is in `sides(expression)`, the licences the SPDX expression names.
    `allowed(expression, dev)` keeps its signature.
- `stacks/fastapi/managed/api/tests/test_check_licenses.py`: the two tests moved from the
  template's `tests/test_scripts.py`, plus MIT-CMU and MPL-1.1, the pyphen case, a
  wrong-side exception, the file parser and the template file's validity.
- `stacks/fastapi/template/licence-exceptions.toml`: core's certifi exception in the new shape.
- `stacks/fastapi/stack.yaml`: two managed entries; the check adopts
  `c592c3b4…` (the same content in v0.2.0 and v0.2.1).
- Docs: the stack's `sections/tech.md` (a "Licences" row) and `sections/structure.md`,
  `docs/structure.md`, and `docs/runbooks/product-sync.md` (the first fastapi sync to
  v0.3.0: the takeover and moving edited exceptions).
- Not changed: ADR-0024, the react check, `fastapi.yml` (same command).

## Tests

The managed test file runs in every product's `uv run pytest` and in the template smoke of
core CI. Locally, in a product made by `factory init --stack fastapi` from this branch: pytest
(7 passed), ruff check and format of the product's pin, and mypy `--strict`.
