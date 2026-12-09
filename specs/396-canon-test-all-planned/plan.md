# Implementation Plan: The canon test runs through the gates only

**Branch**: `fix/396-canon-test-all-planned` | **Date**: 2026-12-09 | **Spec**: [spec.md](spec.md)

## Summary

The template's `addopts` deselects contract tests, but the `-m` of a workflow step replaces it, so
`API database` (`uv run pytest -m db`) collected the canon test outside gate 3. With every operation
planned, schemathesis has nothing to call and fails, although gate 3 itself skips that case. Both
`pytest` steps of the managed workflow now exclude `contract`; a core test evaluates each step's
effective marker expression.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (`stacks/`, `generator/tests/`) |
| II. `docs/` living state | Pass – the stack's `sections/tech.md` (the CI row); a Bug has no roadmap row |
| III. Stable IDs | Pass – no new ID |
| VI. `MUST` rules have checks | Pass – no rule changes; the core test is the regression check |

## Design

- `stacks/fastapi/managed/fastapi.yml`: `API test` runs `uv run pytest -m 'not db and not contract'`,
  `API database` runs `uv run pytest -m 'db and not contract'`; a comment on each names #396. Step
  names are unchanged (MUST coverage reads them).
- `generator/tests/test_fastapi_workflow.py` (new): reads every `pytest` command of the workflow,
  takes its last `-m` (else the `-m` of the template's `addopts`), evaluates it against the markers
  of the `pytestmark` line of `test_canon.py`, and against `contract` alone, and requires that neither is
  selected; the step of
  `API database` must still select `db`. The expression is evaluated with `and`, `or`, `not`,
  parentheses and marker names only (anything else raises), and a `run:` line continued with `\` is
  one command.
- `stacks/fastapi/sections/tech.md`: the CI row says that the canon test runs only in the gates step.
- Not changed: `test_canon.py`, `scripts/gates.py` (it already skips a fully planned canon, spec 328
  FR-003), the template's `pyproject.toml`.

## Breaking change (ADR-0074)

Not breaking. `fastapi.yml` is a managed file products run: its two `pytest` steps select fewer
tests, nothing becomes stricter, nothing is removed or renamed, and products need no change.

## Tests

- Red: `generator/tests/test_fastapi_workflow.py` on `develop` (`852ba64`) fails for `API database`
  (`uv run pytest -m db`).
- Green: the same test with the fix; the stack smoke and the golden run of `fastapi`; the checks of
  `AGENTS.md`.
