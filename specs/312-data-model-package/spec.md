# Feature Specification: One erwin-compatible data model convention and the generated model package (US-29)

**Feature Branch**: `feat/312-data-model-package`

**Created**: 2026-12-08

**Status**: Draft

**Input**: Issue #312 (roadmap US-29, epic E4 #277; sub-issues #315 `bigint` and #309 binary
type): every product's logical data model `docs/data-model.md` follows one erwin-compatible
convention; a managed generator writes the erwin Web Portal export package (11 CSV files and
`model.json`) to `docs/generated/data-model/`; a lint whose rules are the new guardrails
`GR-DATA-NNN` checks the model in CI `Data model` and, for the API's identifiers, in CI
`Contract` (FR-42, CR-009, ADR-0068).

## Clarifications

### Session 2026-12-08 (feature grilling; the maintainer, relayed verbatim by the coordinating session)

- Q: What does the column table of a table section look like? → A: `| Column | Domain | Null |
  Key | Validation rule | Constraint | Class | Definition | Origin |`. The logical name is not
  written: it is derived from the physical name by expanding each word through the
  abbreviation list and Title Case (`mfr_name` → `Manufacturer Name`). Datatypes come only
  from the domain; `Meaning` becomes `Definition`; `Validation rule` names a rule of
  `## Validation rules` or `–`; `Constraint` keeps `length`, `range`, `>`/`>=`/`<`/`<=`,
  `pattern`, `check:` and `rule:` within the domain's limits.
- Q: Key cell and constraint names? → A: Key cell `PK`, `AK<n>` (members in column order:
  AK1.1, AK1.2, …), a bare `FK` (the parent, type and columns come from `## Relationships`
  only), comma-separated; `UK` is gone. Names: `pk_<table>`, `ak<n>_<table>` (unique),
  `if<n>_<table>` (inversion-entry index), `fk_<parent>_<child>[_<role>]` in lower case – the
  same name as the relationship's Physical Name in the package –, `ck_<table>_<column>`.
