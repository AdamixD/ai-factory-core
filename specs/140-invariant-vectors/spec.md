# Feature Specification: Invariant vectors from the prototype (P1) to the backend (P4)

**Feature Branch**: `feat/140-invariant-vectors`

**Created**: 2026-12-04

**Status**: Draft

**Input**: Issue #140: ADR-0016 promises shared JSON invariant vectors that the prototype
(P1) produces, the data model derivation (P3) completes and maps to the contract, and the
backend (P4) must pass. The stage skills lost this: `af-prototype` and `af-derive-model` never
mention vectors, and products have none. Cites FR-15, FR-28, NFR-09; ADR-0016, ADR-0024,
ADR-0039, ADR-0047, ADR-0051; adds FR-29.

## Clarifications

### Session 2026-12-04 (maintainer, decision cards; feature grilling)

- Q: Which requirement covers the vectors? → A: A new FR-29 (through `af-requirements`,
  `proposed`): vectors are one capability across stages. FR-15 and FR-28 stay unchanged, so
  there is no change request.
- Q: Where does the canon of the vector format live? → A: In the common layer (ADR-0047:
  shared canons live in common, packages never name each other). The JSON Schema of a vector
  file is a managed file (product path `.factory/schemas/invariant-vectors.schema.json`, like
  `.factory/design/`); `tests/vectors/README.md` comes from the common template. The `react`
  package holds only its runner; the later `fastapi` package uses the same schema.
- Q: What is the format of a vector file? → A: `tests/vectors/<invariant>.json` with
  `invariant` (kebab-case, equal to the file name), `rules` (required, at least one `BR-NN`
  or `FR-NN`), and `cases`, each `{name, input, valid, errorCode}`; `errorCode` is required
  when `valid` is false and forbidden when it is true, in kebab-case
  (`share-too-many-decimals`); case names are unique in a file.
- Q: How does the TypeScript prototype expose its invariants to the runner? → A: An explicit
  registry `web/src/domain/invariants.ts`: invariant name → `check(input)` returning
  `{valid: true}` or `{valid: false, errorCode}`. An entry only wraps the domain export the
  app itself uses (a schema or a function) and holds no rule logic of its own. The runner
  fails on a vector file without an entry and on an entry without a file. A backend mirrors
  the registry in its language.
- Q: How does the prototype hold fixed-precision decimals? → A: As strings with a pattern
  (`z.string().regex(...)` in `src/domain`, the frontend rule of ADR-0051) from P1;
  conversion and arithmetic (for example in integer thousandths) only at the edge of the UI.
  Integers and plain measurements stay numbers. Decimal inputs of vectors are strings.
- Q: Where do the cases of a rule live? → A: Only in its vector file. `af-prototype` moves
  a rule's cases out of the unit tests into the vector; unit tests keep computations, hooks
  and UI. A new case of a rule goes into the vector, never into a unit test.
- Q: Who checks that a vector file is well formed? → A: Two layers with different roles.
  The runner (vitest, ajv 8 as a dev dependency) validates every file against the canonical
  schema, checks registry parity and runs the cases, locally in `npm test`. A common script
  `scripts/ci/check_vectors.py` (managed, one step of the product's existing `Contract` CI
  job, also run locally) validates the same schema, that `invariant` equals the file name,
  unique case names, that every `rules` ID exists (`BR-NN` in `docs/domain-model.md`,
  `FR-NN` in the register) and, once `contracts/openapi.yaml` exists, that its
  `x-invariants` names and the vector files match in both directions.
- Q: What does a new product start with? → A: An empty `tests/vectors/` (its README only)
  and an empty registry; the runner passes with zero files. The runner's own test proves it
  fails on a wrong case, a malformed file and a parity break, with fixtures inside the `react`
  template (`web/src/test/`), because the `react` template cannot write to the product root
  and common cannot know the template's example domain.
- Q: How does P3 tie vectors to the contract? → A: `x-invariants: [<name>]` on the schema or
  property of `contracts/openapi.yaml` that enforces the rule, and a contract rule that an
  entry of a Problem Details `errors[]` carries `code` equal to the vector's `errorCode`.
  `af-derive-model` checks that every business rule that maps an input to valid or invalid
  has vectors, adds the missing ones (file and registry entry) and maps them. The contract
  rule "Decimals" becomes a string with a `pattern` (ADR-0051).
