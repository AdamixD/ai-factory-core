---
status: accepted
date: 2026-12-02
decision-date: 2026-12-02
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0025
---
# ADR-0038 Data model levels – a conceptual domain model, a logical data model and generated DDL

## Context and Problem Statement
ADR-0025 derives the data at P3: `docs/domain-model.md` (concepts,
relationships and lifecycles "in prose or a Mermaid diagram",
`skills/af-grilling/references/product-level.md`) → `docs/data-model.md` (a
logical relational model,
`skills/af-derive-model/references/data-model-format.md`) →
`contracts/openapi.yaml`. Three gaps showed up in the review of 2026-12-01:

- the domain model has no fixed format, so the conceptual level (entities,
  cardinalities, verb phrases, owners of the data) is optional and unchecked;
- the review axis `data` asks for personal data to be marked
  (`skills/af-code-review/references/axis-data.md` point 4), but the data model
  format has no place for it;
- nothing produces a physical model before the backend stack (P4), so a data
  architecture team cannot review the model in its own tool (erwin Data Modeler,
  which reads DDL but not Mermaid or Markdown).

Which levels does a product model, in which format, who writes each and when, and
how do modelling tools read them?

## Decision Drivers
- Readable for the product owner and data architects; rendered by GitHub; read by
  every agent (ADR-0008).
- A widely used notation shared by the repository and the modelling tools.
- Every rule a format sets is checked by a machine or a named review step
  (ADR-0010).
- One owner per format: the skill that first writes the file owns its format
  (ADR-0022); paths other skills and checks already read stay stable.
- The repository is the source of truth (ADR-0025).

## Considered Options
1. Three levels: the conceptual model in `docs/domain-model.md` with a fixed
   format, the logical model in `docs/data-model.md`, DDL generated from it and
   checked in CI; Mermaid crow's foot
2. Two levels without generated DDL (DDL only from migrations at P4)
3. The logical model in DBML, the conceptual model in Mermaid

## Decision Outcome
Chosen option: "1", because it adds the conceptual level and a tool-readable
physical file without a new notation, and the generator turns the logical format
into checked rules.

- **Levels and paths.** `docs/domain-model.md` is the conceptual model: a Mermaid
  `erDiagram` of concepts without attributes, a Concepts table (definition from
  the GLOSSARY, system of record, stored or referenced, lifecycle), a
  Relationships table (verb phrase in both directions, cardinality on each side),
  business rules `BR-NN` and lifecycles in Mermaid `stateDiagram-v2`.
  `docs/data-model.md` is the logical model: a Relationships table (both phrases,
  cardinality, delete rule), per table a logical name and definition, the concept
  it implements, and columns with type, null, key, constraint, data class
  (`personal`, `special`, `confidential`), meaning and origin.
  `docs/generated/schema.sql` is PostgreSQL DDL generated from the logical model,
  with logical names, meanings, data classes and relationship phrases in
  `COMMENT ON`. The paths of the two Markdown files do not change.
- **Notation.** Crow's foot (Information Engineering) in Mermaid at both levels;
  names are GLOSSARY terms, singular, without abbreviations except `ID`, `URL`,
  `VAT`.
- **When.** Product grilling (P0b, `af-grilling`) writes the conceptual model:
  concepts, relationships with phrases and cardinalities, systems of record,
  business rules. P3 (`af-derive-model`) completes it from the accepted
  prototype and the sources and derives the logical model and the DDL; a gap is
  still a question for the maintainer, never an invention (ADR-0025).
- **Formats.** The conceptual format lives in `af-grilling`'s references, the
  logical format in `af-derive-model`'s references (ADR-0022); no separate
  standard file repeats them.
- **Generator.** `scripts/data_model_ddl.py` (standard library) is a managed file
  in products. CI `Data model` runs it with `--check`: format errors, unknown
  types or keys, a foreign key without a relationship row or to a column that is
  not a key, cardinality against nullability, reserved words, a missing meaning,
  and a `schema.sql` that differs from the output.
- **Modelling tools.** The repository is the source of truth: a change made in a
  tool comes back as a change of the Markdown models, never as an edited
  `schema.sql`. Data architects SHOULD review the model from `schema.sql` at the
  P3 gate; for erwin Data Modeler: Reverse Engineer from the script (Logical/Physical,
  PostgreSQL), and derive the conceptual model in erwin from the logical one.

### Consequences
- Good: the conceptual model exists before the prototype and is reviewable by the
  product owner and data architects.
- Good: personal data, meanings and relationship phrases are recorded once and
  carried into the DDL and the modelling tools.
- Good: the logical model's rules are enforced by a check, not only by review.
- Bad: P0b grilling asks more (cardinalities, owners of data); product sessions
  get longer.
- Bad: the logical tables gain two columns and a relationships table; the format
  is heavier to write.
- Bad: a new managed script and CI check to maintain; erwin's reading of
  `COMMENT ON` is assumed, not tested (the maintainer accepted the assumption on
  2026-12-02).
- Bad: skills, evals and fixtures that read or write `docs/domain-model.md` and
  `docs/data-model.md` change in the implementing feature (`af-grilling`,
  `af-derive-model`, `af-requirements`, `af-roadmap`, `af-code-review` axis
  `data`, `docs/tech.md`, `docs/structure.md`, the file class `data`); there a new
  requirement replaces FR-16 (FR-16 `deprecated (→ FR-NN)`, principle III).

### Confirmation
- CI `Data model` and its unit tests (`scripts/tests/`); the managed file in the
  Init smoke.
- Review axis `data`: the conceptual model's rules that no check covers (concept
  exists, definitions equal the GLOSSARY, business rules cited).
- The pilot (F1.11) writes the conceptual model at P0b and passes `Data model` at
  P3.

## Pros and Cons of the Options

### 1. Three levels, generated DDL, Mermaid
- Good: one notation for the repository and the tools; GitHub renders it.
- Good: the DDL gives data architects their tool's view before the backend.
- Bad: a generator to maintain; Mermaid labels a relationship from one side only,
  so the second phrase lives in a table.

### 2. Two levels, DDL only from migrations
- Good: nothing new to maintain before P4.
- Bad: no tool-readable model until the backend; the logical format stays
  checked only by review.

### 3. DBML for the logical model
- Good: an existing parser and `dbml2sql` (Apache-2.0).
- Bad: GitHub does not render DBML; rare in enterprise data teams; replaces the
  current format.

## More Information
- Accepted by the maintainer on 2026-12-02 after the decision merged as
  `proposed` in #78 (issue #77); implementation follows in a later feature.
- Related: FR-16, ADR-0008, ADR-0010, ADR-0022, ADR-0024, ADR-0025; review axis
  `data`; issue #77.
- Refines ADR-0025 (the conceptual model is written at P0b, completed at P3); does
  not supersede it.
- Research and draft in the maintainer's vault: "Standard modeli danych – notacje,
  formaty i erwin 2026-12-01" and "std-data-model Modele danych" (a working
  generator and an example, executed on PostgreSQL 16.2).
- erwin Data Modeler 15.x documentation: conceptual models derive logical ones and
  back (https://bookshelf.erwin.com/bookshelf/public_html/15.0/Content/Release%20Notes/Feature%20Tour/Conceptual%20Modeling.html);
  Reverse Engineer from a PostgreSQL script
  (https://bookshelf.erwin.com/bookshelf/public_html/15.0/Content/User%20Guides/erwin%20Help/Reverse_Engineering_Options_PostgreSQL.html).
