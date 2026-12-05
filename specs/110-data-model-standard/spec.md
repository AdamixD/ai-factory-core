# Feature Specification: Data model standard – conceptual and logical formats, generated DDL and the change mode

**Feature Branch**: `feat/110-data-model-standard`

**Created**: 2026-12-02

**Status**: Draft

**Input**: Issue #110: implement ADR-0038 (accepted) and the part of ADR-0039 (accepted) planned
for this feature: the change mode of `af-derive-model` (P3–P5) and the router's kind of work
"model change". Cites FR-05, FR-16, FR-18, FR-22, FR-26, NFR-08, NFR-09; ADR-0010, ADR-0016,
ADR-0022, ADR-0024, ADR-0025, ADR-0028, ADR-0030, ADR-0033, ADR-0038, ADR-0039.

## Clarifications

### Session 2026-12-02 (maintainer, decision cards; feature grilling)

- Q: Which example domain do the two formats use? → A: rental-desk (equipment rental), the
  example of the maintainer's draft whose DDL was executed on PostgreSQL 16.2, for both the
  conceptual and the logical format; late-fee-service stays the example of a product that
  stores nothing. No formula-maker term appears in a format (the pilot's domain, spec 087).
- Q: Does core CI execute the generated DDL on a real PostgreSQL? → A: Yes: a core job runs
  the generator on the logical format's example and applies the result to PostgreSQL 16 in a
  service container, with a few assertions. Products get only `--check` (no database), as
  ADR-0039 keeps PostgreSQL in CI for the backend stack.
- Q: Does CI `Data model` check the conceptual model too? → A: No. It checks the logical
  model and `schema.sql` (ADR-0038); the conceptual rules (a table's concept exists, a
  definition equals the GLOSSARY, business rules are cited) stay with review axis `data`.
- Q: Where do the formats live? → A: The conceptual format in
  `skills/af-grilling/references/domain-model-format.md`, the logical format in
  `skills/af-derive-model/references/data-model-format.md` (replaced); no separate standard
  file (ADR-0038, ADR-0022).
- Q: What does `Data model` do in a product without a data model? → A: Before P3 there is no
  `docs/data-model.md`: the check passes and says so; a `schema.sql` without the model fails. A
  model that states `No stored entities: <reason>.` has no tables and no `schema.sql`.
- Q: Which part of ADR-0039 is in this feature? → A: The change mode of `af-derive-model`
  (allowed P3–P5; the three kinds of type change named in grilling; `docs/data-model.md` →
  `schema.sql` → contract and its version; the migration and the data check named for the
  plan from P4) and the router kind "model change". Boundary validation, expand/contract
  migrations, the narrowing check, the contract major rule from `1.0.0` and the CI comparison
  of migrations with `schema.sql` belong to the backend stack (F2.1); review axis `data`
  names expand/contract and the narrowing check as what a change of production data needs.
- Q: How is FR-16 replaced? → A: Through `af-requirements`: one change request and a new FR
  that covers the three levels, the generated DDL, the check and the change mode; both
  `proposed`, FR-16 unchanged until the maintainer accepts the change request.

## User Scenarios & Testing *(mandatory)*

"User Story N" below is a scenario of this one roadmap item (issue #110), as Spec Kit names it;
it is not a roadmap user story (GLOSSARY).

### User Story 1 - Product grilling writes a conceptual model in a fixed format (Priority: P1)

After product grilling (P0b) the product owner and data architects read one conceptual model:
concepts with GLOSSARY definitions and their system of record, relationships with a verb
phrase in both directions and a cardinality on each side, business rules `BR-NN` and
lifecycles.

**Independent Test**: review of `skills/af-grilling/references/domain-model-format.md` and
`product-level.md`; the fixture domain models follow the format; the eval `pl-first-plan` of
`af-roadmap` still passes.

**Acceptance Scenarios**:

1. **Given** product grilling settles concepts and relationships, **When** the agent writes
   `docs/domain-model.md`, **Then** it has the diagram without attributes, `## Concepts`,
   `## Relationships`, `## Business rules` and `## Lifecycles` in that order.
2. **Given** a relationship whose cardinality the sources do not state, **When** grilling runs,
   **Then** the cardinality is a question for the maintainer, never a default.

### User Story 2 - P3 derives a logical model and generated DDL that CI checks (Priority: P1)

At P3 `af-derive-model` completes the conceptual model, writes the logical model with
relationships, data classes, meanings and origins, and generates `docs/generated/schema.sql`;
CI `Data model` rejects a model that breaks the format or a `schema.sql` that is not the
generator's output.

**Independent Test**: `python3 -m unittest scripts.tests.test_data_model_ddl`; the core job
applies the example's DDL to PostgreSQL 16; the eval `en-derive-ui` of `af-derive-model`.

**Acceptance Scenarios**:

1. **Given** the logical format's example, **When** the generator runs, **Then** it writes DDL
   that PostgreSQL 16 executes: 4 tables, a comment on every table and column, 3 foreign keys
   with the relationship phrases, and a check that rejects an unknown status.
2. **Given** a model with a reserved word as a name, a row with the wrong number of cells,
   `length` on an integer, a foreign key to a column that is not a single-column key, a
   foreign key without a relationship row, `set null` on a column that is not nullable, a
   cardinality that disagrees with the nullability, a missing meaning or an unknown type,
   **When** `--check` runs, **Then** it fails naming the table and column.
3. **Given** a `schema.sql` edited by hand, **When** `--check` runs, **Then** it fails and says
   to regenerate.
4. **Given** a product before P3 (no `docs/data-model.md`), **When** `--check` runs, **Then** it
   passes; **Given** `No stored entities` and no tables, **Then** it passes without
   `schema.sql`.
5. **Given** a new product, **When** `factory init` runs, **Then** it has
   `scripts/data_model_ddl.py`, the CI job `Data model`, and `docs/generated/schema.sql` in
   file class `data`.

### User Story 3 - A model change after P3 has one path and one owner (Priority: P1)

When a column, type, key or relationship changes after P3, the router names the kind "model
change", and `af-derive-model` in change mode updates the logical model, regenerates the DDL,
updates the contract and its version, and names the migration and the data check the plan
needs; before P3 it refuses and names `af-prototype`.

**Independent Test**: the evals `en-change-p4` and `pl-change-before-p3` of `af-derive-model`
and `en-model-change` of `af-factory`.

**Acceptance Scenarios**:

1. **Given** a product at P4 and a request to turn a free-text column into an enumeration,
   **When** `af-derive-model` runs in change mode, **Then** `docs/data-model.md` and
   `schema.sql` change together (`Data model` passes), the contract changes with a version bump
   by its rule, and the reply names the migration and the one-off check of existing rows.
2. **Given** a product at P2 and a request to change a field's type, **When** the agent is
   asked, **Then** it writes no data model and names `af-prototype` (types live in the
   prototype's schemas before P3).
3. **Given** a product at P4 and a request that changes a type, **When** the router classifies
   it, **Then** it names "model change" and the path `af-grilling` → (`af-requirements` only
   when an FR or NFR changes) → `af-derive-model` (change) → the full path on `feat/`.

### User Story 4 - Review, roadmap and requirements follow the levels (Priority: P2)

Review axis `data` checks the data class column, the change safety by ADR-0039 and the
conceptual rules no check covers; `af-roadmap` passes P3 only with the logical model, a
passing `Data model` and a valid contract; a change request updates the conceptual model in its
format; FR-16 is replaced by a new requirement.

**Independent Test**: review of `axis-data.md`, `af-roadmap`, `af-requirements`;
`python3 scripts/ci/check_doc_ids.py`; the eval `en-gate-p4-refusal` of `af-roadmap`.

**Acceptance Scenarios**:

1. **Given** a column holding personal data with Class `–`, **When** axis `data` reviews it,
   **Then** it reports P1.
2. **Given** a type change of data already in production without expand/contract steps (or a
   narrowing change without the one-off check), **When** axis `data` reviews it, **Then** it
   reports P1.
3. **Given** a product at P3 with a contract but no `docs/data-model.md`, **When** `af-roadmap`
   is asked to move to P4, **Then** it stays at P3 and names `af-derive-model`.
4. **Given** the register, **Then** FR-16 is `deprecated (→ FR-NN)` only after the maintainer
   accepts the change request; until then the new row and the change request are `proposed`.

### Edge Cases

- A self-referencing relationship (a table whose foreign key names the same table): allowed.
- A role-named foreign key (`returned_by_customer_id`): its constraint is
  `fk_<child>_<parent>_<role>`.
- A composite unique key: `UK(<col>, <col>)` on every member; a member without it fails.
- A `1..n` minimum of children: not enforceable in DDL; the comment states the cardinality and
  the application enforces it.
- A regular expression with a bar: written `\|` in the cell, a literal `|` in the DDL.
- A generated name longer than 63 characters: fails (PostgreSQL truncates silently).
- Computed values: not in the DDL.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `af-grilling` MUST hold the conceptual format in
  `references/domain-model-format.md` and product grilling MUST write `docs/domain-model.md`
  in it (ADR-0038).
- **FR-002**: `af-derive-model`'s `references/data-model-format.md` MUST define the logical
  format of ADR-0038 (Relationships table, logical name and definition, `Concept:` line,
  columns with Class, Meaning and Origin, naming rules, the generated DDL and the modelling
  tools), with a neutral example.
- **FR-003**: `scripts/data_model_ddl.py` (standard library) MUST generate
  `docs/generated/schema.sql` from `docs/data-model.md` and, with `--check`, fail on the
  format errors of ADR-0038 and on an outdated or orphan `schema.sql`; it MUST pass when
  there is no data model or nothing is stored.
- **FR-004**: Products MUST receive the script as a managed file and the CI job `Data model`;
  file class `data` MUST include `docs/generated/schema.sql`.
- **FR-005**: Core CI MUST run the script's unit tests and apply the example's DDL to
  PostgreSQL 16; the Init smoke MUST check the managed script, the job and the file class.
- **FR-006**: `af-derive-model` MUST, at P3, complete the conceptual model, write the logical
  model and generate the DDL; in change mode (P3–P5) MUST change the logical model,
  regenerate the DDL, update the contract and its version, and name the migration and the
  data check from P4; before P3 MUST refuse and name `af-prototype` (ADR-0039).
- **FR-007**: The router MUST know the kind "model change" with its path (ADR-0039).
- **FR-008**: Review axis `data` MUST check the Class column (point 4), the change safety of
  ADR-0039 (point 5) and the conceptual rules no check covers.
- **FR-009**: `af-roadmap` MUST pass P3 → P4 only with `docs/data-model.md`, a passing `Data
  model` and a valid contract; `af-requirements` MUST update the conceptual model in its
  format after a change request.
- **FR-010**: The evals and fixtures of `af-derive-model`, `af-factory`, `af-roadmap`,
  `af-requirements` and `af-code-review` MUST use the new formats; new evals cover the change
  mode, its refusal before P3, the router kind and the P3 gate.
- **FR-011**: FR-16 MUST be replaced through one change request with a new FR, both
  `proposed`.
- **FR-012**: `docs/tech.md`, `docs/structure.md`, the product template's `docs/structure.md`
  and the GLOSSARY MUST name the levels, the generated file and the check.

### Key Entities

- **Conceptual model** (`docs/domain-model.md`): concepts, relationships, business rules,
  lifecycles.
- **Logical model** (`docs/data-model.md`): tables, columns, keys, constraints, data classes.
- **Generated DDL** (`docs/generated/schema.sql`): PostgreSQL 16 with comments.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The new and changed evals pass.
- **SC-002**: All unit tests and the checks of `AGENTS.md` pass; CI is green, including the
  PostgreSQL job.
- **SC-003**: The formula-maker pilot can write its conceptual model at P0b and pass `Data
  model` at P3 without editing a skill.

## Assumptions

- erwin Data Modeler reads `COMMENT ON` from a PostgreSQL script (accepted by the maintainer as
  an assumption on 2026-12-02, ADR-0038); not tested here.
- Products run `python3` 3.10 or later (the other managed checks need the same).

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #110 | 2026-12-02 | scope |
| ADR-0038 | accepted 2026-12-02 | levels, formats, generator, check, modelling tools |
| ADR-0039 | accepted 2026-12-02 | change mode, router kind, change safety, scope split with F2.1 |
| ADR-0025, ADR-0022, ADR-0024 | accepted | stages, format owners, contract canon |
| FR-16 | register | replaced requirement |
| "std-data-model Modele danych" | maintainer's vault, draft 0.2.0, 2026-12-02 | format rules, example, generator verified on PostgreSQL 16.2 |
| "Standard modeli danych – notacje, formaty i erwin" | maintainer's vault, 2026-12-01 | notation, erwin reverse engineering |
| https://www.postgresql.org/docs/16/sql-keywords-appendix.html | read 2026-12-02 | reserved key words |
| https://www.postgresql.org/docs/16/sql-syntax-lexical.html#SQL-SYNTAX-IDENTIFIERS | read 2026-12-02 | 63-byte identifier limit |
