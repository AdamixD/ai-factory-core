---
status: accepted
date: 2026-12-10
decision-date: 2026-12-10
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0039, ADR-0068
---
# ADR-0093 Database comments follow the model through migrations, and a column holds a list of data classes

## Context and Problem Statement
The data model convention (ADR-0068) generates `docs/generated/schema.sql` with `COMMENT ON` for
every table, column and foreign key constraint: the logical name, the definition, the data class,
the validation rule and the business rules. The baseline migration of the `fastapi` stack is a
frozen copy of that file, so the database starts with the model's comments. After it, the schema
comparison (ADR-0039, `schema_compare.py`) compares tables, columns, keys, checks and indexes, but
no comment, and the database checks leave comment operations out of `alembic check` on purpose.

The closing pilot found two gaps (#440, findings 9 and 10):
- report-service's US-05 changed only a column's definition and class: `schema.sql` changed its
  `COMMENT ON`, nothing asked for a migration, and the database's catalogue drifted from the
  model. A database tool that reads `pg_description` for retention or masking sees the old class.
- a column there held a trade secret about a person; the Class cell takes one value of `–`,
  `personal`, `special`, `confidential`, so the column had to drop one of the two classes.

Does a comment-only change of the model need a migration, and how many data classes does a
column hold?

## Decision Drivers
- The data class is a compliance fact (GR-DATA-015): wherever it is written, it must be right.
- `docs/data-model.md` stays the only source; the database and the package follow it (ADR-0068).
- A check fails only on what a script can see for certain (ADR-0058, ADR-0074); a product's fix is
  mechanical.
- One class written as before: existing models stay valid.

## Considered Options
1. Comments are compared: the schema comparison fails on a comment the migrations did not set and
   prints the statements; a column holds a list of classes.
2. Comments stay out of the comparison by rule (the database's comments are informative); one
   class per column with a precedence (`special` before `personal` before `confidential`).
3. Comments are compared but a difference only warns; a list of classes with `model.json` keeping
   a single `data_class` and adding `data_classes`.

## Decision Outcome
Chosen option: "1", because a database that holds the model's comments must hold the current
ones, and a column that is both personal and secret needs both rules. Decided on 2026-12-10 in the
feature grilling of #440 (Q1 and Q2), answered by the coordinating session as the maintainer's
proxy; awaiting the maintainer's acceptance.

1. **Comments are part of the schema.** The `fastapi` stack's `schema_compare.py` compares the
   comments of tables, columns and constraints in schema `public` between the database built from
   `schema.sql` and the one the migrations build, once tables, columns, keys, checks and indexes
   are equal. On a difference it fails, names each object and prints the `COMMENT ON` statements
   of the migration that sets `schema.sql`'s comments (upgrade) and restores the earlier ones
   (downgrade), ready for `op.execute`. From P4 a change of only a comment (a logical name, a
   definition, a class, a rule) needs that migration; `af-derive-model` names it among the
   migrations the plan needs. Models still repeat no comment: `alembic check` keeps leaving
   comment operations out.
2. **A column holds a list of data classes.** The Class cell is `–`, or one or more of
   `personal`, `special`, `confidential`, comma-separated in that order; `special` already marks
   personal data, so it never stands beside `personal`. One class is written alone, as before. The
   lint reports any other cell as a format error. The DDL comment ends with `Class: <class>[,
   <class>].`, unchanged for one class. `model.json`'s `data_class` is an array of classes, `[]`
   for none and a one-item list for one (`data-model.schema.json`); `model.json`'s `format` rises
   to 2, since the field changes its type, and the diagram script reads format 2 only.

### Consequences
- Good: the database's catalogue tells the same classes and definitions as the model; a tool
  reading it is right.
- Good: a catch-up migration is copied from the failure; no product writes `COMMENT ON` by hand.
- Good: no class is lost for a column of several; existing models and their DDL do not change.
- Bad: breaking for products (ADR-0074, a stricter check and a changed generated shape): a product
  whose database comments differ from `schema.sql` fails its database checks after the sync until
  it adds one migration; `model.json` changes shape for any reader. Core 0.4.0 carries the note.
- Bad: every later definition or class edit costs a small migration.

### Confirmation
- `stacks/fastapi/managed/api/tests/test_gates.py`: the comment comparison, its statements and
  their effect on a real database (marked `db`).
- `scripts/tests/test_data_model.py` and `test_data_model_package.py`: the Class lists, their
  format errors, the DDL comment and `model.json`.
- The `fastapi` template smoke and the golden run pass with the comparison.

## Pros and Cons of the Options

### 1. Compared, with a list
- Good: no drift; the class is complete.
- Bad: breaking once for products with drift; a migration for every comment edit.

### 2. Out by rule, one class
- Good: nothing breaks; no migration for a wording change.
- Bad: the database's comments drift without a sign, and the class written there is the one
  tools read; a column loses a class.

### 3. Warned, with two fields
- Good: not breaking; drift visible.
- Bad: a warning on every pull request is ignored; two fields in `model.json` say one thing.

## More Information
- Refines ADR-0068 (the DDL's comments and `model.json` of its convention) and ADR-0039 (what the
  migrations must produce).
- Related: GR-DATA-015, FR-42, ADR-0074; roadmap T-57; spec `specs/440-contract-rules-data-model/`
  (Clarifications, 2026-12-10).
- Evidence: AdamixD/ai-factory-report-service#36 (US-05).
