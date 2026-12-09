# Implementation Plan: Invariant vectors and gate 3 fixes from the closing pilot

**Branch**: `hotfix/447-invariant-vectors-gate3` (into `develop`: `fix/447-invariant-vectors-gate3`, ADR-0065) | **Date**: 2026-12-09 | **Spec**: [spec.md](spec.md)

## Summary

Gate 3 binds a state rule's 409 to its vector as #403 bound a body rule's 422: on an operation
whose operation object declares `x-invariants`, a 409 to positive data passes only with the
problem's `code` among those invariants' `errorCode`s. Gate 3 stops generating NUL text, which
core itself refuses with 422 `text_invalid`. The `react` vector runner lets a vector wait for
its planned operations as the `fastapi` runner does since #395. The vectors README turns neutral
and names both refusals, and the `af-fastapi` eval fixture "discount" stops reusing BR-02.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (`stacks/`, `skills/`) |
| II. `docs/` living state | Pass – `docs/tech.md`, the stacks' `sections/`, the `af-fastapi` skill; T-58's roadmap row is set `done` after the release, not on the hotfix (spec Clarifications) |
| III. Stable IDs | Pass – no new ID; BR-04 is the eval fixture's own rule, not a core ID |
| VI. `MUST` rules have checks | Pass – no rule changes; `tests/test_gates.py` and `src/test/vectors.test.ts` are the regression checks |
| VIII. English | Pass |

## Design

### Gate 3 (managed, `stacks/fastapi/managed/api/tests/contract/`)

- `conftest.py`:
  - `operation_invariants(operation)`: the names of the operation object's own `x-invariants`
    (not its request body's, not a path item's).
  - `conflict_failure(operation, status, body, vectors) -> str | None`: `None` unless the status
    is 409 and the operation declares operation-level invariants; then `None` when the body is
    an object whose `code` is an `errorCode` of those invariants' vector files
    (`invariant_codes`, as #403), else a message naming the code received and the codes
    expected. Pure, so `tests/test_gates.py` calls it without Schemathesis or a database.
  - `contract_schema(path, app)`: loads the canon with `schemathesis.openapi.from_path`, sets
    `app`, and turns off `\x00` in generated strings
    (`schema.config.generation.update(allow_x00=False)`); the module docstring says why (core's
    422 `text_invalid`).
- `test_canon.py`: the `canon` fixture calls `contract_schema`; after `case.validate_response`,
  a positive case (`case.meta.generation.mode.is_positive`) whose response `conflict_failure`
  names fails with `pytest.fail(<operation label>: <message>)`. The body is read only for a 409
  (as the 422 path reads it only for a 422).
- Not changed: `invariant_refusal` and the 422 path; `scripts/gates.py`; the Schemathesis pin.

### Gate tests (managed, `stacks/fastapi/managed/api/tests/test_gates.py`)

- A canon with `commitCard` (operation-level `x-invariants: [cards-total]`, a body invariant
  `share`) and `archiveCard` (a 409, no operation-level invariant); vector files in `tmp_path`.
- Accepted: 409 with `cards-total`'s code. Failing: another code, `share`'s code (a body
  invariant), no `code`, a non-string `code`, a list body, a missing vector file. Unchanged: 409
  on `archiveCard`, 422 or 201 on `commitCard`.
- `contract_schema` on a small canon file: `generation_for(operation=…, phase=…)` has
  `allow_x00` false for every phase (`examples`, `coverage`, `fuzzing`, `stateful`).

### `react` vector runner (template, `stacks/react/template/src/`)

- `test/vectors.ts`: `plannedInvariants(canon)`: walk every operation of `paths` (operation
  object, path-level `parameters` of its path item), following local `$ref`s once each, and
  collect `x-invariants` names; reached from all operations minus reached from operations
  without `x-planned`. `parityFailures(files, registry, planned = new Set())` skips a missing
  entry whose invariant is planned; `waiting(files, registry, planned)` lists those files;
  `vectorFailures(..., planned)` passes it through. Same behaviour as `api/tests/vectors.py`.
- `domain/invariants.test.ts`: reads `../../../contracts/openapi.yaml` with
  `import.meta.glob(..., { query: "?raw", import: "default", eager: true })` and parses it with
  `yaml` (already a dev dependency); no canon → nothing planned. When files wait, a skipped test
  names them (`it.skip`), as `test_invariants.py` reports them.
- `test/vectors.test.ts`: the cases of `api/tests/test_vector_runner.py`'s planned tests.

### Docs and copies

- `stacks/react/template/src/domain/invariants.ts`: the registry comment's example becomes the
  same neutral `quantity` entry.
- `stacks/common/template/tests/vectors/README.md`: a neutral `quantity` example (codes
  `quantity-not-positive`, `quantity-not-whole`), P1 "when the product has a prototype", P3
  with both refusals, P4 naming that a vector waits for its planned operations in both runners.
- `skills/af-fastapi/evals/fixture/discount/`: `docs/domain-model.md` BR-02 back to the golden
  note rule, the discount rule as BR-04; `tests/vectors/discount.json` cites BR-04;
  `skills/af-fastapi/evals/evals.json` prompt names BR-04.
- `stacks/fastapi/sections/tech.md` (Contract row), `skills/af-fastapi/SKILL.md` (the
  "When a gate fails" table: a 409 row and a NUL note), `stacks/react/sections/tech.md` and
  `structure.md` (planned vectors), `docs/tech.md` ("Invariant vectors": both runners skip
  planned vectors; gate 3's 409 and NUL).

## Breaking change (ADR-0074)

Not breaking, by the coordinator's reading of point 5 (spec Clarifications): gate 3 gets stricter
only for a 409 on an operation that declares `x-invariants` on the operation object, which
core's contract rules have never defined (T-57 finding 11 adds it); the only product that uses
it has every such operation `x-planned`. Turning off NUL generation and the `react` runner's
skip only accept more. The README and the fixture are template and eval files. The pull request
states this so the maintainer can overrule it when he tags.

## Tests

- Red: `conflict_failure` does not exist; FM's flaky ST202 on `text_invalid` (FM #90).
- Green: `tests/test_gates.py` in a product made from this branch; the `react` template's
  `npm test` (runner proof and product vectors); the fastapi and react template smokes; the
  golden run; the checks of `AGENTS.md`.
