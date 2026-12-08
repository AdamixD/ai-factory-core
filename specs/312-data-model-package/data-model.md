# Data model of the feature: the convention, the catalogues and the internal model

This file fixes what `scripts/data_model.py` parses and builds; the published package is in
[contracts/package-format.md](contracts/package-format.md), `model.json` in
[contracts/data-model.schema.json](contracts/data-model.schema.json), the commands and
configuration in [contracts/cli.md](contracts/cli.md).

## 1. The Markdown source `docs/data-model.md` (FR-001)

```text
# Data model – <product>
<paragraph: what the model is derived from>
[Format: legacy – migrating in #<issue>]          (previous format only, FR-013)
```mermaid erDiagram … ```                        (until US-30; tables and written relationships)

## Relationships
| Parent | Child | Foreign key | Type | Phrase (parent → child) | Phrase (child → parent) | Cardinality (parents per child : children per parent) | On delete |

## <table>
**<Logical Name>** – <definition>
Concept: <concept> · System of record: <owner>
Kind: <kind> · Subject areas: <A>[, <B>][ · Exposed: yes][ · Supertype: <table> · Discriminator value: <value>][ · Discriminator: <column> (exclusive|inclusive)]

| Column | Domain | Null | Key | Validation rule | Constraint | Class | Definition | Origin |

## Validation rules
### <Rule Name>
List – <definition>            |  Range <min>..<max> – <definition>
| Value | Display name |        (list only)

## Computed values
### <value>
… | Field | Domain | Null | Constraint | Origin |
```

| Part | Rule |
|---|---|
| Relationships: Foreign key | the child's columns, comma-separated, paired in order with the parent's primary key columns |
| Relationships: Type | `identifying`, `non-identifying`, `subtype` (export: `Identifying`, `Non-Identifying`, `Subtype`) |
| Relationships: Cardinality | `<1\|0..1> : <0..n\|1..n\|0..1>`; export: `1..n` → `One or More(P)`, `0..1` children → `Zero or One(Z)`, else `Zero, One or More`; parent `1` → `Nulls Not Allowed` and every FK column `Null: no`, parent `0..1` → `Nulls Allowed` and `Null: yes`; a subtype is `1 : 0..1` |
| Relationships: On delete | `restrict`, `cascade`, `set null` (needs nullable columns; never on identifying or subtype) |
| Relationships: role | the prefix the child's FK columns add to the parent key names (`load_uom_key` → `load`); one role per relationship; none when the names equal the parent key |
| Kind line | `Kind` and `Subject areas` required; `Exposed: yes` optional (absent = no); `Supertype` + `Discriminator value` only on `Kind: subtype`; `Discriminator` only on a table that is some subtype's supertype |
| Column | lower snake case physical name |
| Domain | a name of the effective domain catalogue |
| Null | `yes` / `no` |
| Key | `PK`, `AK<n>`, `FK`, comma-separated; `–`. AK members are ordered by column order |
| Validation rule | a rule name of `## Validation rules`, or `–` |
| Constraint | as today (`length a..b`, `range a..b`, `> x`, `>= x`, `< x`, `<= x`, `pattern <regex>`, `check: <col> <op> <col>`, `rule: <text>`), within the domain: `length` only on a VARCHAR/TEXT domain with `b` ≤ its length; numeric comparisons only on BIGINT/NUMERIC domains |
| Class | `–`, `personal`, `special`, `confidential` |
| Definition | one or more sentences (GR-DATA-009) |
| Origin | as today; `–` only on columns of the Surrogate Key and Public Identifier domains |
| Logical names | derived: each `_`-separated word is replaced by its abbreviation's full word, otherwise capitalised; words joined by a space (`load_uom_key` → `Load Unit-Of-Measure Key`). The `**…**` line must equal the table's derived name |
| Rule physical name | the rule name with each run of characters other than letters and digits replaced by `_` (`Y/N Flag` → `Y_N_Flag`) |

The previous format (column header `| Column | Type | Null | Key | Constraint | Class | Meaning |
Origin |`) is recognised only to say so: with the marker it goes to the legacy generator
(`scripts/data_model_legacy.py`, the current code unchanged), without it `--check` fails.

## 2. The neutral domain catalogue (FR-002, a constant of `scripts/data_model.py`)

