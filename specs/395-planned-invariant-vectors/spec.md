# Feature Specification: A vector waits for its planned operation (#395)

**Feature Branch**: `fix/395-planned-invariant-vectors`

**Created**: 2026-12-09

**Status**: Draft

**Input**: Bug #395 from the pilot report-service run2 (T-01, #9), a product with the stack
`fastapi` and no `ui`. At P3, `af-derive-model` writes the invariant vectors and names them in
`x-invariants` of the canon, whose operations all carry `x-planned`. CI `API test` then fails in
`tests/test_invariants.py` ("no entry in app/invariants.py") until the backend registers them,
although the skill expects the backend only at P4. The pilot worked around it by registering two
minimal schema types in `app/invariants.py` at P3. Defect of FR-29 ("WHEN a backend stack
implements the domain THE SYSTEM SHALL pass the same vector files") and of spec 328 (SC-001: P3
with every operation planned, then P4 stories, each pull request green).

## Clarifications

### Session 2026-12-09 (triage; the variant was left to this session by the coordinating session)

- Q: Is this a defect or a requirements change? → A: Defect: FR-29 asks the backend to pass the
  vectors once it implements the domain, and spec 328 makes each P3 and P4 pull request green
  with planned operations. The runner asks for an implementation before there is one.
- Q: Which variant: `af-derive-model` registers minimal types at P3, or the runner skips vectors
  whose implementation is planned? → A: the runner. Why not the minimal types:
  - they are backend code written at P3 by a skill that never writes code (it derives the
    models). Their types must still match what the P4 operation uses, so the backend story
    rewrites or duplicates them;
  - a minimal type tested only against its own vectors proves nothing about the API, and the
    report-service workaround shows it is easy to get wrong.
- Q: How does the runner know that an implementation is planned? → A: from the canon, as gate 1
  does (spec 328). An invariant is planned when the canon reaches it only through planned
  operations: it is named in the document with every operation (component schemas through
  `$ref`, reusable components inlined, as `scripts/gates.py` normalises it), and not in the same
  document after `drop_planned`. Why not the stage (`- Current: P3`):
  - at P4 the backend comes story by story, so a stage rule would fail every P4 pull request
    before the story that builds the rule;
  - a stage rule would also wrongly pass an operation that is already built at P3.
- Q: What still fails? → A: an entry without a file, a malformed file (planned or not), and a
  file without an entry once any operation that reaches its invariant is built. An invariant
  that no operation reaches at all still needs its entry: nothing says it is planned.
- Q: Visible? → A: the run reports the planned files as one skipped test naming them, so a
  vector is never forgotten.
- Q: Products already made? → A: `tests/vectors.py` and `tests/test_invariants.py` are template
  files that a product owns after init, so the change reaches new products (blade-maker) and
  documents the path for existing ones. report-service keeps its registered types, which still
  pass.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - `API test` is green at P3 with vectors and a planned canon (Priority: P1)

A product without a UI at P3 has vector files named in `x-invariants` on schemas that only
planned operations use. `uv run pytest` passes and reports the vectors as waiting. At P4 the pull
request that builds the first such operation removes its marker; the runner then requires the
entry and runs every case.

**Why this priority**: the documented P3 → P4 path fails on a template test, and the workaround
puts backend code into the P3 pull request.

**Independent Test**: the golden slice has a planned operation whose request schema names the
invariant `note`, with `tests/vectors/note.json` and no registry entry; the template tests cover
the function that finds planned invariants.

**Acceptance Scenarios**:

1. **Given** a vector file whose invariant only planned operations reach and no registry entry,
   **When** `uv run pytest` runs, **Then** the parity test passes and one skipped test names the
   file.
2. **Given** the same vector, **When** the marker of one operation that reaches it is removed,
   **Then** the run fails with `no entry "<invariant>" in app/invariants.py`.
3. **Given** a planned vector file that breaks the format, **When** the runner checks it,
   **Then** it fails.
4. **Given** an entry without a file, or an invariant named on a schema no operation reaches,
   **When** the runner checks, **Then** it fails as before.

### Edge Cases

- No `contracts/openapi.yaml`: nothing is planned, so the runner behaves as before.
- An invariant reached by a planned and a built operation: required.
- An invariant inline in a built operation's request body: required.
- A product with a UI: unchanged on the web side; the API side waits in the same way.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The template's `tests/vectors.py` MUST find the invariants that the canon reaches
  only through operations marked `x-planned` (`planned_invariants`), and its parity check MUST NOT
  report a file without an entry for such an invariant; every other failure stays.
- **FR-002**: The template's `tests/test_invariants.py` MUST read the product's canon, apply
  FR-001, and report the files that wait for their entry as one skipped test naming them.
- **FR-003**: The template's `tests/test_vector_runner.py` MUST cover FR-001: planned, reached by
  a built operation through `$ref`, inline in a built operation, on no operation, no canon, a
  planned file with a broken format, and an entry without a file.
- **FR-004**: The golden slice MUST hold a planned operation whose vector has no entry and pass,
  with the run reporting that file as skipped, and a mutation that removes the marker MUST be
  caught by the vector runner.
- **FR-005**: `af-derive-model` step 7 MUST say that, with a backend stack, the registry entry
  comes with the P4 pull request that builds the first operation and that the runner reports
  the vector as skipped until then; `af-fastapi`, `docs/tech.md` and the stack's sections MUST
  say the same, and how a product made before the fix gets the runner.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: On `develop` (`852ba64`), a product made by init with the golden slice (now with
  `note.json`) fails `tests/test_invariants.py`; with the fix it passes and reports `note` as
  skipped.
- **SC-002**: The stack smoke and the golden run of `fastapi` pass, with the new mutation caught.
- **SC-003**: Every core check of `AGENTS.md` passes.

## Assumptions

- Not breaking (ADR-0074): template files only (they reach new products), and the runner fails
  less, never more.
- The canon follows spec 328's markers: `x-planned` on operations, checked by gate 1.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #395 | Bug, 2026-12-09 | the report, cause, scope |
| AdamixD/ai-factory-report-service#9 | report-service run2, T-01 | the failure and the workaround |
| FR-29 | `docs/requirements/requirements.md` | the vectors and the backend that passes them |
| `specs/328-fastapi-contract-gates/spec.md` | US1, FR-001, SC-001 | `x-planned` and the P3 → P4 path |
| `specs/196-fastapi-after-p3/spec.md` | the vector runner of `fastapi` | the runner this changes |
| ADR-0016 | accepted | the backend passes the vectors at P4 |
| ADR-0050 | accepted | the gates measured from the canon |
| ADR-0074 | accepted | the breaking-change self-assessment |
