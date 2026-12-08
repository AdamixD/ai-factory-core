# Research: US-32

## R1 Where the audit helper hooks in
- Decision: one `before_flush` listener on `sqlalchemy.orm.Session` in the managed `app/core/audit.py`.
- Rationale: every ORM insert and update passes through it, so a forgotten call is impossible (G1);
  `session.info` carries the principal and the resolved key for the session's life.
- Alternatives: explicit `stamp()` calls (G1 option C, rejected); column `default=` callables (no
  access to the request's principal); database triggers (the principal is not in the database).

## R2 Resolving a principal to a user row
- Decision: `INSERT … SELECT … FROM <user> s WHERE s.subject_id = 'system' ON CONFLICT (subject_id)
  DO NOTHING` followed by a `SELECT`, on the flush's connection.
- Rationale: one round trip on first sight, none after (cached); concurrent first writes of one
  subject produce one row (AK1 on `subject_id`); the creator is the system user (G2) without knowing
  its key; a missing system user yields no row and a clear error.
- Alternatives: `RETURNING` (returns nothing on conflict, needs the select anyway); self-reference
  (G2 option B, rejected).

## R3 The user table's other columns
- Decision: the helper translates SQLSTATE 23502 on its insert into `AuditError` naming the column
  (`pg8000`'s error field `c`); `baseline_migration.py` refuses statically from `schema.sql`.
- Rationale: G2's rule is checked where it bites, without a catalogue query per session.

## R4 Seeding the system user
- Decision: a `SEED` constant after `SCHEMA` in the baseline: `OVERRIDING SYSTEM VALUE` with key 1,
  then `setval(pg_get_serial_sequence(…), 1)` so the next generated key is 2.
- Rationale: an explicit key 1 does not depend on the sequence's state; the self-referencing row
  passes its foreign keys because PostgreSQL checks non-deferred foreign keys at the end of the
  statement (verified in US-29).

## R5 Squawk on a convention baseline
- Decision: no exclusion beyond `prefer-text-field`.
- Evidence: the prototype golden DDL plus the seed, with the `lock_timeout` / `statement_timeout`
  that `migrations/env.py` emits, gives "Found 0 issues" with Squawk 2.74.0 (indexes and foreign keys
  on tables created in the same transaction are not flagged).

## R6 Identity in the schema comparison
- Decision: add `c.get("identity", {}).get("always")` (`None` without identity) to the column tuple.
- Rationale: `sqlalchemy.inspect` reports identity for PostgreSQL; without it a migration writing a
  plain `bigint` key would pass the comparison while the generator writes `GENERATED ALWAYS`.

## R7 Decimals from `numeric(38,18)`
- Decision: `Decimal.normalize()` before `format(…, "f")` for values from the application.
- Evidence: `Decimal("12.345000000000000000")` → `12.345`; `Decimal("100.000…")` → `1E+2` →
  `format` gives `100`; `Decimal("0E-18")` → `0`. JSON input stays string-only.

## R8 API names with Pydantic and FastAPI
- Decision: explicit `alias="<camelCase>"` per field, `validate_by_name=True`,
  `serialize_by_alias=True`, and a `from_row` classmethod that builds the response from the row.
- Evidence: the first design (`alias_generator`, `from_attributes`, `validation_alias` and
  `AliasPath`) failed twice on the pinned stack: the pydantic mypy plugin
  (`warn_required_dynamic_aliases`) refuses generated and `AliasPath`/`AliasChoices` aliases, and
  `separate_input_output_schemas=False` exports the validation aliases (`item_uid`), which gate 1
  reports. With explicit aliases and `from_row`, mypy, gate 1 and gate 3 pass in `golden.py run`.

## R9 The golden package's model name
- Decision: `golden.py overlay` appends a `data-model:` block (`name: Golden`, `schema: golden`) to
  the product's `.factory/factory.yaml` when absent (G4).
- Rationale: the package's file names and Model Details depend on the model name, which otherwise
  follows the product name (`smoke` in CI, other names in evals).