| Domain | Physical Name | Suffix | PostgreSQL (schema.sql) | CSV Physical | Logical | Generated |
|---|---|---|---|---|---|---|
| Surrogate Key | `Surrogate_Key` | `_key` | `bigint` | BIGINT | HUGE | identity on a single-column PK of an independent table |
| Public Identifier | `Public_Identifier` | `_uid` | `uuid` | UUID | UUID | `gen_random_uuid()` |
| Hash Key | `Hash_Key` | `_hash` | `bigint` | BIGINT | HUGE | – |
| Identifier | `Identifier` | `_id` | `varchar(100)` | VARCHAR 100 | VARCHAR 100 | – |
| Entity Number | `Entity_Number` | `_num` | `varchar(200)` | VARCHAR 200 | VARCHAR 200 | – |
| Code | `Code` | `_code` | `varchar(20)` | VARCHAR 20 | VARCHAR 20 | – |
| Name | `Name` | `_name` | `varchar(200)` | VARCHAR 200 | NVARCHAR 200 | – |
| Description | `Description` | `_desc` | `varchar(4000)` | VARCHAR 4000 | NVARCHAR 4000 | – |
| Text | `Text` | `_txt` | `text` | TEXT | TEXT | – |
| Value | `Value` | `_val` | `varchar(4000)` | VARCHAR 4000 | NVARCHAR 4000 | – |
| Flag | `Flag` | `_flag` | `boolean` | BOOLEAN | BOOLEAN | – |
| Sequence Number | `Sequence_Number` | `_seq_num` | `bigint` | BIGINT | HUGE | – |
| Quantity | `Quantity` | `_qty` | `numeric(38,18)` | NUMERIC 38 18 | DECIMAL 38 18 | – |
| Percent | `Percent` | `_pct` | `numeric(38,18)` | NUMERIC 38 18 | DECIMAL 38 18 | – |
| Ratio / Factor | `Ratio_Factor` | `_ratio` | `numeric(38,18)` | NUMERIC 38 18 | DECIMAL 38 18 | – |
| Amount | `Amount` | `_amt` | `numeric(38,18)` | NUMERIC 38 18 | DECIMAL 38 18 | – |
| Date | `Date` | `_date` | `date` | DATE | DATE | – |
| Timestamp | `Timestamp` | `_ts` | `timestamp with time zone` | TIMESTAMP WITH TIME ZONE | TIMESTAMP | `now()` on audit timestamps |
| Structure | `Structure` | `_json` | `jsonb` | JSONB | TEXT | – |
| Binary | `Binary` | `_bin` | `bytea` | BYTEA | BLOB | – |

Each domain also has a one-sentence definition in core's words (Domains.csv `Definition`).
`N/A` stands for an unused length or scale in the CSV. A column's domain is the domain whose
suffix is the longest one the column name ends with (`task_seq_num` → Sequence Number); the
written domain must be that one (GR-DATA-004).

**Product catalogue** (`data-model.domains`, a CSV file of the product):
`Domain,Replaces,Physical Name,Suffix,PostgreSQL Type,Logical Datatype,Logical Datatype Length,Logical Datatype Scale,Definition`.
A row with `Replaces` = a core domain renames or adjusts it: `Suffix` and `PostgreSQL Type` empty
or equal to core's; a row without `Replaces` adds a domain with a PostgreSQL type of the
generator's type grammar (`bigint`, `boolean`, `date`, `text`, `uuid`, `jsonb`, `bytea`,
`timestamp with time zone`, `varchar(n)`, `numeric(p,s)`). Errors name GR-DATA-004.

## 3. The abbreviation list (FR-003, a constant of `scripts/data_model.py`)

`key` Key, `uid` UID, `hash` Hash, `id` Identifier, `num` Number, `code` Code, `name` Name,
`desc` Description, `txt` Text, `val` Value, `flag` Flag, `seq` Sequence, `qty` Quantity, `pct`
Percent, `ratio` Ratio, `amt` Amount, `date` Date, `ts` Timestamp, `json` JSON, `bin` Binary,
`uom` Unit-Of-Measure, `mfr` Manufacturer, `assoc` Association, `max` Maximum, `min` Minimum.

**Product additions** (`data-model.abbreviations`, CSV `Abbreviation,Word`): appended; an
abbreviation or a word that is already listed is an error. GR-DATA-005: a physical name word
equal to a listed word in lower case (`number`, `description`, `maximum`) while its abbreviation
differs is an error; one-word expansions only (`Unit-Of-Measure` cannot occur as a word).

## 4. Generated content