- Q: Which domain catalogue does core ship? → A: a neutral catalogue with PostgreSQL physical
  types: Surrogate Key `_key` `bigint` (identity on a primary key), Public Identifier `_uid`
  `uuid` (generated), Hash Key `_hash` `bigint`, Identifier `_id` `varchar(100)`, Entity
  Number `_num` `varchar(200)`, Code `_code` `varchar(20)`, Name `_name` `varchar(200)`,
  Description `_desc` `varchar(4000)`, Text `_txt` `text`, Value `_val` `varchar(4000)`, Flag
  `_flag` `boolean`, Sequence Number `_seq_num` `bigint`, Quantity `_qty`, Percent `_pct`,
  Ratio / Factor `_ratio` and Amount `_amt` `numeric(38,18)`, Date `_date` `date`, Timestamp
  `_ts` `timestamp with time zone`, Structure `_json` `jsonb`, Binary `_bin` `bytea`. No
  `Number`, `Numeric Identifier`, `Indicator` or `Datetime`, so every suffix belongs to exactly
  one domain (a lint check: no two domains share a suffix). Every integer is `bigint` (#315).
  A column never overrides a domain's length or precision; a product adds a domain instead.
- Q: Which abbreviations? → A: core's managed list holds only the words of the domain suffixes
  plus `uom`, `mfr`, `assoc`, `max` and `min`; a product adds its own through configuration;
  the lint: a word that has an abbreviation is always abbreviated.
- Q: A binary type (#309)? → A: domain `Binary`, suffix `_bin`, PostgreSQL `bytea`, logical
  `BLOB`; a SHOULD that large content lives outside the row.
- Q: How does a table say its kind, subject areas, exposure and subtype role? → A: a separate
  line under the definition: `Kind: <kind> · Subject areas: <A>[, <B>]`, optional
  `· Exposed: yes`; a subtype adds `· Supertype: <table> · Discriminator value: <value>`, a
  supertype `· Discriminator: <column> (exclusive|inclusive)`. The `Concept:` line stays.
- Q: Which keys does the `data-model:` block of `.factory/factory.yaml` hold? → A: all optional
  with neutral defaults: `name`, `schema`, `audit-prefix` (`audit`), `user-table`
  (`app_user`), `domains`, `abbreviations`, `export` (`file-name`, `mart-path`, `er360-path`,
  `created-by`, `created-on` – default empty, never the clock –, `latest-version`) and
  `entity-defaults` (`scd-type`, `refresh-period`, `released-on-production`).
- Q: How are validation rules written? → A: `## Validation rules`, one `### <Rule Name>` per
  rule, a line `List – <definition>` or `Range <min>..<max> – <definition>`, and for a list a
  table `| Value | Display name |`.
- Q: How does the Relationships table change? → A: it gains a `Type` column (`identifying`,
  `non-identifying`, `subtype`), the foreign key may list several columns, the cardinality
  keeps core's notation (plus `1 : 0..1` for subtypes) and maps mechanically to the export's
  words.
- Q: User table and audit columns? → A: a model whose tables have audit user columns defines
  the user table named in configuration (`app_user` by default); the `fastapi` stack gets a
  data-layer helper that fills the audit columns from the authenticated principal, in US-29.
- Q: The `fastapi` golden slice? → A: rewritten in the convention in US-29.
- Q (coordination, 2026-12-08): one pull request or two? → A: two: this one (#312) for the
  convention, generator, package, lint, policy and CI; US-32 (a sub-issue of #312) for the
  `fastapi` stack helper and the golden slice rewrite, with a temporary legacy marker in the
  golden slice between the two.
- Q: Which GR-DATA rules, at which level? → A: as proposed: 13 MUSTs (GR-DATA-001 to 013), each
  one deterministic check, and 5 SHOULDs (GR-DATA-014 to 018).
- Q: Computed values? → A: their field table uses `Domain` instead of `Type`; they stay out of
  the package.
- Q (fact, no decision): who writes the legacy marker? → A: the product, in a
  documentation-only pull request before it syncs the release; the sync never writes it
  (ADR-0068 point 11; issue #312's scope line is corrected).

### Session 2026-12-08 (clarify; the maintainer, relayed by the coordinating session)

- Q: How is a PostgreSQL physical datatype written in the package's Columns.csv? → A: the type
  name in upper case as schema.sql writes it, length and scale in their own columns, `N/A` when
  unused (`VARCHAR`, `200`, `N/A`; `NUMERIC`, `38`, `18`).
- Q: What does the API call a resource's public identifier? → A: `id` for the resource's own
  public identifier and `<parent>Id` for a reference; the stack maps `id` to `<table>_uid`; and a
  check fails when two columns of an exposed table map to the same API name (an Identifier
  `vendor_id` next to a reference `vendorId`) – folded into GR-DATA-010 to keep the numbering.
- Q (coordination): the US-32 issue? → A: #336, a sub-issue of #312; US-30 is #337.
- Q (D1): `policies/README.md` ("Split") makes a domain of more than ten rules one file per rule,
  which the generator cannot read yet; what about GR-DATA's 18 rules? → A: one
  `policies/data-model/POLICY.md` now; a follow-up Task teaches the generator the per-rule
  layout and splits the domain with unchanged IDs and output (T-34, #344, outside v0.3.0); the
  deviation is knowingly deferred and named in the pull request.
- Q (D2): eval fixtures still write a model in the previous format; where do they move? → A: this
  pull request rewrites the af-roadmap fixture's model and adapts the af-code-review data defects
  M1 and M2 (T032); the two `af-fastapi` fixtures move with US-32.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A data modelling team receives the model package it publishes (Priority: P1)

A product team writes `docs/data-model.md` in the one convention. On every change the
generator writes `docs/generated/data-model/`: the 11 CSV files of the erwin Web Portal
export, named `<Model>_<Part>.csv`, with the export's headers, column order, value vocabulary
and byte format, and `model.json`. The data modelling team reads the files with the tools they
use for their own exports, without conversion. CI `Data model` regenerates the package and
fails when a committed file differs.

**Why this priority**: the package is what the maintainer wants every product with a data model
to deliver (CR-009); everything else in this feature serves it.

**Independent Test**: generate the package from the service-order fixture; compare every file's
header line, byte format and value vocabulary with the reference export's; change one
committed file by one byte and see CI `Data model` fail.

**Acceptance Scenarios**:

1. **Given** a model in the convention, **When** the generator runs, **Then** it writes exactly
   the 11 CSV files and `model.json`, every CSV in UTF-8 without BOM, comma separated, quoted
   only where a value holds a comma, a quote or a line break, LF between records and no
   newline after the last record.
2. **Given** the same model and configuration, **When** the generator runs twice on different
   days, **Then** the output is byte-identical (no clock, no randomness).
3. **Given** a committed package, **When** a file in it is edited by hand or the model changes
   without regeneration, **Then** `--check` fails naming the file and GR-DATA-012.
4. **Given** a column of domain `Name`, **When** the package and `schema.sql` are generated,
   **Then** the column's physical datatype is the same in both (`varchar(200)`).

---

### User Story 2 - The model is designed by checked guardrails (Priority: P1)

A product's agent or developer writes the model. The lint rejects what the convention forbids
– wrong names, missing or wrong keys, a column without a domain or with the wrong suffix, an
unabbreviated word, hand-written audit columns, a master table without AK1, an inline list, an
unused or duplicated validation rule, a missing or placeholder definition, non-ASCII
punctuation, a broken subtype group, an exposed table without exactly one public identifier –
each with a message naming the GR-DATA rule ID. Rules that need judgement are SHOULDs that
review axis `data` and `af-derive-model` cite.

**Why this priority**: the guardrails are what make the package worth reading (ADR-0068
points 7 and 8); without them the export repeats the defects of real exports.

**Independent Test**: one test per GR-DATA MUST, named with its ID, feeds a minimal model that
breaks only that rule and asserts the error naming the ID; the fixture passes with no error.

**Acceptance Scenarios**:

1. **Given** a column `order_number` of domain `Entity Number`, **When** the lint runs, **Then**
   it fails with GR-DATA-005 (`number` has the abbreviation `num`).
2. **Given** a master table without an `AK1` member, **When** the lint runs, **Then** it fails
   with GR-DATA-007.
3. **Given** a column that writes `enum(...)`, **When** the lint runs, **Then** it fails with
   GR-DATA-008 and names the validation-rule section as the fix.
4. **Given** a table definition with an em dash or curly quotes, **When** the lint runs,
   **Then** it fails with GR-DATA-009.
5. **Given** a violation of a SHOULD (a quantity without a unit-of-measure sibling), **When**
   the lint runs, **Then** it prints a WARN naming the rule and exits successfully.

---

### User Story 3 - Internal keys never reach the API (Priority: P1)

A table whose rows the API exposes says `Exposed: yes` and carries exactly one public
identifier `<table>_uid`. The contract identifies resources by it; CI `Contract` fails when a
property, parameter or path variable of `contracts/openapi.yaml` carries the name of a
surrogate-key column of the model, in snake or camel case.

**Why this priority**: a sequential key is guessable and leaks volumes (ADR-0068 point 3); a
leak is a security defect that review alone cannot guarantee.

**Independent Test**: with the fixture's `model.json`, a contract with a path parameter
`serviceOrderKey` fails CI `Contract` with GR-DATA-013; the same contract with
`serviceOrderUid` passes.

**Acceptance Scenarios**:

1. **Given** an exposed table without a `_uid` column, or with two, **When** the lint runs,
   **Then** it fails with GR-DATA-010.
2. **Given** a `_uid` column on a table that is not exposed, **When** the lint runs, **Then**
   it fails with GR-DATA-010.
3. **Given** a contract property `service_order_key` or `serviceOrderKey`, **When** CI
   `Contract` runs, **Then** it fails with GR-DATA-013 naming the column and the contract
   location.
4. **Given** a product without `docs/generated/data-model/model.json`, **When** CI `Contract`
   runs, **Then** the surrogate-key check is skipped without an error.

---

### User Story 4 - Organisation values stay configuration and an existing model keeps working (Priority: P2)

A product created by `factory init` gets a working package with zero configuration and neutral
defaults; a product of a data modelling team sets its own model name, schema, audit prefix,
export metadata, entity defaults and its own domain and abbreviation additions in the
`data-model:` block. A product whose model is still in the previous format (formula-maker)
adds the line `Format: legacy – migrating in #<issue>`; for one release CI `Data model`
generates its `schema.sql` as before, skips the package and warns naming FR-42.

**Why this priority**: core holds no organisation values (ADR-0046), and a product must be able
to take the release before it migrates (ADR-0068 point 11).

**Independent Test**: in a fresh product, generate the package without a `data-model:` block
and see the defaults (schema = product name, audit prefix `audit`, empty paths, empty Created
On); then set every key and see each value in its file; run `--check` on the old rental-desk
example with the marker and see a warning, an unchanged `schema.sql` and no package.

**Acceptance Scenarios**:

1. **Given** no `data-model:` block, **When** the package is generated, **Then** Model Details
   has the model name as file name, empty paths, empty Created On and Created By, and
   version `1`; Schemas names the product name in snake case.
2. **Given** a product catalogue that changes the PostgreSQL type of a core domain, **When** the
   lint runs, **Then** it fails naming the domain and GR-DATA-004.
3. **Given** an old-format model without the marker, **When** `--check` runs, **Then** it fails
   naming the convention and the marker as the one-release way out.
4. **Given** a new-format model that also carries the marker, **When** `--check` runs, **Then**
   it fails: the marker is only for a model in the previous format.

---

### Moved out: the `fastapi` stack and the golden slice (US-32)

The split agreed with the coordinating session on 2026-12-08 moves the former user story 5 – the
`fastapi` stack's domain types in ORM and migrations (`bytea`, #309), the data-layer helper that
fills audit columns from the principal, the seeded system user, and the golden slice rewritten in
the convention (resources identified by their public identifier) – to the sub-issue US-32 (#336) of
#312, its own spec and pull request. This pull request completes US-29; US-32 follows as its own roadmap item. Until
US-32 merges, the golden slice's model carries the legacy marker naming US-32's issue (#336); the
marker is gone before v0.3.0.

### Edge Cases

- No `docs/data-model.md` (before P3): `--check` passes unless a generated file exists.
- `No stored entities: <reason>.`: no `schema.sql`, no package; a leftover package fails.
- A generated name (column with audit prefix, `ak<n>_<table>`, `fk_<parent>_<child>_<role>`)
  over 63 bytes: an error naming the source names to shorten.
- A model name with a character that cannot be in a file name (`/`, `\`, `:`): an error.
- A word that is itself a listed abbreviation's full word inside a longer word (`numeric`): only
  whole words between underscores count.
- A product catalogue whose new domain reuses a suffix of another domain: an error.
- A relationship whose child column belongs to two relationships, or to none: an error.
- A subtype relationship without a discriminator value, or a supertype without a discriminator
  column bound to a validation rule: an error.
- A `Range` rule bound to a column whose domain is not numeric or a date: an error.
- The user table missing while some table has audit user columns: an error naming the
  configuration key.
- The user table's own audit columns reference itself; the generated DDL lets the first row
  (the system user) reference itself.
- Created On given in another form than `MM/DD/YYYY hh:mm AM`: an error.
- A contract name that only contains a surrogate-key name as part of a longer word
  (`workspace_keyword`): not a match; matching is on whole names.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001 (format)**: The data model format MUST be the one convention of ADR-0068 point 2 in
  the notation decided above: the column table, the key cell, the kind line, the Relationships
  table with `Type`, `## Validation rules`, subtype fields, and computed values with `Domain`.
  Logical names of tables and columns MUST be derived from physical names through the
  abbreviation list; the table's `**<Logical Name>**` line MUST equal the derived name.
- **FR-002 (domains)**: Core MUST ship the neutral domain catalogue decided above as a managed
  file; a product MAY name its own catalogue in configuration that renames domains, changes
  logical datatypes and adds domains, and MUST NOT change the PostgreSQL physical datatype of a
  core domain. No two domains of the effective catalogue MAY share a suffix.
- **FR-003 (abbreviations)**: Core MUST ship the abbreviation list decided above as a managed
  file; a product MAY add abbreviations through configuration; one word has at most one
  abbreviation and one abbreviation one word.
- **FR-004 (keys and audit)**: The generator MUST add the audit columns of each table's kind
  (create and update timestamp and user for `master`, `transaction`, `association`; create only
  for `event`, `technical`; none for `subtype`), named `<audit prefix>_create_ts`,
  `<audit prefix>_create_by_<user key>`, `<audit prefix>_update_ts`,
  `<audit prefix>_update_by_<user key>` (`<user key>` = the user table's key, `app_user_key` by
  default, so the foreign key naming rule holds for them too), Not Null, last in the table, each user column with its
  own non-identifying relationship to the user table; it MUST derive an inversion-entry index
  for every relationship's foreign key in relationship order (audit relationships last).
- **FR-005 (DDL)**: `scripts/data_model_ddl.py` MUST generate PostgreSQL 16 DDL from the
  convention: physical types from the domains, `GENERATED ALWAYS AS IDENTITY` on a single-column
  Surrogate Key primary key, `DEFAULT gen_random_uuid()` on a Public Identifier, `DEFAULT now()`
  on audit timestamps, primary, alternate and foreign keys and inversion-entry indexes with the
  names decided above, checks for constraints and validation rules, and `COMMENT ON` with the
  derived logical names and definitions.
- **FR-006 (package)**: A managed script `scripts/data_model_package.py`, sharing the parser of
  `scripts/data_model_ddl.py`, MUST write `docs/generated/data-model/` with the 11 CSV files
  (Model Details, Schemas, ER Diagrams, Domains, Tables, Columns, Relationships, Indexes, Index
  Members, Validation Rules, Valid Values) named `<Model>_<Part>.csv`, with the export's
  headers, column order, value vocabulary, row order and byte format, and `model.json`; with
  `--check` it MUST write nothing and fail when a file differs, is missing or is extra.
- **FR-007 (`model.json`)**: `model.json` MUST hold every fact the CSV files lack (parent and
  child of a relationship and its column pairs, key membership, the rule of each column,
  subtype groups and discriminator values, table kinds, exposure, subject areas) in a schema
  fixed in this feature's plan, with a schema version, so that the diagrams (US-30) and CI
  `Contract` read it without the Markdown parser.
- **FR-008 (configuration)**: Every organisation value MUST come from the optional
  `data-model:` block of `.factory/factory.yaml` with the neutral defaults decided above; no
  generated value MAY come from the clock or the environment.
- **FR-009 (physical datatypes)**: The physical datatype, length and scale of every column in
  the package MUST equal the column's type in `schema.sql`; the check MUST fail naming
  GR-DATA-012 otherwise.
- **FR-010 (lint)**: The lint MUST report ERRORs, which fail the check, and WARNs, which do not;
  every rule message MUST name its GR-DATA rule ID and a format error the format reference; each GR-DATA MUST rule MUST be guaranteed by
  exactly one check with a test named with its ID; the export defects of ADR-0068 point 8 MUST
  be ERRORs.
- **FR-011 (contract)**: `scripts/ci/check_contract.py` MUST fail, naming GR-DATA-013, when a
  property, parameter or path variable of `contracts/openapi.yaml` equals the name of a
  surrogate-key column of `docs/generated/data-model/model.json`, in snake case or camel case.
- **FR-012 (policy)**: `policies/data-model/POLICY.md` MUST define GR-DATA-001 to GR-DATA-018 at
  the levels decided above, scope `kind:product`, applies to `data` and, for GR-DATA-013,
  `contract`; `factory sync` and CI `MUST coverage` MUST accept it.
- **FR-013 (legacy mode)**: A model in the previous format that carries
  `Format: legacy – migrating in #<issue>` MUST pass `--check` with a warning naming FR-42,
  generating only `schema.sql` as before; without the marker it MUST fail; the marker on a
  model in the convention MUST fail.
- **FR-014 (CI and file class)**: CI `Data model` in core and in `stacks/common/managed/ci.yml`
  MUST regenerate `schema.sql` and the package with `--check`; file class `data` MUST cover
  `docs/generated/data-model/**`; `scripts/ci/sync_exemption.py` MUST count
  `docs/generated/data-model/**`, and not `docs/generated/schema.sql`, as sync paths
  (ADR-0064 as amended); the product sync step MUST regenerate the package.
- **FR-015 (examples and tests)**: The format's rental-desk example MUST be rewritten in the
  convention and still execute on PostgreSQL 16 in CI; a neutral service-order fixture with
  every table kind, a subtype group, exposed tables and every domain MUST be the golden test of
  the package; tests MUST compare headers and byte format with the reference export's; no
  example or fixture MAY hold organisation values.
- **FR-016 (skills and docs)**: `af-derive-model` (format, steps, handoff checklist), review axis
  `data`, `docs/tech.md`, `docs/structure.md`, `docs/GLOSSARY.md` and `CHANGELOG.md` (a breaking
  change of the generated DDL) MUST describe the convention and cite the GR-DATA IDs.
- **FR-017 (golden slice in this pull request)**: The `fastapi` golden slice's model MUST carry the
  legacy marker naming US-32's issue (#336), so `golden.py run` and the stack smoke stay green; US-32
  rewrites it in the convention and removes the marker.

### Key Entities

- **Logical data model** (`docs/data-model.md`): the source of truth; tables with kinds, columns
  with domains, relationships, validation rules, subtype groups, computed values.
- **Domain catalogue**: named column types with suffix, PostgreSQL physical type and logical
  datatype; core's neutral one plus a product's additions.
- **Abbreviation list**: word ↔ abbreviation pairs; core's plus a product's additions.
- **Model package** (`docs/generated/data-model/`): 11 CSV files and `model.json`, generated.
- **Model configuration** (`data-model:` in `.factory/factory.yaml`): organisation values.
- **Guardrail GR-DATA-NNN**: one rule with level, check and rationale.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: For the service-order fixture, 11 of 11 CSV files have a header line identical to
  the reference export's and pass the byte-format test; 0 differences on a second run.
- **SC-002**: 13 of 13 GR-DATA MUST rules have exactly one check and one test named with the ID;
  CI `MUST coverage` reports 0 uncovered GR-DATA MUSTs.
- **SC-003**: A product created by `factory init` with the rental-desk example passes
  `scripts/data_model_package.py --check` and `scripts/data_model_ddl.py --check` with no
  `data-model:` block.
- **SC-004**: core's defaults are the neutral ones and its examples and fixtures set only
  fictitious values (tests over the defaults and the fixtures' configuration; review over the rest).
- **SC-005**: The old-format rental-desk example with the legacy marker passes `--check` with
  exactly one warning naming FR-42 and an unchanged `schema.sql`.
- **SC-006**: The golden slice of stack `fastapi` still passes `golden.py run` (with the legacy
  marker; its rewrite is US-32).

## Assumptions

- The reference export (a synthetic example outside the repository) is the authority for
  headers, column order, value vocabulary, row order and byte format; core writes its own rules
  and copies only headers into test fixtures.
- Products with stack `fastapi` run PostgreSQL 16 (ADR-0055); `gen_random_uuid()` is built in.
- The diagrams (SVG, geometry lint) are US-30, built in parallel from `model.json` once this
  plan fixes its schema; until then the Mermaid diagram stays in `docs/data-model.md`.
- formula-maker migrates after v0.3.0 (AdamixD/ai-factory-formula-maker#60); this feature
  changes no product repository.
- The product sync step that regenerates the package is owned by track B's files; this feature
  coordinates that change through the coordinating session.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #312 | issue body, 2026-12-08 | scope and acceptance of US-29 |
| #315 | issue body | `bigint` integers (Squawk `prefer-bigint-over-int`) |
| #309 | issue body | the binary domain |
| FR-42 | `docs/requirements/requirements.md`, accepted | the requirement this feature implements |
| CR-009 | `docs/requirements/changes.md`, accepted | the change request and its impact list |
| ADR-0068 | accepted 2026-12-08 | the convention, package, configuration, guardrails, legacy mode |
| ADR-0038 | naming rule under "Notation" (amended by ADR-0068) | the logical model as source; the naming that changes |
| ADR-0039 | the model as source at every stage; expand/contract | GR-DATA-017 |
| ADR-0046 | fictitious data only in core | neutral defaults and fixtures |
| ADR-0055 | PostgreSQL 16 | physical types and DDL |
| ADR-0058 | one deterministic check per MUST | GR-DATA levels and tests |
| ADR-0064 | sync paths (amended by ADR-0068) | `sync_exemption.py` paths |
| US-30 | `docs/roadmap.md` | the diagrams read `model.json` |
| Feature grilling | 2026-12-08, the maintainer via the coordinating session | the Clarifications above |
