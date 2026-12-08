# Implementation Plan: The `fastapi` stack and its golden slice in the data model convention (US-32)

**Branch**: `feat/336-fastapi-data-model` | **Date**: 2026-12-08 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/336-fastapi-data-model/spec.md`

## Summary

Move the `fastapi` stack onto the data model convention of ADR-0068: a managed module
`api/app/core/audit.py` fills the audit columns from the authenticated principal through a session
`before_flush` hook (G1), resolving the principal to a user row created on first sight by the
system user (G2); the template's `baseline_migration.py` seeds that system user, `schema_compare.py`
compares identity columns and `decimals.py` accepts `numeric(38,18)` values. The golden slice is
rewritten in the convention (model G5, package and diagrams G4, contract with `id` / `categoryId`
and no audit column G3), its legacy marker removed, and `golden.py` gains the data model checks and
two mutations. `af-fastapi`, its six eval fixtures, the stack's doc sections and the rental-desk
example (`user_name` nullable) follow.

## Technical Context

**Language/Version**: Python 3.14 in products (stack `fastapi`); Python 3.12 standard library for
core scripts (`golden.py`)

**Primary Dependencies**: FastAPI 0.165.2, Pydantic 2, SQLAlchemy 2.1.10, Alembic 1.20.1, pg8000,
Squawk 2.74.0 (pins unchanged, `stacks/fastapi/template/uv.lock`)

**Storage**: PostgreSQL 16 (managed `api/compose.yaml`); files `docs/data-model.md`,
`docs/generated/schema.sql`, `docs/generated/data-model/`

**Testing**: pytest in the template and the golden slice (marker `db` on PostgreSQL); `golden.py
run`; the template smoke (`generator/stack_smoke.py --stack fastapi`); core `unittest`

**Target Platform**: products' API (Linux containers), GitHub Actions, developer machines

**Project Type**: stack package of a process repository (template, managed files, golden slice,
skill)

**Performance Goals**: one user lookup per session that writes audited rows; nothing on reads

**Constraints**: managed files never import product modules other than `app.core.db`,
`app.core.auth` and `app.core.oidc`; no change to `scripts/data_model*.py` or `policies/data-model/`
(agreed ownership); the T-25 files (`generator/factory/init.py`, the quotepath helper) and T-36
files (ADR-0071, CR-010, FR-43, FR-30) are not touched; disk is tight (no `npm ci`, temporary files
removed)

**Scale/Scope**: ~250 lines of managed Python with tests, ~150 lines of template changes, the golden
slice rewritten (~15 files plus the generated package), 6 eval fixtures, skill and doc sections

## Constitution Check

| Principle | Status |
|---|---|
| I Spec-driven | full path on `feat/336-fastapi-data-model`: spec, plan, tasks, analyze, implement |
| II `docs/` living state | `docs/tech.md` (stack `fastapi` row), `docs/structure.md` (stack tree, ownership row), `docs/roadmap.md` (US-32 row) in this PR |
| III Stable IDs | no new ID; cites FR-42, ADR-0068, GR-DATA-006/010/012/013 |
| IV No fork of Spec Kit | untouched |
| V One source, two agents | `skills/af-fastapi/` (scope `stack:fastapi`, no generated copy in core) |
| VI Guardrails are checks | the audit columns (GR-DATA-006) are now filled by a tested helper; GR-DATA-012/013 gain golden mutations; no new rule |
| VII Decisions recorded | inside ADR-0068 and the Clarifications (G1–G5); no new ADR |
| VIII English, attributed | yes; the maintainer's choices recorded in English |

Gate: passes; re-checked after Phase 1: passes.

## Project Structure

### Documentation (this feature)

```text
specs/336-fastapi-data-model/
├── spec.md, plan.md, research.md, data-model.md, quickstart.md
├── contracts/audit-module.md   the managed module's interface
├── checklists/requirements.md
├── tasks.md                    (/speckit-tasks)
└── review.md                   (af-code-review)
```

### Source Code (repository root)

```text
stacks/fastapi/
├── stack.yaml                          managed: + audit.py, + tests/test_audit.py
├── managed/api/app/core/audit.py       NEW: hook, audited/system session, user resolution
├── managed/api/tests/test_audit.py     NEW: db tests in a scratch schema + model.json check
├── template/app/core/db.py             AUDIT_PREFIX, USER_TABLE
├── template/app/core/decimals.py       a database Decimal is normalised before the pattern
├── template/scripts/baseline_migration.py   SEED of the system user; refusal of NOT NULL columns
├── template/scripts/schema_compare.py  identity in the column description
├── template/tests/test_scripts.py, test_invariants.py (or test_decimals)   new cases
├── sections/tech.md, sections/structure.md
└── golden/
    ├── golden.py                       data-model block, 3 checks, 2 mutations, adapted mutations
    ├── docs/data-model.md, domain-model.md
    ├── docs/generated/schema.sql, docs/generated/data-model/** (generated)
    ├── contracts/openapi.yaml          camelCase, id/categoryId, no audit column
    ├── api/app/items/{models,repository,service,schemas,router}.py, api/app/authz.py
    ├── api/migrations/versions/0001_baseline.py   baseline_migration.py's output
    └── api/tests/test_items.py         audit columns asserted end to end
skills/af-fastapi/SKILL.md, evals/evals.json, evals/fixture/*/
skills/af-derive-model/references/data-model-format.md   rental-desk app_user.user_name nullable
docs/tech.md, docs/structure.md, docs/roadmap.md
```

**Structure Decision**: the stack package's existing layout; one new managed module and its test
beside `auth.py` / `test_oidc.py`.

## Design decisions

1. **Audit module** (G1; [contracts/audit-module.md](contracts/audit-module.md)). `audit.py` registers
   one `before_flush` listener on `sqlalchemy.orm.Session`. A row is audited when its mapped table has
   `<prefix>_create_by_<user>_key`; inserts get both user columns, changed rows (`session.is_modified`)
   the update user and `<prefix>_update_ts = func.now()`. The principal is bound by the dependency
   `audited_session` (`Annotated[Session, Depends(get_session)]` + `current_principal`), which refuses
   the subject `system` with 403; `system_session(session)` binds the system user for jobs. The key is
   cached in `session.info`. An audited flush with nothing bound raises `AuditError` naming both.
2. **User resolution** (G2). One statement: `INSERT INTO <user> (subject_id, <create_by>, <update_by>)
   SELECT :subject, s.<key>, s.<key> FROM <user> s WHERE s.subject_id = 'system' ON CONFLICT
   (subject_id) DO NOTHING`, then `SELECT <key> … WHERE subject_id = :subject`; no row → `AuditError`
   naming the baseline migration (the system user is missing). A `NOT NULL` violation (SQLSTATE 23502)
   becomes `AuditError` naming the column (G2's rule). Lightweight `sqlalchemy.table()` constructs: no
   dependency on the product's models. Executed on `session.connection()`, so no autoflush recursion.
3. **Configuration** (FR-003). `audit.py` reads `AUDIT_PREFIX` and `USER_TABLE` from `app.core.db`
   with `getattr` defaults (`audit`, `app_user`), so a product made before this release keeps working;
   the managed test compares them with `model.json`'s `model.audit_prefix` / `model.user_table` and
   passes when the package does not exist yet.
4. **System user seed** (FR-004). `baseline_migration.py` reads the prefix and user table from
   `docs/generated/data-model/model.json` (defaults without it), finds the user table's block in
   `schema.sql`, and when it has audit user columns writes a separate `SEED` constant executed after
   `SCHEMA`: `INSERT … OVERRIDING SYSTEM VALUE VALUES (1, 'system', 1, 1)` and `SELECT setval(
   pg_get_serial_sequence('<user>', '<key>'), 1)`. A `NOT NULL` column without `DEFAULT` other than the
   key, `subject_id` and the audit columns refuses the baseline naming it. `SCHEMA` stays the frozen
   copy of `schema.sql` (ADR-0039).
5. **Schema comparison** (FR-005). The column tuple gains `identity.always` (or `None`), so
   `GENERATED ALWAYS` vs `BY DEFAULT` vs none differ. Squawk passes on the golden baseline (research R5).
6. **Decimals** (G5). `DecimalString.parse` formats a `Decimal` from the application with trailing
   zeros removed (`normalize()` then `format(…, "f")`), so `numeric(38,18)` values match `Percent3`.
7. **API names** (C2). Schema fields are named after their columns with the canon's camelCase
   name as an explicit `alias` (the pydantic mypy plugin refuses dynamic aliases); the stack's
   `separate_input_output_schemas=False` exports validation schemas, so a response is built from the
   row by a `from_row` classmethod (`validate_by_name=True`, `serialize_by_alias=True`): `id` from
   `item_uid`, `categoryId` from a `category_uid` property of the ORM `Item` (its `category`
   relationship); the service resolves a request's `categoryId` to its key (research R8).
8. **Golden slice** (G3–G5). Model of G5; `item` gains a `category` relationship (`lazy="joined"`);
   repository by `item_uid`; list ordered by `item_key`; services take `AuditedSession`; contract
   `listItems`, `createItem`, `getItem`, path `/v1/items/{itemId}`, `id` `readOnly`; `authz.py` reads
   `note_desc`. The baseline is regenerated by `baseline_migration.py` (so the golden proves the seed).
9. **Golden runner** (G4). `overlay()` appends `data-model:\n  name: Golden\n  schema: golden\n` to the
   product's `.factory/factory.yaml` when it has no `data-model:` block. CHECKS gain `data model`
   (`data_model_ddl.py --check`), `model package`, `diagrams` (run at the product root). Mutations:
   "a surrogate key in the contract" (`itemKey` property → `check_contract.py` names GR-DATA-013) and
   "a hand-edited package file" (a byte in `Golden_Tables.csv` → `data_model_package.py --check` names
   GR-DATA-012); existing mutations retarget the new names (`share_pct`, `Numeric(38, 18)` →
   `Numeric(38, 17)` for the model drift, `varchar(200)` → `varchar(201)` for the schema drift).
10. **Evals** (D2). Every fixture that overlays the golden slice moves to its new names; `unit-column`
    adds `unit_code` with a validation rule `Item Unit` (`kg`, `l`, `pcs`), `discount` adds
    `discount_pct` (Percent, nullable, range 0..100); both regenerate `schema.sql` and carry the
    regenerated `docs/generated/data-model/` (model name `Golden`), so the eval product's model,
    DDL and package agree as the golden's do (G4). Expectations in `evals.json` name the new columns
    and constraint names.
11. **Rental-desk example** (coordination). `app_user.user_name` → `Null: yes` with a definition saying
    what null means; regenerate whatever is generated from the example (the format reference's
    embedded DDL, if any, and test fixtures that copy it) – the list is named in the PR body.

## Complexity Tracking

None.
