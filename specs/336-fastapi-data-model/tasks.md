---

description: "Tasks of US-32: the fastapi stack and its golden slice in the data model convention"
---

# Tasks: The `fastapi` stack and its golden slice in the data model convention (US-32)

**Input**: Design documents from `specs/336-fastapi-data-model/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/audit-module.md

**Tests**: requested by the spec (SC-004: every scenario of US2 and US3 has a test on PostgreSQL;
SC-001: the golden runner).

**Organization**: all four stories are P1/P2; US1 (the golden slice) needs the stack pieces of US2 and
US3, so they come first.

## Format: `[ID] [P?] [Story] Description`

## Phase 1: Setup

- [x] T001 Remove the prototype from the scratchpad once the golden model is in the repository; confirm the branch `feat/336-fastapi-data-model` and the spec artefacts (no file change)

## Phase 2: Foundational (template pieces every story uses)

- [x] T002 [P] Add `AUDIT_PREFIX = "audit"` and `USER_TABLE = "app_user"` with a docstring line (the product's `data-model.audit-prefix` and `user-table`, checked by `tests/test_audit.py`) to `stacks/fastapi/template/app/core/db.py` (plan decision 3)
- [x] T003 [P] Normalise a `Decimal` from the application before the pattern in `stacks/fastapi/template/app/core/decimals.py` (plan decision 6, research R7; data-model.md `item.share_pct`), with a case for `Decimal("12.345000000000000000")`, `Decimal("100.000000000000000000")` and `Decimal("0E-18")` in `stacks/fastapi/template/tests/test_invariants.py` (or the module's existing decimal test)
- [x] T004 [P] Compare identity (`always` or none) in the column description of `stacks/fastapi/template/scripts/schema_compare.py` (plan decision 5, research R6) and update its docstring

## Phase 3: User Story 2 – a product's writes record who made them (P1)

**Goal**: the managed audit module fills the audit columns from the bound principal.

**Independent Test**: `uv run pytest tests/test_audit.py` in a fresh `fastapi` product with the database up.

- [x] T005 [US2] Write the managed module `stacks/fastapi/managed/api/app/core/audit.py` per contracts/audit-module.md and plan decisions 1–3 (hook, `audited_session` with 403 for `system`, `AuditedSession`, `bind`, `system_session`, `user_key`, `AuditError`; data-model.md `app_user.subject_id`, `app_user.app_user_key`)
- [x] T006 [US2] Write the managed tests `stacks/fastapi/managed/api/tests/test_audit.py`: a scratch schema with a user table and an audited table on their own metadata (marker `db`): first-sight insert created by the system user; update changes only updater and time; unbound flush fails naming both sessions; subject `system` refused; two sessions of one new subject give one row; system session attributes to the system user; missing system user and a `NOT NULL` user column give `AuditError` naming them; the configuration test against `docs/generated/data-model/model.json`
- [x] T007 [US2] Register both files in `managed:` of `stacks/fastapi/stack.yaml` (after the OIDC entries, with a comment naming US-32 and G1)

## Phase 4: User Story 3 – the first migration seeds the system user (P1)

**Goal**: `baseline_migration.py` writes the seed and refuses a user table it cannot seed.

**Independent Test**: `uv run pytest tests/test_scripts.py` in a fresh product.

- [x] T008 [US3] Extend `stacks/fastapi/template/scripts/baseline_migration.py` per plan decision 4 (read prefix and user table from `docs/generated/data-model/model.json`, `SEED` after `SCHEMA`, refusal naming a `NOT NULL` column without a default; data-model.md `app_user` and its audit columns)
- [x] T009 [US3] Add cases to `stacks/fastapi/template/tests/test_scripts.py`: the seed for a convention `schema.sql`, no seed without audit columns, the refusal naming the column, nothing written on refusal; and one `db` test that applies a baseline to an empty database and finds key 1 referencing itself and the next key 2

## Phase 5: User Story 1 – the golden slice proves a convention model end to end (P1)

**Goal**: the golden slice in the convention passes `golden.py run` with 17 mutations caught.

**Independent Test**: `python3 stacks/fastapi/golden/golden.py run "$d"` exits 0.

- [x] T010 [US1] Rewrite `stacks/fastapi/golden/docs/data-model.md` per data-model.md (all of `app_user`, `category`, `item`; no legacy marker; diagram links `generated/data-model/Golden_logical.svg` and `_physical.svg`) and adjust `stacks/fastapi/golden/docs/domain-model.md` (the user concept if the lint needs it; BR-01 cited)
- [x] T011 [US1] Regenerate `stacks/fastapi/golden/docs/generated/schema.sql`, `stacks/fastapi/golden/docs/generated/data-model/` (11 CSV, `model.json`) and the two SVG diagrams with `scripts/data_model_ddl.py`, `data_model_package.py`, `data_model_diagram.py` and a configuration `name: Golden`, `schema: golden`
- [x] T012 [US1] Rewrite the golden models `stacks/fastapi/golden/api/app/items/models.py` (AppUser, Category, Item with the domains' types, `Identity(always=True)`, `server_default` for `_uid` and `_ts` audit columns, `LargeBinary`, `JSONB`, `Numeric(38, 18)`, constraint and index names of `schema.sql`, `Item.category` relationship; data-model.md every column)
- [x] T013 [US1] Regenerate `stacks/fastapi/golden/api/migrations/versions/0001_baseline.py` with the template's `scripts/baseline_migration.py` (its output, seed included)
- [x] T014 [US1] Rewrite `stacks/fastapi/golden/api/app/items/repository.py`, `service.py` (`AuditedSession`; category by `category_uid`; duplicates by `item_name`), `schemas.py` (camelCase per plan decision 7; `sharePct: Percent3`), `router.py` (`/{itemId}`, operation ids `listItems`, `createItem`, `getItem`) and `stacks/fastapi/golden/api/app/authz.py` (`note_desc`)
- [x] T015 [US1] Rewrite `stacks/fastapi/golden/contracts/openapi.yaml` (camelCase properties, `id` `readOnly`, `categoryId`, no `createdAt`, camelCase operation ids, `itemId`; data-model.md `item.*` API names) and check `stacks/fastapi/golden/api/app/invariants.py` and `tests/vectors/share.json` still match
- [x] T016 [US1] Rewrite `stacks/fastapi/golden/api/tests/test_items.py` for the new names and add the audit assertions (the item's creator and updater are the token subject's user row; the category fixture inserts with the system user)
- [x] T017 [US1] Update `stacks/fastapi/golden/golden.py` per plan decision 9 (the `data-model:` block in `overlay`, three checks, two mutations, retargeted mutations, docstring table)
- [x] T018 [US1] Run the template smoke and `golden.py run` on a fresh product; fix until every check is ok and every mutation caught; remove the temporary product

## Phase 6: User Story 4 – the stack and its skill describe the convention (P2)

**Goal**: skill, sections and evals match the stack.

**Independent Test**: `grep` finds no `uuid` primary key `id`, `created_at` or snake-case property in the skill, sections and fixtures; each fixture's model passes `data_model_ddl.py --check`.

- [x] T019 [P] [US4] Update `skills/af-fastapi/SKILL.md`: step 2 (domains → SQLAlchemy types, identity, public identifier, `AuditedSession`, system user, the seed), the Incorrect/Correct examples (`item_uid`, C2 names), "When a gate fails" rows for `AuditError` and GR-DATA-013
- [x] T020 [P] [US4] Update `stacks/fastapi/sections/tech.md` and `stacks/fastapi/sections/structure.md` (the audit module, the seed, the identity comparison, the API names)
- [x] T021 [US4] Move the six eval fixtures under `skills/af-fastapi/evals/fixture/` (`catalog`, `categories`, `delete-item`, `discount`, `gate-failure`, `unit-column`) to the golden slice's new names per plan decision 10, regenerate the two fixtures' `schema.sql` and `docs/generated/data-model/`, and update `skills/af-fastapi/evals/evals.json` expectations

## Phase 7: Polish & cross-cutting

- [x] T022 Make `app_user.user_name` nullable in the rental-desk example of `skills/af-derive-model/references/data-model-format.md` and regenerate every file generated from that example (list them for the PR body)
- [x] T023 [P] Update `docs/tech.md` (stack `fastapi` row: the audit module), `docs/structure.md` (stack tree: `audit.py`; ownership row: the golden package is generated) and the US-32 row of `docs/roadmap.md`
- [x] T024 Run the core checks of AGENTS.md (doc IDs, speckit drift offline, factory sync check, MUST coverage list, sources, env files, scripts and generator unit tests, commits, spec artefacts) and `grep -rn "Format: legacy" stacks skills/af-fastapi` (SC-002)
- [x] T025 Commit in logical steps (Conventional Commits with `#336`, `Co-Authored-By`)

## Dependencies

- T002–T004 before T005–T009; T005–T007 (US2) and T008–T009 (US3) before T012–T018 (US1); T010–T011 before T012–T016; T017 after T015; T018 last in US1.
- US4 (T019–T021) after US1's names are fixed (T014–T015); T022 independent; T023–T025 last.

## Parallel examples

- T002, T003, T004 touch different template files.
- T019 and T020 after T015; T022 at any time.

## Implementation strategy

MVP = US2 + US3 + US1 (the golden slice green on the new stack pieces); then US4 and the polish.
