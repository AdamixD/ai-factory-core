# Feature Specification: Contract rules and data model fixes from the closing pilot

**Feature Branch**: `feat/440-contract-rules-data-model`

**Created**: 2026-12-10

**Status**: Draft

**Input**: Task #440, roadmap item T-57 of epic E7 (#379): the closing pilot's findings 8, 9, 10, 11
and 17 for `af-derive-model`'s contract rules and the data model convention. (8) a 422 for an
operation with a path or query parameter; (9) a change of only a column's comment and migrations;
(10) one data class or a list per column (GR-DATA-015); (11) `x-invariants` on an operation whose
rule reads stored state; (17) the version part of an `x-invariants`-only change of the canon.

## Clarifications

### Session 2026-12-10 (feature grilling, `af-grilling`; the coordinator answered as the maintainer's proxy)

- Q: Does a change of only a column's or table's comment (definition, logical name, data class)
  need a migration? → A: yes, checked (option A). A comment carries the data class, a compliance
  fact, so a database whose comments differ from the model is wrong, not cosmetic.
  `schema_compare` compares the comments of tables, columns and constraints, and on a difference
  prints the exact `COMMENT ON` statements, so a product's catch-up migration is copy and paste.
  Breaking for products (`!`, a `Breaking:` note naming the catch-up migration for report-service
  and formula-maker); it ships in core 0.4.0 with the breaking changes already on `develop`. The
  decision is ADR-0093 (`proposed`; ID reserved by the coordinator).
- Q: One data class per column, or a list? → A: a list (option B). The Class cell holds one or
  more classes, comma-separated; a single class is written as before (`personal`), which in
  `model.json` is a one-item list. `model.json`'s `data_class` becomes an array. Breaking for
  readers of `model.json`: the `Breaking:` note lists them, and every reader in core changes in
  this pull request.
- Q: Which version part does an `x-invariants`-only change of the canon move? → A: read by effect
  (option A). Until the backend is accepted, `0.x.y`: `x` for a breaking change, `y` for anything
  else; from `1.0.0`: major for a breaking change, minor for an addition, patch for a change no
  request or response shows (a description, a summary, `x-fr`, an `x-invariants` that names a rule
  the operation already enforced). An `x-invariants` that comes with a new refusal of input
  accepted before is a breaking change. The review axis `contract` says the same, in this pull
  request, since the two disagree today.
