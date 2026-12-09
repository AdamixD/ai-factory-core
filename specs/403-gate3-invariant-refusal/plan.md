# Implementation Plan: Gate 3 accepts an invariant's refusal

**Branch**: `fix/403-gate3-invariant-refusal` | **Date**: 2026-12-09 | **Spec**: [spec.md](spec.md)

## Summary

A cross-field invariant is not in the request's JSON Schema, so gate 3's positive data reaches
the application's 422 and Schemathesis reports ST202. The managed canon test now calls the
operation first and leaves out only the positive data check when the response is the canon's
refusal of one of the operation's invariants: a 422 whose every `errors[].code` is an `errorCode`
of the vector files the request body names in `x-invariants`. The golden slice gets a cross-field
rule that proves it end to end.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (`stacks/`, `skills/`, `.github/workflows/ci.yml`) |
| II. `docs/` living state | Pass – the stack's `sections/tech.md`, the `af-fastapi` skill; a Bug has no roadmap row |
| III. Stable IDs | Pass – no new ID; the golden slice's BR-03 is the slice's own rule, not a core ID |
| VI. `MUST` rules have checks | Pass – no rule changes; `tests/test_gates.py` and the golden run are the regression checks |

## Design

- `stacks/fastapi/managed/api/tests/contract/conftest.py` (managed): `declared_invariants` walks the
  operation's `requestBody`, following each local `$ref` once, and collects every `x-invariants`
  name; `invariant_codes` reads the `errorCode`s of the invalid cases of
  `tests/vectors/<name>.json` at the product root (a missing or broken file gives none);
  `invariant_refusal(operation, document, status, body)` is true only for a 422 problem with a
  non-empty `errors[]` whose every `code` is one of those codes. Pure functions, so the gate tests
  call them without Schemathesis or a database.
- `stacks/fastapi/managed/api/tests/contract/test_canon.py` (managed): `case.call(headers=...)`,
  then `case.validate_response(...)` with the same headers and transport arguments that
  `call_and_validate` passes, and `excluded_checks=[positive_data_acceptance]` only when
  `invariant_refusal` holds for the response (the raw operation and `schema.raw_schema`). The
  re-authentication replay of `call_and_validate` is not needed: gate 3 configures no auth
  provider (the test token is a header).
- `stacks/fastapi/managed/api/tests/test_gates.py` (managed): a small canon with a request body
  component, a schema-level and a property-level invariant, a self-referencing schema and an
  invariant only in a response; vector files in `tmp_path`; the accepted and the rejected
  refusals of spec FR-002.
- Golden slice (`stacks/fastapi/golden/`): BR-03 in `docs/domain-model.md`;
  `tests/vectors/large-share-note.json`; `x-invariants: [large-share-note]` on `ItemCreate` in
  the canon; `ItemCreate` refuses a share above 50 without a note with a `PydanticCustomError`
  of type `large-share-without-note` (a model validator, so the 422 comes before the category
  lookup's 404); the registry entry wraps `ItemCreate` itself, so the vector's inputs are
  `ItemCreate` bodies; the check for the golden run's gate 3 is the existing `contract gates`
  step. Three mutations must fail `gates behaviour`: the code renamed (ST202), the canon's
  `x-invariants` removed (ST202), and BR-03's problem breaking the `Problem` schema (an error
  without its `detail`: every other check still runs on an accepted refusal).
- `af-fastapi` eval fixtures (`skills/af-fastapi/evals/fixture/`): each fixture laid over the
  golden slice stays in step with it, so its gates pass: the five fixture canons (`catalog`,
  `categories`, `delete-item`, `discount`, `unit-column`) get `x-invariants: [large-share-note]`
  on `ItemCreate`, `discount/docs/domain-model.md` gets BR-03, and the `gate-failure` fixture's
  `schemas.py` gets BR-03's model validator.
- `.github/workflows/ci.yml`: the `[ui, api]` row's web registry for the golden vectors gets a
  zod entry for `large-share-note` (a `refine` with `params: { code }`).
- Docs: the Contract row of `stacks/fastapi/sections/tech.md`; the "When a gate fails" table of
  `skills/af-fastapi/SKILL.md`; the golden vectors of the "Invariant vectors" section of
  `docs/tech.md`.
- Not changed: `scripts/gates.py`, the Schemathesis configuration, `app/core/problems.py`.

## Breaking change (ADR-0074)

Not breaking. `test_canon.py` and `conftest.py` are managed files products run: gate 3 accepts one
more answer (an invariant's 422 with the vector's code) and is stricter nowhere; nothing is
removed or renamed, and products need no change.

## Tests

- Red: the golden run on `develop` with the golden BR-03 fails its `contract gates` step with
  ST202 on `POST /v1/items`.
- Green: `tests/test_gates.py` in a product; the golden run (API-only and `[ui, api]`), the stack
  smokes and the golden vectors in vitest; the checks of `AGENTS.md`.
