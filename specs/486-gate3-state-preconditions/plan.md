# Implementation Plan: Gate 3 accepts a declared state-precondition 409

**Branch**: `fix/486-gate3-state-preconditions` | **Date**: 2026-12-10 | **Spec**: [spec.md](spec.md)

## Summary

An operation lists the 409 codes of its state preconditions in `x-preconditions` on the operation
object. Gate 3 binds a 409 to positive data on an operation that declares `x-invariants` or
`x-preconditions`. The problem's `code` must be an `errorCode` of those invariants' vectors or a
listed precondition. The contract rules define the extension and its version reading.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass: full path (`stacks/`, `skills/`) |
| II. `docs/` living state | Pass: `docs/tech.md` ("Invariant vectors"); no roadmap row for a Bug |
| III. Stable IDs | Pass: no new ID (no ADR, no FR; spec Clarifications) |
| VI. `MUST` rules have checks | Pass: no policy rule changes; `tests/test_gates.py` is the regression check |
| VIII. English | Pass |

## Design

### Gate 3 (managed, `stacks/fastapi/managed/api/tests/contract/`)

- `conftest.py`:
  - `PRECONDITIONS = "x-preconditions"`. `operation_preconditions(operation)` returns the strings of
    the operation object's own list. Anything that is not a list gives none.
  - `conflict_failure(operation, status, body, vectors)`: `None` unless the status is 409 and the
    operation declares invariants or preconditions. The accepted codes are
    `invariant_codes(invariants) | preconditions`. The message names the declarations
    (`x-invariants [...]`, `x-preconditions [...]`), the code received, the codes expected and every
    invariant whose vector file gives no code. For an operation with only `x-invariants`, the wording
    still contains "so a 409 must carry one of their vectors' errorCodes", the phrase cited in
    `af-fastapi`'s gate table.
  - The module docstring describes the precondition list.
- `test_canon.py`: the docstring only. `unbound_conflict` already calls `conflict_failure`.

### Gate tests (managed, `stacks/fastapi/managed/api/tests/test_gates.py`)

- `conflict_canon()` adds two operations. `lockCard` declares `x-invariants: [cards-total]` and
  `x-preconditions: [card-not-draft, card-unknown]`. `closeCard` declares only
  `x-preconditions: [card-not-draft]`.
- Accepted: each listed precondition on both, and the vector codes on `lockCard`.
- Failing: another code, a vector code on `closeCard`, no code, a code only in `errors[]`. Each
  message names the declarations and the expected codes.
- `operation_preconditions`: strings only, a scalar gives none, the request body is not read.
- `unbound_conflict` on `closeCard`: positive cases only.

### Docs

- `skills/af-derive-model/references/contract-rules.md`: a new row "Preconditions" after
  "Invariants" defines `x-preconditions` (operation object, flow list on one line, kebab-case
  codes, only for a refusal that depends on stored state and that no vector over the input can
  express). The "Errors" row is unchanged. The version table's patch row and breaking row each
  gain the precondition case.
- `skills/af-derive-model/SKILL.md`, Derive step 7: one clause on `x-preconditions`.
- `skills/af-code-review/references/axis-contract.md`: the breaking item (1) and the version item
  (2), plus a new item 6 "Preconditions". Review checks the list's form, and that no vector could
  express the code (spec Clarifications, Q3 and the coordinator's addition).
- `skills/af-fastapi/SKILL.md`: the "Invariant vectors" bullet and the gate table row.
- `stacks/fastapi/sections/tech.md` (Contract row) and `docs/tech.md` ("Invariant vectors").
- Generated copies through `uv run generator/factory_sync.py`.

## Breaking change (ADR-0074)

Not breaking (spec Clarifications): no product declares `x-preconditions`, so no product that is
green before the sync fails after it. An operation with `x-invariants` only accepts more. The pull
request says that an operation that declares only `x-preconditions` becomes bound, which affects
only products that adopt the list.

## Tests

- Red: `conflict_failure` fails a listed precondition (`version-not-draft` on `addFormulaLine`).
- Green: `tests/test_gates.py` in a product made from this branch (fastapi stack smoke), the golden
  run, `factory_sync.py --check`, and the checks of `AGENTS.md` that the change touches.
