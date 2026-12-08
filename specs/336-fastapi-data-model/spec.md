# Feature Specification: The `fastapi` stack and its golden slice in the data model convention (US-32)

**Feature Branch**: `feat/336-fastapi-data-model`

**Created**: 2026-12-08

**Status**: Draft

**Input**: Issue #336 (roadmap US-32, epic E4 #277, a sub-issue of #312): the `fastapi` stack follows the
data model convention of ADR-0068 / FR-42 end to end – the domains' PostgreSQL types in models and
migrations (including `bytea`, #309), a data-layer helper that resolves the authenticated principal to
a user row and fills the audit columns, a system user seeded by the baseline migration, and the golden
slice rewritten in the convention so `golden.py run` passes and the legacy marker added by #312 is
gone before v0.3.0.

## Clarifications

### Session 2026-12-08 (decisions taken in US-29's grilling, handed over to this feature)

- Q (C2): What does the API call identifiers and columns? → A: `id` for the resource's own public
  identifier (`<table>_uid`), `<parent>Id` for a reference (named after the foreign key
  `<parent>_key`, holding the parent's public identifier), every other column its name in camelCase;
  the stack maps them.
- Q (Q10): How are the audit columns filled? → A: a data-layer helper resolves the authenticated
  principal (OIDC subject, US-15) to a row of the user table (insert on first sight, natural key
  `subject_id`, AK1) and fills `audit_create_by_app_user_key`, `audit_update_by_app_user_key` and
  `audit_update_ts`; in the DDL the `*_ts` audit columns have `DEFAULT now()`, the user columns no
  default, identity keys are `GENERATED ALWAYS` (a seed uses `OVERRIDING SYSTEM VALUE`).
- Q (Q11): Who is the first user? → A: the baseline migration seeds a system user (key 1, its audit
  columns reference itself).
- Q (D2): Where do the `af-fastapi` eval fixtures move? → A: here, into the convention.

### Session 2026-12-08 (feature grilling; the maintainer's answers relayed by the coordinating session)

- Q (G1): Where does the audit helper live and how is it wired? → A: a managed module
  `api/app/core/audit.py` (core-owned, refreshed by product sync like `auth.py`): a session
  `before_flush` hook fills the audit columns of every row that has them (both user columns on insert;
  the update user and `audit_update_ts = now()` on update); a request binds its principal to the
  session through a dependency (an audited session) and the user key is resolved once per session;
  an audited write without a bound principal fails loudly; jobs use an explicit system session. The
  prefix and user table default to `audit` and `app_user`; a product with other values sets them once
  in its own `app/core/db.py`, and a managed test compares them with
  `docs/generated/data-model/model.json`.
- Q (G2): Who creates a user row on first sight, and what is the system user? → A: the system user
  (key 1, `subject_id` = `system`) creates and last updates a first-sight row; a token whose subject is
  `system` is refused; every other column of the user table is nullable or has a default, checked by
  `scripts/baseline_migration.py` and by the helper, each naming the column.
- Q (G3): Do audit columns appear in the API? → A: not in the golden contract: `Item` loses
  `created_at`, the list is ordered by the identity key (insertion order); a product may expose the
  audit timestamps under the C2 rule (`auditCreateTs`); no new rule.
- Q (G4): Does the golden slice ship its model package? → A: yes: `docs/generated/data-model/` (11 CSV
  files, `model.json`, both SVG diagrams); the overlay writes a `data-model:` block (name `Golden`,
  schema `golden`) into the product's `.factory/factory.yaml`; `golden.py` runs the three data model
  `--check` steps and two new mutations (a `_key` name in the contract → GR-DATA-013; a hand-edited
  package file → GR-DATA-012).
- Q (G5): The golden model and the decimal precision? → A: `app_user` (master: `app_user_key`,
  `subject_id` AK1); `category` (master, exposed: `category_key`, `category_uid` AK2,
  `category_name` AK1, `icon_bin` Binary nullable); `item` (master, exposed: `item_key`, `item_uid` AK2,
  `category_key` FK, `item_name` AK1, `note_desc` nullable, `share_pct` Percent range 0..100,
  `attribute_json` Structure nullable); the API's `Item` is `{id, categoryId, itemName, noteDesc,
  sharePct}`; `icon_bin` and `attribute_json` stay out of the API; operation ids and the path
  variable in camelCase. `share_pct` uses core's Percent domain (`numeric(38,18)`); the three-decimal
  limit stays at the API (`Percent3`, the share vectors, ADR-0051); the template's `decimals.py`
  normalises a database `Decimal` before matching the pattern.
- Q (coordination): The format example's `app_user.user_name` is `NOT NULL`, which G2 forbids for a
  fastapi product. → A: this pull request makes it nullable in the rental-desk example of
  `af-derive-model` and regenerates what depends on it; the pull request names the files.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The golden slice proves a convention model end to end (Priority: P1)

Core's maintainer changes the `fastapi` stack and runs the golden slice. The slice is a model in the
one convention – surrogate keys, public identifiers, table kinds, generated audit columns, a user
table – with its generated `schema.sql`, package and diagrams, a baseline migration, models, a
contract that never names a surrogate key, and an API that identifies items by their public
identifier. Every gate passes, and every mutation fails the check that should catch it, including two
new data model mutations.

**Why this priority**: the golden slice is the proof that a `fastapi` product can pass every gate; until
it is in the convention, v0.3.0 cannot ship and track C (T-29, T-30, US-26, US-27) cannot start.

**Independent Test**: `python3 stacks/fastapi/golden/golden.py run <product>` on a product made by
`factory init --stack fastapi` exits 0 and reports every check `ok` and every mutation `caught`.

**Acceptance Scenarios**:

1. **Given** the golden slice laid over a fresh `fastapi` product, **When** `golden.py run` runs,
   **Then** the data model checks (DDL, package, diagrams), ruff, format, mypy, import layers, tests,
   vectors, database checks and contract gates pass.
2. **Given** the slice, **When** a property named `itemKey` is added to the contract, **Then** the
   contract check fails naming GR-DATA-013.
3. **Given** the slice, **When** a file of `docs/generated/data-model/` is edited by hand, **Then** the
   package check fails naming GR-DATA-012.
4. **Given** the slice, **When** an item is created through the API, **Then** the response carries `id`
   (the item's public identifier) and `categoryId` (the category's public identifier) and no surrogate
   key value.
5. **Given** the golden model, **When** it is read, **Then** it carries no legacy marker.

---

### User Story 2 - A product's writes record who made them (Priority: P1)

A product's developer writes a service that inserts or changes rows of tables with audit columns. They
take the audited session in the service; the helper records the caller's user row as creator and last
updater and the time of the last change, creating the user row the first time the caller writes. A
write that forgot to bind a caller fails at once instead of storing a wrong or empty creator.

**Why this priority**: every table of the convention except subtypes has audit columns that are
`NOT NULL`; without the helper no product can write a row.

**Independent Test**: on PostgreSQL, a session bound to a new subject inserts a row: one user row
appears (created by the system user), the row's creator and updater are that user; an update by
another subject changes only the updater and the update time; an unbound write raises an error
naming the audited session.

**Acceptance Scenarios**:

1. **Given** an audited session for a subject seen for the first time, **When** it inserts a row with
   audit columns, **Then** a user row with that subject exists, created and last updated by the system
   user, and the inserted row's create and update user columns hold its key.
2. **Given** a row created by user A, **When** user B changes it, **Then** its update user is B, its
   update time is the transaction's time, and its create user and time are unchanged.
3. **Given** a session without a bound principal, **When** it flushes a row with audit columns,
   **Then** the flush fails with an error that names the audited session and the system session.
4. **Given** a token whose subject is `system`, **When** an audited write runs, **Then** it is refused.
5. **Given** two requests of a new subject at once, **When** both write, **Then** exactly one user row
   exists for the subject.
6. **Given** a job, **When** it writes through the system session, **Then** its rows are attributed
   to the system user.

---

### User Story 3 - The first migration seeds the system user (Priority: P1)

A product derives its model and runs `scripts/baseline_migration.py`. The baseline is the frozen
`schema.sql` followed by the system user's row; the identity of the user table continues after it.
A user table with a column the seed cannot fill is refused before any file is written.

**Why this priority**: the audit columns of the user table reference the user table; without a first
row no write can be attributed.

**Independent Test**: write a baseline from a convention `schema.sql`, upgrade an empty database, and
find the system user with key 1 referencing itself; the next inserted user gets key 2.

**Acceptance Scenarios**:

1. **Given** a model with a user table, **When** the baseline is written and applied, **Then** the
   user table holds the system user (key 1, subject `system`, its audit user columns 1) and the next
   generated key is 2.
2. **Given** a user table with another `NOT NULL` column without a default, **When** the baseline is
   requested, **Then** it is refused naming the column and the rule (nullable or a default).
3. **Given** a model without audit columns, **When** the baseline is written, **Then** it holds no seed.
4. **Given** a user table without `subject_id` under a unique key of its own, **When** the baseline
   is requested, **Then** it is refused naming `subject_id` and the unique key.
5. **Given** the baseline of the golden model, **When** Squawk lints it, **Then** it reports nothing
   (the inversion-entry indexes and foreign keys are on tables created in the same migration).

---

### User Story 4 - The stack and its skill describe the convention (Priority: P2)

An agent building a `fastapi` slice reads `af-fastapi` and the stack's sections of `docs/tech.md` and
`docs/structure.md`. They describe models with the domains' types, the surrogate key and the public
identifier, the audit helper, the API names of C2 and the system user; the skill's evals run on
fixtures in the convention.

**Why this priority**: a product agent follows the skill; an outdated skill reproduces `uuid` keys and
`created_at` columns that the lint now rejects.

**Independent Test**: no text of `af-fastapi`, `stacks/fastapi/sections/` or the eval fixtures shows a
`uuid` primary key `id`, a `created_at` column or a snake-case contract property; each eval fixture's
model passes `data_model_ddl.py --check` and `data_model_package.py --check` on the golden product.

**Acceptance Scenarios**:

1. **Given** `af-fastapi`, **When** an agent reads "Models and migration", **Then** it finds the domain
   → SQLAlchemy type table, the identity and public identifier columns, the audit helper and the API
   names.
2. **Given** the eval fixtures `unit-column` and `discount`, **When** their model is checked, **Then**
   it follows the convention and its `schema.sql` is the generator's output.

---

### Edge Cases

- A product whose `data-model.audit-prefix` or `user-table` is not the default and whose
  `app/core/db.py` was not changed: the managed test fails naming both values and the file to change.
- A product made before this release (its `db.py` has no audit constants): the helper uses the
  defaults.
- A table without audit columns (a subtype): the hook leaves it alone.
- A row loaded and flushed without a change: no update is stamped.
- The system user missing (a database not migrated by the baseline): the first-sight insert fails with
  an error naming the baseline migration.
- A `Decimal` read from `numeric(38,18)` with trailing zeros (`12.345000000000000000`, `0E-18`): it
  is returned as `12.345` and `0`.
- A model with a user table but no audit columns on any table: no seed and no hook work.
- `schema.sql` with identity columns: the schema comparison also compares identity (always or by
  default), so a migration that writes a plain `bigint` key fails.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001 (audit helper)**: A managed module `api/app/core/audit.py` MUST fill the audit columns of
  every ORM row that has them on flush (create and update user on insert; update user and update time
  on a changed row), from a principal bound to the session by an audited-session dependency or from
  the system user by a system session; a flush of such a row without either MUST fail naming both.
- **FR-002 (user resolution)**: The helper MUST resolve a principal to the user table's key by
  `subject_id`, inserting the row on first sight (created and last updated by the system user) without
  a duplicate under concurrency; it MUST refuse the subject `system`, fail when the system user is
  missing, and refuse a user table with another `NOT NULL` column without a default, naming it.
- **FR-003 (configuration)**: The audit prefix and user table MUST default to `audit` and `app_user`,
  be overridable in the product's `app/core/db.py`, and a managed test MUST fail when they differ from
  `docs/generated/data-model/model.json`.
- **FR-004 (system user seed)**: `scripts/baseline_migration.py` MUST append the system user's row
  (key 1 by `OVERRIDING SYSTEM VALUE`, subject `system`, its audit user columns 1) to the baseline of a
  model with audit columns, advance the identity past it, and refuse (writing nothing) a user table
  that has another `NOT NULL` column without a default, naming the column, or that lacks
  `subject_id` under a unique key of its own (AK1: the system user and the helper find a user by
  its subject).
- **FR-005 (schema comparison)**: `scripts/schema_compare.py` MUST also compare identity columns
  (presence and `ALWAYS` / `BY DEFAULT`); `scripts/db_checks.py` MUST pass Squawk on a baseline of the
  convention.
- **FR-006 (decimals)**: The template's decimal string type MUST accept a database `Decimal` of any
  scale whose value matches the pattern once trailing zeros are removed, and serialise it without them.
- **FR-007 (golden model)**: The golden slice's `docs/data-model.md` MUST be the model of G5 in the
  convention without the legacy marker; `schema.sql`, the package and the diagrams MUST be the
  generators' output for configuration name `Golden`, schema `golden`.
- **FR-008 (golden code and contract)**: The golden models MUST use the domains' types (`bigint`
  identity, `uuid` with `gen_random_uuid()`, `varchar(n)`, `numeric(38,18)`, `jsonb`, `bytea`,
  `timestamptz` with `now()`), the services the audited session; the contract MUST name `id`,
  `categoryId`, `itemName`, `noteDesc`, `sharePct` (camelCase operation ids, path variable `itemId`) and
  no surrogate key; the baseline migration MUST be `baseline_migration.py`'s output.
- **FR-009 (golden runner)**: `golden.py` MUST write the `data-model:` block into the product's
  configuration, run `data_model_ddl.py --check`, `data_model_package.py --check` and
  `data_model_diagram.py --check`, and include the mutations GR-DATA-013 (a `_key` property in the
  contract) and GR-DATA-012 (an edited package file); existing mutations MUST keep catching their gate.
- **FR-010 (skill, sections, evals)**: `af-fastapi`, `stacks/fastapi/sections/tech.md` and
  `structure.md` MUST describe the domain types, the keys, the audit helper, the system user and the C2
  API names; every `af-fastapi` eval fixture and expectation MUST match the golden slice in the
  convention (`unit-column` and `discount` models included).
- **FR-011 (format example)**: The rental-desk example of `af-derive-model`'s format MUST make
  `app_user.user_name` nullable, and every file generated from that example MUST be regenerated.
- **FR-012 (stack registration)**: `stacks/fastapi/stack.yaml` MUST list the managed audit module and
  its test, and the template smoke MUST pass.

### Key Entities

- **User table** (`app_user` by default): one row per caller subject plus the system user; referenced
  by every audit user column.
- **System user**: the first row of the user table, subject `system`, the creator of first-sight users
  and the actor of jobs.
- **Audited session**: a database session bound to one principal for the length of a request.
- **Golden slice**: core's reference `fastapi` product overlay: model, package, contract, code, tests.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: `golden.py run` reports 0 failed checks and 0 uncaught mutations, with 3 more mutations
  than before (18 in all: GR-DATA-013, GR-DATA-012 and an identity drift), and checks the models of
  the `af-fastapi` eval fixtures.
- **SC-002**: 0 occurrences of `Format: legacy` in `stacks/` and `skills/af-fastapi/`.
- **SC-003**: The template smoke of stack `fastapi` passes.
- **SC-004**: Every acceptance scenario of user stories 2 and 3 has a test that runs on PostgreSQL in
  the template or golden tests.
- **SC-005**: 0 contract properties, parameters or path variables of the golden contract and the eval
  fixtures' contracts name a surrogate key, in snake or camel case.

## Assumptions

- Products run PostgreSQL 16 (ADR-0055); `gen_random_uuid()` and identity columns are built in.
- The OIDC principal's `subject` is stable per caller (US-15); applications with client credentials
  are callers like users.
- Squawk tolerates indexes and foreign keys on tables created in the same migration (verified in US-29
  on the service-order fixture's DDL); this feature verifies it on the golden baseline.
- The golden contract keeps version `1.0.0` despite its renamed properties: `golden.py` lays it
  over a fresh product as that product's first canon, so no consumer ever saw the earlier names and
  gate 2 compares it only with itself; the eval fixtures stay `1.1.0` on top of it.
- formula-maker migrates after v0.3.0 (AdamixD/ai-factory-formula-maker#60); no product repository
  changes here.
- The generators of US-29/US-30 (`scripts/data_model*.py`) and GR-DATA are not changed; a fix this
  feature needs there is agreed with the coordinating session first.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #336 | issue body, 2026-12-08 | scope of US-32 |
| #312 | US-29, merged as #348 | the convention, generators, GR-DATA, the legacy marker |
| #309 | issue body | `bytea` in ORM and migrations |
| FR-42 | `docs/requirements/requirements.md` | the requirement this feature completes |
| ADR-0068 | accepted 2026-12-08 | the convention, the public identifier, audit columns |
| ADR-0039 | the model as the source; expand/contract | baseline migration as a frozen copy |
| ADR-0045 | OIDC resource server | the principal the helper resolves |
| ADR-0050, ADR-0051 | the canon; decimals as strings | contract gates, `Percent3` |
| ADR-0055 | PostgreSQL 16 | types, identity, `gen_random_uuid()` |
| US-29 spec | `specs/312-data-model-package/spec.md`, Clarifications | decisions C2, Q10, Q11, D2 |
| Feature grilling | 2026-12-08, the maintainer via the coordinating session | G1–G5 above |
