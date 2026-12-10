# Feature Specification: Gate 3 accepts a declared state-precondition 409 (#486)

**Feature Branch**: `fix/486-gate3-state-preconditions`

**Created**: 2026-12-10

**Status**: Draft

**Input**: Bug #486: gate 3 (`api/tests/contract/conftest.py` `conflict_failure`, since #447) wants
every 409 to a schema-valid request on an operation that declares `x-invariants` on the operation
itself to carry one of those invariants' vector `errorCode`s. Such an operation can also refuse with
409 over stored state that no invariant vector describes: a precondition such as "the version is not
a draft". A correct product then fails gate 3, or passes only because random identifiers get 404
first. Seen in AdamixD/ai-factory-formula-maker US-12 (review finding R2-1, deferred in
AdamixD/ai-factory-formula-maker#98): `addPhase` (`x-invariants: [phase-letters]`) and
`addFormulaLine`, `updateFormulaLine` (`x-invariants: [qs-line, raw-material-once-per-phase]`) also
answer 409 `version-not-draft`, `phase-unknown`, `raw-material-unknown` and `raw-material-inactive`.
Its US-13 (submit, approve) adds more.

## Clarifications

### Session 2026-12-10 (feature grilling with the coordinating session, which answers for the maintainer under the delegation of 2026-12-09)

- Q: How does an operation declare its precondition codes? → A: A list `x-preconditions: [<code>, …]`
  on the operation object, next to `x-invariants`, written as a flow list on one line. Core's
  `Problem` and a product's shared `Conflict` response stay unchanged, and gate 1 is not affected
  because it does not compare `x-` extensions. Rejected: an `enum` on the 409 response's `code`
  (each operation needs a response component of its own, the application must export it for gate 1,
  and the vectors' codes would be listed twice), and a vector for every code (a precondition over
  stored state is not a mapping from input to valid or invalid).
- Q: Which operations does gate 3 bind? → A: An operation that declares `x-invariants` or
  `x-preconditions` on the operation object. Its 409 to positive data must carry, as the problem's
  `code`, an `errorCode` of those invariants' vector files or a code of its `x-preconditions`. Any
  other code fails. An operation that declares neither is judged as before (any 409 accepted).
  Rejected: `x-preconditions` only extending operations that have `x-invariants`, which would leave a
  typo on an operation with only preconditions unchecked.
- Q: A new CI check for the list? → A: No. Gate 3 reads the list. Its form and whether each code
  belongs there are checked in review. `check_vectors.py` and CI `Contract` are not changed.
- Q: Breaking for products (ADR-0074)? → A: No, and the title carries no `!`. No product declares
  `x-preconditions` today, and an operation with `x-invariants` now accepts more. The pull request
  says that an operation declaring only `x-preconditions` becomes bound.
- Q: An ADR? → A: No. This extends the binding of #403 and #447 (ADR-0016, ADR-0050). The spec, the
  contract rules and `docs/tech.md` record it, and no requirement changes.
- Q: The canon's version? → A: Listing a code in `x-preconditions` that the operation already
  answered is a change that no request or response shows: `y` in 0.x and a patch from 1.0.0. A code
  for a new refusal is breaking, as a new invariant is. The version table of the contract rules and
  review axis `contract` each say this in one sentence.
- Q (the coordinator's addition): When does a code belong in `x-preconditions`? → A: Only when no
  vector over the request's input can express it: a refusal that depends on stored state, such as
  the version's status or whether a referenced row exists or is active. A rule that maps an input to
  valid or invalid keeps its vector and `x-invariants`, so `x-preconditions` is no way around a
  vector. The contract rules say so.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A declared precondition's 409 passes gate 3 (Priority: P1)

A product's operation declares a rule over stored state in `x-invariants` and lists the codes of its
other state preconditions in `x-preconditions`. It answers a request on a version that is not a draft
with 409 `version-not-draft`. Gate 3 passes it.

**Why this priority**: formula-maker US-13 builds state transitions whose 409s no vector describes.
Without this, gate 3 fails a correct product.

**Independent Test**: the managed `tests/test_gates.py` judges 409 responses against a small canon
and vector files, without a database.

**Acceptance Scenarios**:

1. **Given** an operation with `x-invariants: [<name>]` and `x-preconditions: [version-not-draft]`,
   **When** it answers a positive case with 409 and `code` `version-not-draft`, **Then** gate 3
   passes it, as it passes the vector's `errorCode`.
2. **Given** an operation with only `x-preconditions: [version-not-draft]`, **When** it answers 409
   with `code` `version-not-draft`, **Then** gate 3 passes it.

---

### User Story 2 - An undeclared 409 code still fails (Priority: P1)

**Why this priority**: the binding of #447 must not weaken. A wrong or missing code must still fail.

**Independent Test**: as User Story 1.

**Acceptance Scenarios**:

1. **Given** either operation of User Story 1, **When** the 409's `code` is missing, not a string, or
   neither a vector's `errorCode` nor a listed precondition, **Then** gate 3 fails and names the
   operation's declarations, the code received and the codes expected.
2. **Given** an operation with only `x-preconditions`, **When** it answers 409 with an `errorCode` of
   another operation's invariant, **Then** gate 3 fails.
3. **Given** an operation that declares neither list, **When** it answers 409, **Then** gate 3 judges
   it as before (accepted).

### Edge Cases

- `x-preconditions` that is not a list (a single string) adds no code. An operation whose only
  declaration it is stays unbound. Review checks the form, as the contract rules say.
- A non-string entry in the list is ignored.
- A code listed in `x-preconditions` that is also a vector's `errorCode` is accepted once. Review
  notices the overlap.
- `x-preconditions` on a path item or in a schema is not read: it belongs to the operation.
- A negative case's 409 is not bound (unchanged since #447).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: For a positive case's 409 on an operation whose operation object declares
  `x-invariants` or `x-preconditions`, the managed canon test MUST accept only a problem whose `code`
  is an `errorCode` of an invalid case in the vector file of one of those invariants, or a string of
  the operation's `x-preconditions`. The failure MUST name what the operation declares, the code
  received and the codes expected. A 409 on an operation that declares neither, and every other
  response, MUST be judged as before.
- **FR-002**: The managed `tests/test_gates.py` MUST cover FR-001: a listed precondition accepted
  with and without `x-invariants`; failure for another code, a code missing, not a string, or found
  only in `errors[]`, and another invariant's code on an operation with only preconditions; the list
  read only from the operation object and only its strings; an operation with neither list
  unchanged.
- **FR-003**: The contract rules of `af-derive-model` MUST define `x-preconditions` (placement, flow
  list, when a code belongs there and when a vector is needed instead) and state in the version
  table that listing an already answered code is a patch and that a new refusal is breaking. Review
  axis `contract` MUST read it the same way. The `af-fastapi` skill, the `fastapi` stack's
  `sections/tech.md` and `docs/tech.md` MUST state gate 3's binding with `x-preconditions`.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: In the managed gate tests, a product's declared precondition 409 passes gate 3 and an
  undeclared code fails it.
- **SC-002**: A product made by `factory init` from this branch with `--stack fastapi` passes the
  stack smoke, and the golden run passes.
- **SC-003**: Every core check of `AGENTS.md` that the change touches passes.

## Assumptions

- Not breaking (Clarifications). Products get the change with their sync to the next release.
- The 409 problem carries its code at the top level (`Problem.code`, as `DomainError` writes it).

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #486 | Bug, 2026-12-10 | the defect, expected behaviour, scope, acceptance |
| AdamixD/ai-factory-formula-maker#98 | deferred review findings of US-12, R2-1 | the operations and codes that show the defect |
| #447 | Bug, closed in `v0.3.5` | the 409 binding this extends (`specs/447-invariant-vectors-gate3/spec.md` FR-001) |
| #403 | Bug, closed in `v0.3.4` | the 422 binding, unchanged |
| FR-29 | `docs/requirements/requirements.md` | invariant vectors |
| ADR-0016 | accepted | invariant vectors |
| ADR-0050 | accepted | the contract gates |
| ADR-0074 | accepted, point 5 | the breaking-change self-assessment |
| `skills/af-derive-model/references/contract-rules.md` | rows "Invariants", version table | the contract rules extended |