| What | Rule |
|---|---|
| Audit columns (FR-004) | kind `master`, `transaction`, `association`: `<p>_create_ts`, `<p>_create_by_<user key>`, `<p>_update_ts`, `<p>_update_by_<user key>`; `event`, `technical`: the two create columns; `subtype`: none. `<p>` = audit prefix, `<user key>` = the user table's key (`app_user_key`). Domains Timestamp / Surrogate Key, Not Null, Origin `–`, definitions in core's words, after every written column |
| Audit relationships | one per audit user column: parent = user table, non-identifying, `1 : 0..n`, restrict, role `<p>_create_by` / `<p>_update_by`, phrases `creates` / `is created by` and `last updates` / `is last updated by`; numbered after the written relationships, table by table |
| Positions | primary key columns in written order, other written columns in written order, audit columns |
| Indexes | `XPK<Table>` (`pk_<t>`); `XAK<n><Table>` (`ak<n>_<t>`) per AK number; `XIF<n><Table>` (`if<n>_<t>`) per relationship with this table as child: written non-subtype, then audit, then subtype (the kit's order: subtype last) |
| User table | `data-model.user-table` (default `app_user`): required when any table has audit columns; kind `master`; its own audit columns reference itself |

## 5. Internal model (Python dataclasses in `scripts/data_model.py`)

`Domain`, `Column`, `Table`, `Relationship`, `Index`, `Rule`, `SubtypeGroup`, `Config`, `Model`,
`Finding(rule: str, level: "ERROR" | "WARN", where: str, message: str)`. `build(text, config) ->
(Model | None, findings)` parses, adds generated content and runs the checks; both CLIs and the
sync step call it. `model.json` is `Model.to_json()`; the CSV writers and the DDL read the same
`Model`.

## 6. GR-DATA checks (FR-010; one function each, `check_gr_data_NNN(model) -> list[Finding]`)

| Rule | Level | Check |
|---|---|---|
| 001 | MUST | table and column names: lower snake case, ≤ 63 bytes, no PostgreSQL reserved word; every generated name (columns, `pk_`/`ak`/`if`/`fk_`/`ck_` names) ≤ 63 bytes |
| 002 | MUST | an independent table's PK is exactly `<table>_key` of the Surrogate Key domain; a child of an identifying relationship has its FK columns in its PK; `association`: PK = the FK columns of exactly two identifying relationships; `subtype`: PK = the FK columns of its one subtype relationship |
| 003 | MUST | every `FK` column is in exactly one written relationship, named `<parent key>` or `<role>_<parent key>`, in the parent key's domain; every relationship column is marked `FK`; Null and On delete agree with the cardinality; relationship physical names are unique |
| 004 | MUST | every column's domain exists and is the domain of its longest matching suffix; no two domains share a suffix; a product catalogue keeps core's PostgreSQL types; Constraint items fit the domain |
| 005 | MUST | a listed full word never appears unabbreviated in a physical name; product abbreviations collide with nothing |
| 006 | MUST | every table has a valid kind; no written column starts with `<audit prefix>_`; the user table exists (kind `master`) when audit columns are generated |
| 007 | MUST | every `master` table has an `AK1` |
| 008 | MUST | no `enum(...)` anywhere; every rule is bound to at least one column; every bound rule exists; no two rules have the same normalised name (lower case, letters and digits only, without the words `constraint`, `rule`, `list`, `values`, `range`); list values are lower snake case and distinct; a range is numeric with min ≤ max and bound only to BIGINT/NUMERIC columns |
| 009 | MUST | every table definition ≥ 40 characters; every column definition ≥ 15 characters and not its logical name; both phrases of every relationship; every rule definition; no non-ASCII punctuation or symbol (Unicode P*/S*/Z* outside ASCII and the plain space) in any of them; no placeholder (`TODO`, `TBD`, `lorem`) |
| 010 | MUST | `Exposed: yes` ↔ exactly one column `<table>_uid` of the Public Identifier domain, Not Null, sole member of one AK; no `_uid` column on another table; no two columns of an exposed table map to one API name (`id`, `<parent>Id` for `<parent>_key`, camelCase otherwise) |
| 011 | MUST | a supertype's discriminator column exists and is bound to a list rule; every subtype names a supertype that has it, a discriminator value from that rule's values (distinct within the group) and exactly one subtype relationship to it; `Discriminator` appears only on a supertype |
| 012 | MUST | `--check`: every generated file equals the output (no missing, changed or extra `*.csv` / `model.json`); every column's physical datatype in Columns.csv equals its type in the committed `schema.sql` |
| 013 | MUST | `check_contract.py`: no property, parameter or path variable of `contracts/openapi.yaml` equals a name of `surrogate_key_columns` in snake or lower camel case |
| 014 | SHOULD | WARN: a table with a Quantity column and no FK to a table whose name holds the word `uom`; a table with an Amount column and no column ending `currency_code` |
| 015–018 | SHOULD | no check (review axis `data`, `af-derive-model`) |

A format error (missing line, wrong header, unknown key token, cell count) is reported as
`Data model: <where>: <message> (format: skills/af-derive-model/references/data-model-format.md)`
and fails the check; a rule finding as `Data model: ERROR GR-DATA-NNN <where>: <message>` or
`… WARN GR-DATA-NNN …`.
