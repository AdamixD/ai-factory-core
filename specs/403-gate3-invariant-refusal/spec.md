# Feature Specification: Gate 3 accepts an invariant's refusal (#403)

**Feature Branch**: `fix/403-gate3-invariant-refusal`

**Created**: 2026-12-09

**Status**: Draft

**Input**: Bug #403 from the pilot report-service run2 (US-02, AdamixD/ai-factory-report-service#17,
`createRecipeCard`). The operation's request schema declares `x-invariants: [recipe-card-shares-sum]`
(the `percent` of all items sum to exactly 100, code `shares-not-100`). Schemathesis 4.35 generates
schema-valid bodies whose shares almost never sum to 100; the application answers 422 with the
invariant's `errorCode`, as the canon says; the managed gate 3 (`api/tests/contract/test_canon.py`)
reports `ST202 Schema-valid request rejected`, because its positive data check accepts 2xx, 3xx,
401, 403, 404, 409, 429 and 5xx but not 422. The test is managed, so the product cannot fix it
without weakening ST202 in its own configuration. Defect of spec 195 FR-012 with spec 140 FR-008:
gate 3 measures whether the application behaves as the canon says, and the canon says that a body
breaking an invariant is refused with a Problem Details `errors[]` entry whose `code` is the
vector's `errorCode`.

## Clarifications

### Session 2026-12-09 (triage; the variant was left to this session by the coordinating session)

- Q: Is this a defect or a requirements change? → A: Defect: FR-29 and spec 140 FR-008 put
  cross-field business rules in vector files named by `x-invariants` and refused with the vector's
  `errorCode`; JSON Schema cannot express them, so a schema-valid body may break one. Gate 3 (spec
  195 FR-012, ADR-0050) must accept the canon's answer and fail only on a real difference.
- Q: Which variant: 422 among the expected statuses of the positive data check (Schemathesis
  configuration), or a per-response decision in the managed test? → A: the second. The canon test
  calls the operation, then validates the response with every check, and leaves out only
  `positive_data_acceptance` (ST202) when the response is an invariant refusal (FR-001). Why not
  the configuration: it would accept every 422 of every operation, so a 422 for a valid body (a
  missing field the model requires, a wrong type) would pass gate 3 unnoticed.
- Q: Where does the invariant come from: the request body only, or the parameters too? → A: the
  request body, also through `$ref` (a request body component, a schema, a property, an array's
  items), as #403 scopes it. No canon declares `x-invariants` on a parameter yet; a parameter
  invariant stays ST202 until a product needs one (Edge Cases).
- Q: Which golden test proves it? → A: the golden slice's `createItem` gets a cross-field rule
  that schema-valid bodies break often: BR-03 "an item whose share is above 50 has a note"
  (`tests/vectors/large-share-note.json`, code `large-share-without-note`, `x-invariants` on
  `ItemCreate`). Pydantic refuses it before the handler, so the golden run's gate 3 meets the 422
  in nearly every run of 25 examples; a new mutation (another code) must fail gate 3 with ST202.
  The `[ui, api]` row of `Template smoke (fastapi)` also runs the golden vectors in vitest, so its
  web registry gets the zod entry for the new vector (the lesson of #401).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Gate 3 passes when the application refuses an invariant as the canon says (Priority: P1)

A product's built operation declares `x-invariants` on its request body. Gate 3 sends schema-valid
bodies that break the invariant; the application answers 422 whose `errors[]` carries the vector's
`errorCode`; gate 3 passes. Any other 422 for a schema-valid body still fails ST202.

**Why this priority**: report-service US-02 is blocked on a managed file; any product with a
cross-field rule meets it at its first P4 pull request.

**Independent Test**: the managed `tests/test_gates.py` judges responses against a small canon and
vector files; the golden run proves it end to end with Schemathesis and PostgreSQL.

**Acceptance Scenarios**:

1. **Given** an operation whose request body (through `$ref`) declares `x-invariants: [<name>]`
   and the vector file `tests/vectors/<name>.json`, **When** the application answers a
   schema-valid body with 422 whose every `errors[].code` is an `errorCode` of that file, **Then**
   gate 3 passes that response; every other check (status, content type, response schema) still
   runs on it.
2. **Given** the same operation, **When** the 422's `errors[]` is empty or missing, or one `code`
   is not an `errorCode` of the operation's invariants (another invariant's included), **Then**
   gate 3 fails ST202.
