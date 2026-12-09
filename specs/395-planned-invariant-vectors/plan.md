# Implementation Plan: A vector waits for its planned operation

**Branch**: `fix/395-planned-invariant-vectors` | **Date**: 2026-12-09 | **Spec**: [spec.md](spec.md)

## Summary

The `fastapi` vector runner required a registry entry for every vector file. At P3 every
operation is planned and nothing implements the rules, so `API test` failed in a product without
a UI. The runner now leaves out a file without an entry while the canon reaches its invariant
only through planned operations, and reports it as skipped. `af-derive-model` step 7 says so.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (`stacks/`, `skills/`) |
| II. `docs/` living state | Pass – `docs/tech.md`, the stack's sections, both skills; a Bug has no roadmap row |
| III. Stable IDs | Pass – no new ID |
| VI. `MUST` rules have checks | Pass – no rule changes; the golden mutation is the regression check |

## Design

- `stacks/fastapi/template/tests/vectors.py`:
  - `load_canon(root)`: `contracts/openapi.yaml` or None.
  - `invariant_names(node)`: every name of an `x-invariants` list in a document.
  - `planned_invariants(canon)`: the names in `as_document(canon)` minus the names in
    `as_document(drop_planned(canon))`. Both functions come from the managed `scripts/gates.py`,
    so the runner sees what gate 1 sees: reusable components inlined, path parameters lifted,
    unreachable schemas dropped.
  - `parity_failures` and `vector_failures` take `planned` (default empty): a file without an
    entry is no failure when its invariant is planned.
  - `waiting(files, registry, planned)`: the files the run reports as waiting, sorted.
- `stacks/fastapi/template/tests/test_invariants.py`: `PLANNED` from the canon, passed to the
  parity check. When some file waits, `test_planned_vectors_wait_for_their_operation` skips and
  names those files (defined only then, like the case tests).
- `stacks/fastapi/template/app/invariants.py`: its docstring names the exception.
- `stacks/fastapi/template/tests/test_vector_runner.py`: tests for `planned_invariants`, the
  planned parity and `load_canon`.
- Golden slice: `PATCH /v1/items/{itemId}` (`noteItem`, `x-planned: T-2`) with the request schema
  `ItemNote` whose `noteDesc` names `x-invariants: [note]`, `BR-02` in the domain model, and
  `tests/vectors/note.json` without an entry. Mutation "a built operation whose vector has no
  registry entry" removes the marker and expects `no entry "note"`. The check "planned vector"
  runs `pytest -rs tests/test_invariants.py` and needs `tests/vectors/note.json` in its report.
- Docs: `skills/af-derive-model/SKILL.md` step 7, `skills/af-fastapi/SKILL.md` "Invariant
  vectors", `docs/tech.md` (FR-29 section), `stacks/fastapi/sections/tech.md` and
  `structure.md`; they also say how a product made before v0.3.3 gets the runner (the template
  files of that release).
- Not changed: `scripts/ci/check_vectors.py` (it checks the files from P3 either way) and the web
  runner.

## Breaking change (ADR-0074)

Not breaking. Only template files and docs change: a product made by init gets the runner, and
existing products keep theirs. The runner reports fewer failures, never more.

## Tests

- Red: a product made by init from `develop` with the golden slice overlaid (including
  `note.json`): `uv run pytest tests/test_invariants.py` fails with `no entry "note"`.
- Green: the same product with the fixed template files: passes, with `note` skipped; ruff,
  format, mypy and import-linter; the stack smoke and the golden run of `fastapi`; the checks of
  `AGENTS.md`.
