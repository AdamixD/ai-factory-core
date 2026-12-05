---
status: accepted
date: 2026-12-05
decision-date: 2026-12-05
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0055 PostgreSQL as the default product database

## Context and Problem Statement
PostgreSQL is already assumed in core, but no ADR decides it:
- ADR-0038 generates `docs/generated/schema.sql` as PostgreSQL 16 DDL from the logical
  model, and core CI `Data model` applies it to `postgres:16.16` pinned by digest
  (`docs/tech.md`, FR-28);
- ADR-0039 compares the schema after migrations with `schema.sql` on an empty PostgreSQL;
- ADR-0047 switches on a `compose` file in the common glue when a product has both `ui`
  and `api`; the ORM, the migration tool and their checks are chosen when the `fastapi`
  stack package (ADR-0048) is built.

No product runs a database yet. The pilot product formula-maker is a prototype on mocks,
and its CI `Data model` runs only `--check` on the logical model. Its backend (P4) will be
the first to write, delete and lock real rows, and the pilot will check exactly that
(vault F3.9: types, atomic writes, concurrent approvals, permanent records, migrations).

Which database do products use, in which version, how is it tested, and which data rules
does the database itself enforce?

## Decision Drivers
- One set of checks and one body of agent knowledge (DDL generator, migration linter,
  schema comparison, the stack skill) instead of one per database.
- Tests find data defects only if `numeric`, transactions, row locks, constraints and
  triggers behave as in production.
- Data rules must survive a bypass of the API: SQL run by hand, a script, a second service.
- CI cost: the database runs only in a `db` job with path filters.
- An open licence and a managed service at the cloud provider.

## Considered Options
1. PostgreSQL 16 for every product that stores data; tests on a real PostgreSQL; the
   database enforces data rules as well as the API.
2. PostgreSQL only in the `fastapi` stack package; other stacks choose their own database.
3. PostgreSQL in production, SQLite in fast tests.
4. PostgreSQL, with data rules enforced only by the API (keys and `NOT NULL` in the
   database).

## Decision Outcome
Chosen option: "1", because the logical model and `schema.sql` do not depend on the
stack, so one database gives one set of checks for every product, and only a real
PostgreSQL in tests can show how data is written, deleted and locked.

1. **Scope**: every product that stores data uses PostgreSQL, whatever its stack (a later
   `node` package included). Another database needs a new ADR.
2. **Version**: major version 16, pinned in core: the CI image by digest, the `compose`
   file and the DDL generator. Upgrading the major version is a separate core change that
   reaches products through sync, after checking the versions the target hosting offers.
3. **Tests**: integration and repository tests always run on a real PostgreSQL of the
   pinned version (`compose` locally, the `db` job in CI); no SQLite or in-memory
   substitute. Domain unit tests run without a database.
4. **Data rules in the database too**:
   - invariants that a schema can express (uniqueness, ranges, required parents) are in
     `schema.sql` as `UNIQUE`, `CHECK` and foreign keys with the delete rule from
     `docs/data-model.md`;
   - records the model marks as permanent (for example an approved formula version in
     formula-maker) are protected in the database: the application role has no `DELETE`
     on the table, or a trigger rejects `UPDATE` and `DELETE`; the feature's `plan.md`
     names the mechanism and its test;
   - rules that depend on the user (roles, separation of duties) stay in the API.
5. **Schema**: `schema.sql` from the logical model stays the truth about the database
   (ADR-0038, ADR-0039); migrations must produce the same schema.

Out of scope: the ORM (chosen when the `fastapi` stack package is built), production hosting and
backups, and the job queue of report-service (a table in PostgreSQL or a broker, decided
in that product).

### Consequences
- Good: one DDL generator, one migration linter and one schema comparison for all products.
- Good: tests catch defects in `numeric` types, transactions, locks and constraints
  before production.
- Good: permanent records survive a bypass of the API.
- Bad: every product that stores data needs Docker locally and a `db` job in CI.
- Bad: protecting records in the database makes data migrations harder: a migration that
  must touch them lifts the protection on purpose, and that path needs its own test.
- Bad: a product that would fit another kind of database (document, analytical) has to
  go through an ADR.

### Confirmation
- The `fastapi` stack package: `compose` and the `db` job on PostgreSQL 16 pinned by
  digest, the comparison of the migrated schema with `schema.sql`, and a check that
  tests do not use SQLite.
- Review axis `data`: a permanent record in `docs/data-model.md` without protection in
  the database, or an invariant kept only in code when the schema could express it, is a
  finding.
- Pilot: formula-maker's data-layer check (vault F3.9) passes on PostgreSQL.

## Pros and Cons of the Options

### 1. PostgreSQL 16 everywhere, real database in tests, rules in the database too
- Good: matches what core already has (ADR-0038, `postgres:16.16` in CI).
- Good: independent of the stack; a later `node` package inherits the same checks.
- Good: tests show the real behaviour of the database.
- Bad: CI cost and Docker; harder data migrations with protected records.

### 2. PostgreSQL only in the `fastapi` package
- Good: a narrower decision now.
- Bad: the DDL generator and the data model are shared by all stacks, so a second
  database means a second generator and a second set of checks.
- Bad: the decision returns with the first `node` product.

### 3. SQLite in fast tests
- Good: faster local tests without Docker.
- Bad: another dialect: `numeric`, `FOR UPDATE`, triggers and constraints behave
  differently or not at all, so defects appear only in the `db` job or in production.

### 4. Rules only in the API
- Good: simpler schema and migrations.
- Bad: SQL by hand, a script or a second service bypasses the rules on permanent records.

## More Information
- Related: ADR-0038, ADR-0039, ADR-0047, ADR-0048, FR-28.
- Migrated from vault:ADR-0027 (accepted in the vault on 2026-12-05). Grilling answers:
  scope all products; version 16 with a separate upgrade; always a real PostgreSQL in
  tests; the database enforces data rules too.
- Accepted by the maintainer on 2026-12-05 ("Akceptuję core ADR-0055") after the decision
  merged as `proposed` in #160 (issue #158); the acceptance also fixes the deferred review
  finding R1-1 of #158 (#159).
