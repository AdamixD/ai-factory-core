# Feature Specification: Invariant vectors and gate 3 fixes from the closing pilot (#447)

**Feature Branch**: `hotfix/447-invariant-vectors-gate3` (into `develop` as `fix/447-invariant-vectors-gate3`, ADR-0065)

**Created**: 2026-12-09

**Status**: Draft

**Input**: Bug #447, the hotfix of Task #441 (roadmap T-58): the closing pilot's findings 12–15 for core, and finding 19
added by the coordinating session. Seen on core `v0.3.4` in AdamixD/ai-factory-formula-maker
(FM): T-09 (#82, PR #89) declares its rules over stored state as `x-invariants` on the
operation and refuses them with 409 and the vector's `errorCode` as the problem's `code`;
gate 3 accepts any declared 409 and never reads that code (finding 12). The vectors README's
example copies FM's codes, and its table of stages assumes a prototype (finding 13). The
`react` runner wants a web entry for every vector, also one only planned operations reach
(finding 14). The `af-fastapi` eval fixture "discount" reuses the golden slice's BR-02 for
another rule (finding 15). FM US-10 (AdamixD/ai-factory-formula-maker#90): Schemathesis sends a
schema-valid text with `\u0000`, core's `app/core/problems.py` answers 422 `text_invalid`, and
gate 3 fails about one run in four (finding 19).

## Clarifications

### Session 2026-12-09 (feature grilling with the coordinating session, which answers for the maintainer on T-58)

- Q: How strict is the 409 binding (finding 12)? → A: Only where the canon asks for it. On an
  operation whose operation object declares `x-invariants`, a 409 to positive data passes only
  when the problem's `code` is an `errorCode` of those invariants' vector files; any other 409
  there fails. A 409 on an operation without operation-level `x-invariants` stays accepted as
  now (a conflict with stored state, Schemathesis's default). A body invariant keeps the 422 path
  of #403. Rejected: every 409 bound to a vector (FM has 19 built-to-be operations whose 409 is
  a workflow conflict, not an invariant, and the golden slice's duplicate name is one too: a
  breaking change, ADR-0074 point 5, and a minor release); and failing only a 409 whose code
  belongs to another operation's vector (misses a wrong or missing code).
- Q: Breaking (ADR-0074)? → A: Not breaking: core's contract rules have never defined
  operation-level `x-invariants` (T-57 finding 11 adds them), and the only product that uses them
  (FM) has every such operation still `x-planned`, so no product green before the sync fails
  after it. The pull request states this reading of point 5 so the maintainer can overrule it
  when he tags; it keeps T-58 in `v0.3.5`.
- Q: What does the README say (finding 13)? → A: Its P3 row names both refusals that gate 3
  checks: a rule of the request alone on the schema or property, 422 with `errors[].code`; a
  rule over stored state on the operation, 409 with the problem's `code`. The example is a
  neutral `quantity` invariant (`quantity-not-positive`, …); P1 holds "when the product has a
  prototype". `skills/af-derive-model/references/contract-rules.md` stays with T-57.
- Q: Finding 15? → A: The fixture's discount rule becomes BR-04; the golden slice's BR-02 (a
  note of 1 to 500 characters, cited by the golden `note.json`) stays.
- Q: Finding 14? → A: The `react` runner mirrors the `fastapi` runner of #395: with
  `contracts/openapi.yaml` present, a vector whose invariant only `x-planned` operations reach
  needs no web entry yet, its format still counts, and the run names it.
- Q: Finding 19, the fix? → A: Gate 3's generation does not produce `\x00` in strings
  (Schemathesis `allow_x00` off on the canon schema), because core itself refuses NUL text with
  422 `text_invalid`; a canon cannot say "no NUL" in every string. Accepting `text_invalid` in
  gate 3 instead was not chosen: it would let a NUL reach the database on purpose in every run
  and hide a real 422 that carried that code for another reason.

### Session 2026-12-09 (the maintainer, relayed by the coordinating session)

- Q: Which line carries T-58? → A: A hotfix from `main`, released as `v0.3.5`: `develop` holds
  breaking changes since `v0.3.4`, so any release from it is 0.4.0. The hotfix branches take a Bug
  (`process_rules.ALLOWED_TYPES`), so Bug #447 carries them and #441 stays T-58's roadmap item,
  set `done` after the release; no roadmap change on either branch. Tagging `v0.3.5` from `main`
  is its own item (T-61), outside this change.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Gate 3 binds a state rule's 409 to its vector (Priority: P1)

A product's built operation declares `x-invariants` on the operation (a rule over stored state)
and refuses a request that breaks it with 409 and the vector's `errorCode` as the problem's
`code`. Gate 3 passes that 409 and fails a 409 with any other code there.

**Why this priority**: FM builds its state rules story by story (US-10…US-14); without the
binding each story asserts the codes only in its own tests, and a wrong code passes gate 3.

**Independent Test**: the managed `tests/test_gates.py` judges 409 responses against a small
canon and vector files, without a database.

**Acceptance Scenarios**:

1. **Given** an operation whose operation object declares `x-invariants: [<name>]` and the vector
   file `tests/vectors/<name>.json`, **When** it answers a positive case with 409 whose problem
   `code` is an `errorCode` of an invalid case of that file, **Then** gate 3 passes the response.
2. **Given** the same operation, **When** the 409's `code` is missing, not a string, or no
   `errorCode` of its operation-level invariants (another invariant's or a body invariant's
   included), or the vector file is missing, **Then** gate 3 fails and names the operation, the
   code and the codes it expected.
3. **Given** an operation without operation-level `x-invariants` (its request body may declare
   some), **When** it answers 409, **Then** gate 3 judges it as before (accepted).
4. **Given** a negative case, **When** the operation answers 409, **Then** the binding does not
   apply.

---

### User Story 2 - Gate 3 does not send NUL text (Priority: P1)

Gate 3 never generates a string with `\x00`, so core's own 422 `text_invalid` never meets
gate 3's positive data check.

**Why this priority**: FM's gate 3 is red about one run in four with no change of its own.

**Independent Test**: the managed `tests/test_gates.py` loads a canon the way gate 3 does and
finds `\x00` turned off for every generation phase.

**Acceptance Scenarios**:

1. **Given** the canon loaded by gate 3, **When** Schemathesis generates cases in any phase,
   **Then** no string contains `\x00`.

---

### User Story 3 - A `react` product waits for its planned operations' vectors (Priority: P2)

A product with a UI and an API canon whose vector's invariant only `x-planned` operations reach
passes its web vector runner without a web entry for that vector; the run names it as waiting.

**Why this priority**: FM T-09 had to add web entries for state rules the web cannot check.

**Independent Test**: `src/test/vectors.test.ts` of the `react` template proves the planned
logic on fixtures (the same cases as the `fastapi` runner's tests of #395).

**Acceptance Scenarios**:

1. **Given** a canon whose only operations reaching invariant `share` are `x-planned`, **When**
   the runner runs without an entry `share`, **Then** it reports no parity failure for it, still
   reports the file's format failures, and names it as waiting.
2. **Given** a built operation that reaches `share` (through a `$ref` too), **When** the entry is
   missing, **Then** the parity failure stays.
3. **Given** no canon, **When** the runner runs, **Then** it behaves as before (every vector
   needs an entry).

---

### User Story 4 - The vectors README and the eval fixture hold for any product (Priority: P3)

The README of `tests/vectors/` shows a neutral example and a table of stages that holds for a
product without a prototype and names both refusals gate 3 checks; the `af-fastapi` eval fixture
"discount" keeps the golden slice's BR-02 and cites its own rule as BR-04.

**Why this priority**: copy hazards, not failures.

**Independent Test**: reading; `check_vectors.py` and the eval fixture's own checks.

**Acceptance Scenarios**:

1. **Given** the README, **When** a product reads it, **Then** the example names no code of a
   pilot product, P1 applies only with a prototype, and P3 names both the 422 and the 409 path.
2. **Given** the fixture "discount" laid over the golden slice, **When** its domain model is read,
   **Then** BR-02 is the golden note rule (cited by `note.json`) and BR-04 the discount rule
   (cited by `discount.json` and the eval prompt).

### Edge Cases

- An operation that declares `x-invariants` on the operation and in its request body: the 409
  binds to the operation-level names only; the 422 path keeps reading the request body.
- A 409 whose body is not JSON or not an object: no code, so it fails on a bound operation.
- A vector file that is not JSON or has no invalid case: no codes, so every 409 there fails;
  `check_vectors.py` and the runners report the file itself.
- A path-level `x-invariants` (on the path item, not the operation): not read; T-57 defines where
  the extension may stand.
- A product whose own `schemathesis.toml` turns `allow_x00` on again: out of scope; the managed
  test sets it on the schema it loads.
- `react` without `contracts/openapi.yaml` (a `[react]` product before P3): nothing is planned.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The managed canon test MUST fail a positive case's 409 response on an operation
  whose operation object declares `x-invariants` unless the response is a problem whose `code` is
  an `errorCode` of an invalid case in the vector file of one of those invariants; the failure
  MUST name the operation, the code received and the codes expected. A 409 on any other
  operation, and every other response, MUST be judged as before.
- **FR-002**: The managed `tests/test_gates.py` MUST cover FR-001: the accepted 409, each 409
  that fails (another code, a body invariant's code, no code, a non-object body, a missing
  vector file), a 409 on an operation without operation-level `x-invariants`, and a status other
  than 409.
- **FR-003**: The managed canon test MUST load the canon with Schemathesis's generation of
  `\x00` in strings turned off, and `tests/test_gates.py` MUST prove it for every generation
  phase.
- **FR-004**: The `react` template's vector runner MUST leave out the parity failure of a vector
  file without an entry whose invariant only `x-planned` operations of `contracts/openapi.yaml`
  reach (through local `$ref`s too), still check its format, and name it as waiting; its tests
  MUST cover the cases of the `fastapi` runner's planned tests.
- **FR-005**: `stacks/common/template/tests/vectors/README.md` MUST show a neutral example, a P1
  row that applies only with a prototype, and a P3 row with both refusals (FR-001 and #403).
- **FR-006**: The `af-fastapi` eval fixture "discount" MUST keep the golden BR-02 and cite its
  discount rule as BR-04 in its domain model, its vector file and the eval prompt.
- **FR-007**: The stack's `sections/tech.md`, the `af-fastapi` skill's gate table and the
  "Invariant vectors" section of `docs/tech.md` MUST state the 409 binding and the NUL rule; the
  `react` stack's docs MUST state the planned vectors.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A product's state rule refused with the vector's code passes gate 3, and the same
  refusal with another code fails it, in the managed gate tests.
- **SC-002**: Gate 3 generates no `\x00` in any phase; FM's flaky failure cannot recur from
  core's own `text_invalid`.
- **SC-003**: Products made by `factory init` from this branch with `--stack fastapi`, `--stack
  react` and both pass the stack smokes, and the golden run passes.
- **SC-004**: Every core check of `AGENTS.md` that the change touches passes.

## Assumptions

- Not breaking (Clarifications); products get the fix with their sync to `v0.3.5`.
- The 409 problem carries its code at the top level (`Problem.code` of the template's
  `app/core/problems.py`), as `DomainError` writes it; the 422 keeps `errors[].code`.
- Schemathesis stays at 4.35.0 (the template's `uv.lock`): `GenerationConfig.allow_x00` and
  `ProjectConfig.generation_for` as read on 2026-12-09.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #447 | Bug, 2026-12-09 | the hotfix's issue: the 409 binding and NUL text, with #441's findings 13–15 |
| #441 | Task T-58, 2026-12-09 | findings 12–15, scope, acceptance |
| ADR-0065 | accepted | the hotfix path: `hotfix/` from `main`, `fix/` into `develop` first |
| AdamixD/ai-factory-formula-maker#89 | PR of FM T-09 (#82), 2026-12-09 | state rules on the operation with 409 and the problem's `code` (Q5); README review R2-2 |
| AdamixD/ai-factory-formula-maker#90 | FM US-10, 2026-12-09 | finding 19: NUL text, 422 `text_invalid`, gate 3 flaky |
| #403 | Bug, closed in `v0.3.4` | the 422 bound to the vectors' `errorCode`s, the pattern this extends |
| #395 | Bug, closed in `v0.3.3` | planned operations' vectors wait, the pattern for the `react` runner |
| `specs/403-gate3-invariant-refusal/spec.md` | FR-001 | the 422 path kept unchanged |
| `specs/395-planned-invariant-vectors/spec.md` | FR-001 | planned invariants |
| FR-29 | `docs/requirements/requirements.md` | invariant vectors |
| ADR-0016 | accepted | invariant vectors |
| ADR-0050 | accepted | the contract gates |
| ADR-0074 | accepted, point 5 | the breaking-change self-assessment |
| T-57 | `docs/roadmap.md`, #440 | operation-level `x-invariants` in the contract rules (finding 11), not changed here |
| Schemathesis 4.35.0 | the template's `uv.lock`; the installed package read 2026-12-09 | 409 among the positive data check's expected statuses; `allow_x00`; the coverage phase sends `\x00` through the pytest integration (8 of 180 calls in a probe) |