- Q: Which evals? → A: Extend `af-prototype` `en-build-story` (a vector for the maximum
  concentration, its registry entry, the decimal as a string); add an `af-prototype` case (a
  rule without a vector: the agent adds it) and an `af-derive-model` P3 case (missing
  vectors, `x-invariants`, a decimal becomes a string with a pattern). Run only new and
  changed cases in fresh fixture products and record them in `evals-results.md`.
- Q: Is a new ADR needed? → A: No. ADR-0016, ADR-0047 and ADR-0051 decide that vectors
  exist, where they live and how decimals look; the registry, the format and the check are
  decisions of this feature.

## User Scenarios & Testing *(mandatory)*

"User Story N" below is a scenario of this one issue (#140), as Spec Kit names it; it is not
a roadmap user story (GLOSSARY).

### User Story 1 - The prototype writes vectors with every rule it implements (Priority: P1)

An agent building a prototype user story (P1) implements a business rule in `web/src/domain/`
(a share between 0 and 100 with at most three decimals). Following `af-prototype`, it writes
`tests/vectors/<invariant>.json` with the rule's cases and error codes, registers the
invariant in `web/src/domain/invariants.ts`, and `npm test` runs the vectors against the
prototype.

**Why this priority**: Vectors that P1 does not write never exist; P3 and P4 have nothing to
check or pass (the gap found in the pilot).

**Independent Test**: in a fresh product (fixture state `p1`), the agent implements US-02
with `af-prototype`; the product has a vector file for the maximum concentration, its
registry entry, the decimal input as a string, and `npm test` passes.

**Acceptance Scenarios**:

1. **Given** a story whose FR fixes a limit, **When** the agent implements it with
   `af-prototype`, **Then** the plan names the vector file and the registry entry as layers,
   and the vector has valid and invalid cases with error codes.
2. **Given** a fixed-precision decimal in the story, **When** the agent writes the domain
   schema, **Then** the value is a string with a pattern and the vector's inputs are strings.
3. **Given** a domain rule with unit-test cases and no vector, **When** the agent works on
   that domain, **Then** it moves the cases into a vector file and registers the invariant.

---

### User Story 2 - The runner proves the prototype keeps every vector (Priority: P1)

A product with the `react` stack runs `npm test`: the runner validates each vector file
against the canonical schema, checks that the files and the registry name the same
invariants, and runs every case, asserting `valid` and `errorCode`, never a message.

**Why this priority**: Without a runner the vectors are documentation; with one, a rule that
changes without its vector fails at once, locally.

**Independent Test**: the template smoke runs the runner's own test, which feeds it fixtures
with a wrong case, a malformed file and a parity break and expects each to fail, and runs the
real runner over the product's empty `tests/vectors/`.

**Acceptance Scenarios**:

1. **Given** a vector case whose expected `errorCode` differs from the check's, **When**
   `npm test` runs, **Then** the test fails naming the file, the case and both codes.
2. **Given** a vector file that breaks the schema (no `rules`, `errorCode` on a valid case),
   **When** `npm test` runs, **Then** it fails naming the file and the schema error.
3. **Given** a vector file without a registry entry, or an entry without a file, **When**
   `npm test` runs, **Then** it fails naming the invariant.
4. **Given** a new product with no vectors, **When** `npm test` runs, **Then** it passes.

---

### User Story 3 - CI checks the vectors in any product, without a runner (Priority: P1)

The product's CI checks every vector file with a language-independent script in the common
layer: the schema, the file name, unique case names, that every cited rule exists and, after
P3, that the contract's `x-invariants` and the vector files match.

**Why this priority**: The vectors are a shared canon (ADR-0047): a product without the
`react` stack, and the backend in P4, rely on them being well formed and traced.

**Independent Test**: `scripts/tests/test_check_vectors.py` runs the script on temporary
products for each error and for a clean product; the `Init smoke` steps of core CI run it in
a fresh product.

**Acceptance Scenarios**:

1. **Given** a vector file citing `BR-07` that `docs/domain-model.md` does not define,
   **When** the check runs, **Then** it fails naming the file and `BR-07`.
2. **Given** a contract whose `x-invariants` names `share` and no `tests/vectors/share.json`,
   or a vector file the contract never names, **When** the check runs, **Then** it fails
   naming the invariant.
3. **Given** a product before P3 (no contract), **When** the check runs, **Then** it checks
   the files only and passes when they are well formed.
4. **Given** no `tests/vectors/` files, **When** the check runs, **Then** it passes and says
   there are no vectors.

---

### User Story 4 - P3 completes the vectors and maps them to the contract (Priority: P2)

At P3 `af-derive-model` checks that every business rule which maps an input to valid or
invalid has a vector file, adds the missing ones with their registry entries, marks the
enforcing schema or property of `contracts/openapi.yaml` with `x-invariants`, gives field
validation errors the vector's codes, and maps fixed-precision decimals to strings with a
pattern.

**Why this priority**: P3 is the last point where the prototype is the source of truth;
after it the contract is (ADR-0016), so the mapping must be complete before P4.

**Independent Test**: in a fresh product at P3 whose prototype has a rule without a vector
and a decimal held as a number, the agent derives the contract with `af-derive-model`; the
vector exists, the contract names it in `x-invariants`, the decimal is a string with a
pattern, and `check_vectors.py` passes.

**Acceptance Scenarios**:

1. **Given** a business rule with no vector file, **When** the agent derives the model,
   **Then** it adds the vector and the registry entry and reports them.
2. **Given** a share held as a number in the prototype, **When** the agent writes the
   contract, **Then** the property is `type: string` with a `pattern` and the difference is
   listed in the comparison with the prototype.
3. **Given** a derived contract, **When** `check_vectors.py` runs, **Then** every vector
   is named by an `x-invariants` and every name has a vector.

---

### Edge Cases

- A rule that is not an input → valid or invalid check (a lifecycle, a computed total shown
  with a status): `af-derive-model` records why it has no vector in its report; a computed
  value with a pass/fail outcome (a total within tolerance) is a vector whose input is the
  whole object.
- An input that breaks two conditions at once (`"-1.2345"`) would make the expected code
  depend on the order in which an implementation checks; an invalid case therefore breaks
  exactly one condition, and the skills and the README say so.
- The input of a case may be any JSON value (a string, an object, an array); the format
  constrains only the envelope.
- A file under `tests/vectors/` that is not `*.json` (the README) is ignored by both checks.
- An `x-invariants` value that is not a flow list of kebab-case names on one line
  (`x-invariants: [share]`) fails the check, a block-style YAML list included: the check
  reads the contract by line without a YAML parser, and the contract rules require the flow
  form.
- A vector file whose JSON does not parse fails both checks with the file name.
- `rules` citing an FR that is `deprecated` in the register fails the check.
- Two contract places naming the same invariant are allowed (request and response schema);
  parity is by name.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Core MUST define the vector file format as a JSON Schema in the common layer,
  copied by `factory init` to every product as `.factory/schemas/invariant-vectors.schema.json`
  (managed), with the fields, constraints and conditional `errorCode` of the Clarifications,
  optional `$schema` and `description` keys and no others, and at least one valid and one
  invalid case per file (a rule tested only on one side proves nothing about its boundary).
- **FR-002**: The common template MUST create `tests/vectors/README.md` that explains the
  format, the registry, decimals as strings, error codes and which stage writes, completes
  and passes the vectors.
- **FR-003**: Core MUST provide `scripts/ci/check_vectors.py` (managed to products) that
  fails, naming the file, on: a file that does not parse or breaks the schema; `invariant`
  not equal to the file name; duplicate case names; a `rules` ID not defined (`BR-NN` in
  `docs/domain-model.md`, `FR-NN` not deprecated in `docs/requirements/requirements.md`);
  and, when `contracts/openapi.yaml` exists, an `x-invariants` name without a file, a file
  no `x-invariants` names, or a malformed `x-invariants`.
- **FR-004**: The product's `Contract` CI job MUST run `check_vectors.py` as one more step.
- **FR-005**: The `react` template MUST contain an empty registry `src/domain/invariants.ts`
  with its types and a vitest runner over the product's `tests/vectors/*.json` that validates each file
  against the managed schema, checks registry parity both ways and asserts `valid` and
  `errorCode` for every case, reporting file, case and expected versus actual.
- **FR-006**: The `react` template MUST contain a test that runs the runner on fixtures and
  proves it fails on a wrong `valid`, a wrong `errorCode`, a malformed file and a parity
  break, and passes on a correct fixture and on zero files.
- **FR-007**: `af-prototype` (build) MUST require, for every business rule implemented in
  `src/domain/`, a vector file and a registry entry that wraps the export the app uses; the
  rule's cases live only in the vector; fixed-precision decimals are strings with a pattern;
  error codes are kebab-case and asserted instead of messages; its layer checklist names the
  vector and the registry, and its checks include `check_vectors.py`.
- **FR-008**: `af-derive-model` (derive) MUST check that every business rule mapping an input
  to valid or invalid has a vector, add missing vectors and registry entries, put
  `x-invariants` on the enforcing schema or property, and run `check_vectors.py` in its
  validation; its contract rules MUST state decimals as `type: string` with a `pattern`
  (ADR-0051), `x-invariants`, and `errors[].code` equal to the vector's `errorCode`.
- **FR-009**: `af-derive-model` (change) MUST keep the vectors and `x-invariants` in step when
  a change alters a rule's limits, precision or enumeration.
- **FR-010**: The evals of `af-prototype` and `af-derive-model` MUST cover the behaviour of
  FR-007 and FR-008 as listed in the Clarifications, and the new and changed cases MUST be
  run and recorded in `specs/140-invariant-vectors/evals-results.md`. The P3 case of
  `af-derive-model` is the existing `en-derive-ui`, extended: its prompt is the derivation
  itself and does not mention vectors, so a separate case would repeat the same run.
- **FR-011**: The register MUST gain FR-29 (`proposed`) through `af-requirements`, and
  `docs/tech.md`, `docs/structure.md` and the product docs sections that describe the
  common layer and the `react` package MUST name the vectors, the schema, the registry,
  the runner and the check.
- **FR-012**: The format, the check and the runner MUST NOT name another stack package
  (ADR-0047): the common schema and script never mention `react`, and the `react` runner
  reads the schema from the product path, not from a package.

### Key Entities

- **Vector file**: one invariant's cases; `invariant`, `rules`, `cases`, optional
  `description`.
- **Case**: `name`, `input` (any JSON value), `valid`, `errorCode` when invalid.
- **Registry**: the prototype's map from invariant name to its check.
- **`x-invariants`**: the contract's list of invariant names on the schema or property that
  enforces them (after P3).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: In the `af-prototype` build eval, the agent writes a vector and a registry
  entry for the story's rule without being told to, and the product's tests pass.
- **SC-002**: Each of the four failure fixtures makes the runner fail, and the correct
  fixture and an empty directory make it pass (6 of 6 outcomes as expected).
- **SC-003**: Every error kind of `check_vectors.py` has a test that fails on it, and a
  fresh product created by `factory init` passes it.
- **SC-004**: In the `af-derive-model` P3 eval, every business rule of the input kind ends
  with a vector named by `x-invariants`, and the decimal is a string with a pattern.
- **SC-005**: No file under `stacks/common/` names `react`, and no file of the vector feature
  under `stacks/react/` names `fastapi`.

## Assumptions

- The pilot formula-maker gets no core change before it finishes P3; its vectors come from
  its domain tests later (design vault F3.2).
- The pytest runner and the backend registry belong to the `fastapi` package (design vault
  F2.1b); the backend stack contract of ADR-0047 already requires a vector runner.
- `docs/domain-model.md` defines business rules as `BR-NN` rows in the conceptual format of
  `af-grilling`; a product without it can cite only FR IDs.
- The check reads `x-invariants` from `contracts/openapi.yaml` line by line with the standard
  library (the flow form above), and validates the vector files with a pinned JSON Schema
  validator run through `uv`, as `check_contract.py` runs its validator; products already
  install `uv` in the `Contract` job.
- A contract lint that rejects `type: number` for decimals (ADR-0051 candidate API policy) is
  a later feature.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #140 | issue, 2026-12-04 | the scope and the problem |
| ADR-0016 | "Prototype → model → contract", "Confirmation" | vectors P1 → P3 → P4 |
| ADR-0047 | Decision Outcome 3, 4, 6 | shared canons in common; packages never name each other; backend runner |
| ADR-0051 | Decision Outcome ("Frontend", "Vectors") | decimals as strings with a pattern |
| ADR-0024 | stack package contract | managed files, template copy into `directory` |
| ADR-0039 | 0.x contract changes | the P3 type change of decimals |
| FR-15, FR-28 | register, `accepted` | the stage skills this feature extends (unchanged) |
| NFR-09 | register | one API canon `contracts/openapi.yaml` |
| design vault review "Standard FastAPI i jego zapewnienie – strategia wdrożenia w core 2026-12-03" | "Krytyczna weryfikacja" item 9, "Etap 0" item 3 | the gap and the proposed format |
| https://github.com/json-schema-org/JSON-Schema-Test-Suite | README, 2026-12-04 | the pattern of language-independent test vectors |