3. **Given** an operation without `x-invariants` in its request body (an invariant only in a
   response schema included), **When** it answers 422 to a schema-valid body, **Then** gate 3
   fails ST202.
4. **Given** the golden slice with BR-03, **When** the golden run runs the contract gates, **Then**
   they pass; **When** the application refuses BR-03 with a code the vector does not name,
   **Then** gate 3 fails.

### Edge Cases

- A named invariant without a vector file, or a file that is not JSON: no `errorCode`, so the 422
  stays ST202; `check_vectors.py` and the vector runner report the file itself.
- A `$ref` cycle in the request schema: each reference is followed once.
- An `x-invariants` on a parameter (path, query, header): not read; the 422 stays ST202 (Clarifications).
- A refusal that is not 422 (409 for a domain rule): the positive data check already accepts it; unchanged.
- Negative data: the positive data check does nothing there; unchanged.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The managed canon test MUST leave out the positive data check (ST202) for a response
  only when it is a 422 problem with a non-empty `errors[]` whose every `code` is an `errorCode` of
  an invalid case in the vector file of an invariant that the operation's request body declares in
  `x-invariants` (directly or through a local `$ref`); every other check MUST still run on that
  response, and every other response MUST be checked as before.
- **FR-002**: The managed `tests/test_gates.py` MUST cover FR-001: the accepted refusal, and each
  refusal that stays ST202 (another code, one code of many, no `errors[]`, a code outside
  `errors[]`, another status, an invariant only in a response, a missing vector file).
- **FR-003**: The golden slice MUST carry an operation whose request body declares a cross-field
  invariant that schema-valid bodies break, pass every gate with it, and fail gate 3 when the
  application refuses it with a code its vector does not name; the `[ui, api]` row of
  `Template smoke (fastapi)` MUST keep passing the golden vectors in vitest.
- **FR-004**: The stack's `sections/tech.md` and the `af-fastapi` skill MUST say that gate 3
  accepts an invariant's 422 only with the vector's `errorCode` in `errors[]`.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The golden run's contract gates fail on `develop` with the golden BR-03 (ST202) and
  pass with the fix.
- **SC-002**: Products made by `factory init` from this branch with `--stack fastapi` and with
  `--stack react --stack fastapi` pass the stack smokes and the golden run, and the `[ui, api]`
  row's golden vectors pass in vitest.
- **SC-003**: Every core check of `AGENTS.md` that the change touches passes.

## Assumptions

- The change is not breaking (ADR-0074): gate 3 of the managed test accepts one more answer and
  is stricter nowhere; no managed file goes; products need no change.
- The products get the fix with their sync to the patch release v0.3.4.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #403 | Bug, 2026-12-09 | the report, cause, scope |
| AdamixD/ai-factory-report-service#17 | report-service run2, US-02 | the failure (`createRecipeCard`, `shares-not-100`) |
| #396 | Bug, closed by #399 | the same class: a managed canon test meets a state core did not foresee |
| `specs/195-fastapi-stack/spec.md` | FR-012 | gate 3, the requirement the defect violates |
| `specs/140-invariant-vectors/spec.md` | FR-008 | `x-invariants` and `errors[].code` equal to the vector's `errorCode` |
| FR-29 | `docs/requirements/requirements.md` | invariant vectors |
| FR-39 | `docs/requirements/requirements.md` | the stack `fastapi`, the golden slice |
| ADR-0016 | accepted | invariant vectors |
| ADR-0050 | accepted | the contract gates |
| ADR-0074 | accepted | the breaking-change self-assessment |
| Schemathesis 4.35.0 | the template's `uv.lock`; the installed package read 2026-12-09 | `schemathesis.checks.positive_data_acceptance` raises ST202 for a positive case whose status is not expected; `Case.validate_response(excluded_checks=...)` leaves out one check |