- Q: Where does the 422 for a parameter go? → A: listed on each operation with a path or query
  parameter (option A), and the rules name the pointer of a parameter's error: `/<parameter
  name>`, as the `fastapi` stack already sends it.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A derived canon declares the 422 of a parameter (Priority: P1)

A product derives its contract. Every operation with a path or query parameter declares a 422
problem response, so the backend's validation of the parameter (a malformed `uuid`, an integer
out of range, a value outside an enumeration, a missing required parameter) is in the canon and
gate 1 finds no undeclared status.

**Why this priority**: report-service's US-03 failed gate 1 on a `GET /<plural>/{id}` without a
422 (finding 8).

**Independent Test**: read `contract-rules.md` "Errors" and `af-derive-model` Derive step 6: both
require the 422 on such an operation and name the pointer `/<parameter name>`; the golden canon,
which already lists it, passes gate 1.

**Acceptance Scenarios**:

1. **Given** an operation with a path parameter `{itemId}`, **When** `af-derive-model` writes the
   canon, **Then** the operation lists `422` with core's `Problem`.
2. **Given** an operation with only query parameters (`limit`, `cursor`), **When** the canon is
   written, **Then** it lists `422` too.
3. **Given** an operation without parameters and without a body, **When** the canon is written,
   **Then** it lists no 422.
4. **Given** a parameter refused by the backend, **When** the problem is read, **Then** its
   `errors[]` entry has `pointer` `/<parameter name>` as the canon names the parameter.

---

### User Story 2 - A comment change of the model reaches the database (Priority: P1)

A product changes only a column's definition or data class. The generated `schema.sql` changes its
`COMMENT ON`; the schema comparison now fails until a migration sets the new comment, and its
message holds the statements to copy.

**Why this priority**: report-service's US-05 changed a class without a migration and the database
catalogue drifted from the model (finding 9); the class in the comment is what a database tool
reads.

**Independent Test**: unit tests of `schema_compare`'s comparison with a table, a column and a
constraint comment that differ; the template smoke and the golden run pass with unchanged models.

**Acceptance Scenarios**:

1. **Given** `schema.sql` whose column comment differs from the one the migrations leave, **When**
   `scripts/db_checks.py` (or `scripts/schema_compare.py`) runs, **Then** it fails, names the
   column, and prints a `COMMENT ON COLUMN … IS '…';` statement that sets `schema.sql`'s comment,
   with the statement that restores the old one for the downgrade.
2. **Given** a table or a foreign key constraint whose comment differs, **When** the comparison
   runs, **Then** it fails the same way with `COMMENT ON TABLE` or `COMMENT ON CONSTRAINT … ON …`.
3. **Given** a comment in `schema.sql` that the migrations never set (or the reverse), **When**
   the comparison runs, **Then** the statement sets it (or `IS NULL` removes it).
4. **Given** structural differences (a missing table or column), **When** the comparison runs,
   **Then** it reports them and compares comments only once the structure matches.
5. **Given** a migration that runs the printed statements, **When** the comparison runs again,
   **Then** it passes.

---

### User Story 3 - A column can hold several data classes (Priority: P1)

A column holds a trade secret about a person. The data model lists both classes, and every
generated output carries both.

**Why this priority**: report-service's US-05 had to pick one class for such a column (finding
10).

**Independent Test**: `scripts/tests/test_data_model.py`: a model with `personal, confidential`
passes and generates `Class: personal, confidential.` and `"data_class": ["personal",
"confidential"]`; invalid lists fail as format errors of the Class cell.

**Acceptance Scenarios**:

1. **Given** a Class cell `personal, confidential`, **When** the lint runs, **Then** it passes,
   the DDL comment ends with `Class: personal, confidential.` and `model.json` has
   `"data_class": ["personal", "confidential"]`.
2. **Given** a Class cell `personal`, **When** the outputs are generated, **Then** the DDL comment
   is unchanged (`Class: personal.`) and `model.json` has `["personal"]`.
3. **Given** a Class cell `–`, **When** the outputs are generated, **Then** the comment has no
   class and `model.json` has `[]`.
4. **Given** a Class cell with an unknown class, a class twice, `–` beside a class, `personal`
   beside `special`, or classes out of the catalogue's order, **When** the lint runs, **Then** it
   reports a format ERROR naming the column and the cell.
5. **Given** the generated `model.json`, **When** it is validated against
   `data-model.schema.json`, **Then** it passes.

---

### User Story 4 - A rule over stored state is named on its operation (Priority: P2)

A business rule reads stored state (a number unique among stored rows, a transition from a
stored status), and the request may have no body. The contract rules let the operation itself
carry `x-invariants`, as the checks already accept.

**Why this priority**: formula-maker's T-09 had to name such a rule on the operation, which the
rules did not mention (finding 11).

**Independent Test**: read `contract-rules.md` "Invariants" and `af-derive-model` Derive step 7:
the operation is an allowed place, with the 409 that carries the vector's `errorCode`.

**Acceptance Scenarios**:

1. **Given** a rule that only the stored state decides, **When** the canon names it, **Then** the
   rules allow `x-invariants` on the operation, and say its refusal is a 409 whose `code` is the
   vector's `errorCode`.
2. **Given** a rule over the request's own values, **When** the canon names it, **Then** it stays
   on the schema or property that enforces it.

---

### User Story 5 - The canon's version part is unambiguous (Priority: P2)

An author adds only `x-invariants` to the canon. The contract rules and the review axis give the
same version part.

**Why this priority**: formula-maker released such a change as a patch while review read it as a
minor (finding 17).

**Independent Test**: read the "Version" row of `contract-rules.md`, `af-derive-model` Change
step 4 and `axis-contract.md` item 2: they say the same for 0.x and from 1.0.0.

**Acceptance Scenarios**:

1. **Given** a 0.x canon and a change that only adds `x-invariants` for a rule the operation
   already enforced, **When** the version is bumped, **Then** the rules and the review axis want
   `y` (`0.3.1` → `0.3.2`).
2. **Given** a 1.0.0+ canon and the same change, **When** the version is bumped, **Then** both
   want a patch.
3. **Given** an `x-invariants` that comes with a new refusal of input accepted before, **When**
   the version is bumped, **Then** both read it as a breaking change.
4. **Given** a 0.x canon and an added optional field, **When** the version is bumped, **Then**
   both want `y`, and review does not ask for `x`.

### Edge Cases

- A comment with a quote (`user''s`): the printed statement doubles the quote, so it runs as
  printed.
- A product whose database has no comments at all (an old baseline without `COMMENT ON`): every
  comment is reported, and one migration with all the printed statements fixes it.
- A comment on an index or a type: the DDL writes none; the comparison covers tables, columns and
  constraints of schema `public`, and `alembic_version` is left out.
- A model in the previous format (legacy marker): its lint keeps one class; it migrates to the
  current format before any change (the format reference), so it never holds a list.
- A Class cell `special, confidential`: allowed (`special` already implies personal data).
- A parameter in a header or cookie: the contract rules declare none besides the bearer token;
  nothing changes for them.
- An operation that already lists 422 for its body: one 422 serves both.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The "Errors" row of `contract-rules.md` MUST require a `422` with core's `Problem` on
  every operation with a path or query parameter, and MUST name the pointer of a parameter's error
  `/<parameter name>`; `af-derive-model` Derive step 6 MUST say it adds that 422.
- **FR-002**: `schema_compare.py` MUST compare the comments of tables, columns and constraints in
  schema `public` between `schema.sql` and the migrations, once the structure matches, and on a
  difference MUST fail with each object named and print the `COMMENT ON` statements that set
  `schema.sql`'s comments (upgrade) and those that restore the migrations' (downgrade), quotes
  doubled, `IS NULL` for a missing comment.
- **FR-003**: `db_checks.py`, the `fastapi` stack's `tech.md` section, `af-fastapi` and
  `af-derive-model` Change step 6 MUST say that a comment-only change of the model needs a
  migration from P4 (ADR-0093).
- **FR-004**: The Class cell MUST accept one or more classes of `personal`, `special`,
  `confidential`, comma-separated in that order, or `–` alone; the lint MUST report an ERROR for
  an unknown class, a repeated class, `–` with a class, `personal` with `special`, or a wrong
  order.
- **FR-005**: The DDL comment MUST end with `Class: <class>[, <class>…].`, unchanged for one class;
  `model.json`'s `data_class` MUST be an array of classes (`[]` for `–`), and
  `data-model.schema.json` MUST describe it so.
- **FR-006**: GR-DATA-015, the data model format's Class row and the review axis `data` MUST
  describe the list and how one class is written; every generated copy MUST be regenerated, and
  every `model.json` in core (fixtures, golden, eval fixtures) MUST be regenerated or updated.
- **FR-007**: The "Invariants" row of `contract-rules.md` and `af-derive-model` Derive step 7 MUST
  allow `x-invariants` on the operation for a rule over stored state, refused with 409 whose `code`
  is the vector's `errorCode`.
- **FR-008**: The "Version" row of `contract-rules.md`, `af-derive-model` Change step 4 and item 2
  of `axis-contract.md` MUST give the same version parts: 0.x `x` breaking and `y` otherwise; from
  1.0.0 major, minor, patch with the annotation-only changes (including `x-invariants` for a rule
  already enforced) as patch; an `x-invariants` with a new refusal MUST be read as breaking.
- **FR-009**: ADR-0093 (`proposed`) MUST record the decisions on comments and data classes, with
  an index row in `docs/adr/README.md`; `docs/` MUST be updated in the same pull request, and
  roadmap row T-57 set to `done`.

### Key Entities

- **Data class**: the sensitivity of a column's values: `personal`, `special` (GDPR art. 9),
  `confidential` (a business secret); a column has none, one or several.
- **Database comment**: the `COMMENT ON` text of a table, a column or a foreign key constraint,
  generated from the model into `schema.sql` and set in the database by migrations.
- **Canon version**: `info.version` of `contracts/openapi.yaml`, `0.x.y` until the backend is
  accepted, semantic from `1.0.0`.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A comment-only change of the model fails the schema comparison until a migration
  sets it, and the printed statements make it pass unchanged (unit tests; template smoke).
- **SC-002**: A column with two classes passes the lint and reaches the DDL and `model.json` with
  both (unit tests).
- **SC-003**: The contract rules, `af-derive-model` and the review axis give one answer for the
  version part of each of the four changes of User Story 5 (read).
- **SC-004**: The golden run and the template smoke of the `fastapi` stack pass with the new
  comparison.

## Assumptions

- report-service and formula-maker each may have comments in their databases that differ from
  `schema.sql`; the comparison tells them after the sync, and the `Breaking:` note says what to do.
- Product sync regenerates `docs/generated/data-model/` (the package and `model.json`), so the
  products' packages change shape without a change of their own model.
- No reader outside core is known to read `model.json` (data architects use the CSV files and the
  diagrams); the `Breaking:` note names the change anyway.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #440 | issue body, 2026-12-09 | findings 8, 9, 10, 11, 17, scope and acceptance |
| T-57 | `docs/roadmap.md`, E7 | the roadmap item |
| ADR-0039 | accepted | data model changes at any stage; the contract's version from 1.0.0 |
| ADR-0050 | accepted | contract gates (gate 1 compares the declared statuses) |
| ADR-0068 | accepted | the data model convention, the DDL's comments, `model.json` |
| ADR-0074 | accepted | what is breaking for products |
| ADR-0093 | proposed in this pull request | comments in the comparison, a list of data classes |
| FR-29, ADR-0016 | `docs/requirements/requirements.md` | invariant vectors and `x-invariants` |
| FR-42 | `docs/requirements/requirements.md` | the data model convention and its guardrails |
| `t57-grilling-round1.md` | coordinator's notes folder, 2026-12-10 | the grilling's options and costs |
| AdamixD/ai-factory-report-service#31, #36 | pilot pull requests | findings 8, 9, 10 |
| AdamixD/ai-factory-formula-maker#89 | pilot pull request, review R2-1 | findings 11, 17 |
