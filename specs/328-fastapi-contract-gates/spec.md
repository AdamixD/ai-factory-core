# Feature Specification: `fastapi` contract gates from the first pilots (T-29)

**Feature Branch**: `feat/328-fastapi-contract-gates`

**Created**: 2026-12-08

**Status**: Draft

**Input**: Issue #328 (roadmap T-29, epic E4 #277), grouping four issues from the first `fastapi`
pilot product (report-service US-01, core v0.2.1): a contract-first pull request cannot be green
(#311); the canon's form differs from FastAPI's export where the meaning is equal (#316); the
managed `auth.py` exports `bearer` while the canon declares an `oauth2` scheme with roles (#325);
Pydantic's lax mode accepts JSON values the canon refuses (#326). The pull request closes all four.

## Clarifications

### Session 2026-12-08 (feature grilling; the maintainer's answers relayed by the coordinating session)

- Q (G1, #311): How does a fastapi product's P3 contract pull request get green CI? → A: planned
  operations. An operation of the canon may carry `x-planned: <roadmap item>`; gate 1 drops planned
  operations (and the component schemas only they use) before the diff, gate 3 skips them; a planned
  operation the application already exposes fails ("remove the marker"); any marker fails at stage P5.
  The schema comparison passes with a notice while there is no migration and no model table at P3 and
  P4, and fails at P5. `af-derive-model`, `af-fastapi` and `af-roadmap` name the path: the P3 pull
  request carries the model and the canon with every operation planned; the first P4 story carries the
  baseline migration, a model per table and its operations; each later story removes its markers.
- Q (G2, #316): The canon's form against FastAPI's export? → A: split by kind. Where the form carries
  a decision, `af-derive-model`'s contract rules derive the stack's form: core's `Problem` and
  `ProblemError` (the golden slice's), and every nested object a named component (ADR-0050: Pydantic
  class names equal the canon's names). Gate 1's normaliser folds the forms that are pure syntax: any
  `openapi: 3.1.x`, path-level `parameters` copied into each operation, a nullable written as
  `oneOf`/`anyOf` of `null` and one member in either order, `$ref` members included. The
  single-member discriminated union gets a pattern in `af-fastapi`.
- Q (G3, #325): Which security scheme do the canon and the managed `auth.py` declare? → A: `oauth2`
  with roles as scopes. `auth.py` exports an `oauth2` scheme (client-credentials flow) and
  `require_role` declares its role as the operation's scope, so each exported operation reads
  `security: [{oauth2: [<Object>.<Role>]}]` and gate 1 checks the role of every operation. The canon
  declares exactly that scheme with the roles as its scopes (`af-derive-model`, GR-AUTH-004). The
  flow's URLs and the scope descriptions are environment documentation that gate 1 takes from the
  canon; gate 1 checks that the canon's scope names equal the roles the application declares. No
  allowlist; service-to-service calls stay US-27.
- Q (G4, #326): Values Pydantic's lax mode accepts but the canon refuses? → A: managed types, gate 3
  as the check. A managed module `api/app/core/jsontypes.py` (`Moment`, `Uuid`, `JsonInt`, `JsonBool`)
  keeps `Field` constraints in the export (tested); `af-fastapi` tells request fields to use them;
  gate 3's negative data is the check; no new GR rule (a static rule would need a GR ID and careful
  scoping; the maintainer chose A after the comparison).
- Q (G5): Should the contract gates become managed files? → A: yes. `gates.py`, `schema_compare.py`
  and `tests/contract/` (`conftest.py`, `test_canon.py`) become `managed:` files of the stack package,
  each adopting the hash of its template versions, so product sync refreshes them; the product's own
  `contract-allowlist.yaml` stays in the product.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A contract-first pull request is green (Priority: P1)

A fastapi product derives its data model and contract at P3 (`af-derive-model`) and builds the
backend over several P4 stories (`af-fastapi`). Each of these pull requests passes CI: the canon may
run ahead of the code, and the gates still check every operation that is built.

**Why this priority**: today the documented P3 → P4 path cannot be followed at all (#311); the pilot
had to merge contract, model, migration and operations into one feature.

**Independent Test**: in a fresh product, a canon whose operations all carry `x-planned` with no
routes, models or migrations passes the `db` job; implementing one operation without removing its
marker fails gate 1; removing the marker makes gates 1 and 3 check it.

**Acceptance Scenarios**:

1. **Given** stage P3, a canon whose every operation carries `x-planned: US-05` and `schema.sql` with
   no migration and no model table, **When** the `db` job runs, **Then** the database checks and the
   contract gates pass, the schema comparison and the gates each print a notice naming what is planned.
2. **Given** stage P4 and a canon with two operations, one planned and one not, **When** the
   application exposes only the unplanned one, **Then** gate 1 compares only that operation (and the
   schemas it uses) and gate 3 calls only that operation.
3. **Given** a planned operation that the application exposes, **When** gate 1 runs, **Then** it fails
   naming the operation and telling to remove the marker.
4. **Given** stage P5 and any `x-planned` marker, or `schema.sql` with no migration, **When** the gates
   or the schema comparison run, **Then** they fail naming each marker or the missing migration.
5. **Given** an `x-planned` value that is not a roadmap item ID (`US-<nn>` or `T-<nn>`), **When** gate 1
   runs, **Then** it fails naming the operation.

---

### User Story 2 - Equal meaning passes gate 1 (Priority: P1)

A canon derived by `af-derive-model` passes gate 1 against an application that implements it, without
reshaping the canon to Pydantic's output and without an allowlist entry.

**Why this priority**: false alarms push agents to edit the canon (ADR-0050); the pilot had to
reshape five forms (#316).

**Independent Test**: gate 1 unit tests over pairs of documents that differ only in each pure-syntax
form pass; `af-derive-model`'s rules name the stack's forms.

**Acceptance Scenarios**:

1. **Given** a canon with `openapi: 3.1.1`, **When** gate 1 compares it with FastAPI's `3.1.0`,
   **Then** there is no difference.
2. **Given** a canon with a path-level parameter, **When** gate 1 compares it with an export that
   declares the same parameter on each operation, **Then** there is no difference; an operation that
   overrides the parameter keeps its own.
3. **Given** a nullable object written `oneOf: [{type: "null"}, {$ref: X}]` in the canon and
   `anyOf: [{$ref: X}, {type: "null"}]` in the export, **When** gate 1 runs, **Then** there is no
   difference; the same holds for typed members in either order.
4. **Given** `af-derive-model`'s contract rules, **When** a canon is derived, **Then** its errors use
   core's `Problem` and `ProblemError` schemas and every nested object is a named component.
5. **Given** a discriminated union with one member in the canon, **When** a product follows
   `af-fastapi`, **Then** a documented pattern exports the canon's `oneOf` with its `discriminator`.

---

### User Story 3 - The roles are part of the checked contract (Priority: P1)

The managed `auth.py` exports the `oauth2` scheme the canon declares, with each operation's role as
its scope, so gate 1 checks every operation's role and products need no allowlist for security.

**Why this priority**: every product following GR-AUTH-004 otherwise needs the same allowlist and a
hand-written test of the roles (#325).

**Independent Test**: the golden slice's canon declares `oauth2` with its roles as scopes and passes
gate 1; a golden mutation that changes one operation's role fails gate 1.

**Acceptance Scenarios**:

1. **Given** an operation guarded by `require_role("Item.Reader")`, **When** the application's schema
   is exported, **Then** the operation's `security` is `[{oauth2: [Item.Reader]}]` and the scheme
   `oauth2` is of type `oauth2` with a client-credentials flow.
2. **Given** the canon's `oauth2` scheme with its token URL and scope descriptions, **When** gate 1
   runs, **Then** the URL and descriptions are not compared; a role the application requires that is
   not a scope of the canon's scheme, or a scope no canon operation uses, fails, naming it.
3. **Given** an operation whose canon role differs from its `require_role`, **When** gate 1 runs,
   **Then** it fails on that operation's security.
4. **Given** a missing or invalid token, **When** a guarded operation is called, **Then** it still
   answers 401 with `WWW-Authenticate: Bearer` (behaviour of US-15 unchanged).

---

### User Story 4 - Request fields refuse what the canon refuses (Priority: P2)

A product's request schemas use managed types that accept only the JSON forms the canon allows, so
gate 3's negative data is refused as the canon says.

**Why this priority**: the pilot wrote the same validators by hand (#326); P2 because gate 3 already
reveals the gap.

**Independent Test**: unit tests of each type with the values from #326; a golden request field uses
one; the exported schema keeps `Field` constraints.

**Acceptance Scenarios**:

1. **Given** a request field of type `Moment`, **When** the body holds a number (Unix time) or a
   date-time without an offset, **Then** it is refused; an RFC 3339 string with an offset is accepted.
2. **Given** `Uuid`, **When** the body holds an unhyphenated UUID, **Then** it is refused.
3. **Given** `JsonInt`, **When** the body holds `"1"` or `true`, **Then** it is refused; `1` and `1.0`
   are accepted as 1.
4. **Given** `JsonBool`, **When** the body holds `"true"` or `1`, **Then** it is refused.
5. **Given** `copies: JsonInt = Field(ge=1)`, **When** the schema is exported, **Then** it keeps
   `minimum: 1` (a constraint inside `Annotated[JsonInt, Field(...)]` exports `ge`, which gate 1
   reports; `af-fastapi` names the field form).

---

### User Story 5 - Gate fixes reach products by sync (Priority: P2)

The contract gates are core-owned managed files, so this and later fixes reach every product with
product sync instead of a hand copy.

**Why this priority**: T-30 and later pilots change the same files; without it, only new products get
the fixes.

**Independent Test**: `factory init` writes the files from `managed:`; product sync of an unedited
v0.2.x product adopts each file by its hash.

**Acceptance Scenarios**:

1. **Given** a product made from v0.2.x whose `api/scripts/gates.py` equals that template version,
   **When** product sync runs, **Then** the managed version replaces it.
2. **Given** a product's `api/contract-allowlist.yaml`, **When** product sync runs, **Then** it is not
   touched.

### Edge Cases

- A planned operation whose schemas are shared with an unplanned one: shared schemas stay compared.
- A path whose every operation is planned: the path is dropped from the canon for gate 1.
- `x-planned` on a path item instead of an operation: refused (the marker belongs to an operation).
- A canon with no unplanned operation and an application with no path: gate 1 passes with a notice.
- A canon with `oauth2` but an operation with no `security`: compared as is (a difference).
- An application role never used by an operation cannot exist (roles come from `require_role`).
- An `openapi` version other than 3.1.x (3.0.x, 3.2.x): not folded; the validator of CI `Contract`
  refuses it earlier.
- A nullable with two non-null members (`oneOf: [A, B, null]`): not folded; a difference stays.
- Gate 3 with every operation planned: skipped with a notice, never "no tests collected" as a failure.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: A canon operation MAY carry `x-planned: <roadmap item ID>` (`US-<nn>` or `T-<nn>`);
  gate 1 MUST drop planned operations, then paths left without an operation and the component schemas
  no longer reachable from the canon, before the diff.
- **FR-002**: Gate 1 MUST fail on a planned operation the application exposes, and on an `x-planned`
  value that is not a roadmap item ID, naming the method and path.
- **FR-003**: Gate 3 MUST NOT call planned operations, and MUST pass with a notice when every
  operation is planned.
- **FR-004**: From stage P5 every `x-planned` marker MUST fail the gates.
- **FR-005**: The schema comparison MUST pass with a notice when `schema.sql` exists and there is no
  migration and no model table at stages before P5, and MUST fail at P5.
- **FR-006**: Gate 1's normaliser MUST treat any `openapi: 3.1.x` as equal, copy path-level
  `parameters` into each operation that does not declare the same `name` and `in`, and fold a
  `oneOf` or `anyOf` of exactly `{type: "null"}` and one other member (typed or `$ref`) in either
  order into one form on both sides.
- **FR-007**: `af-derive-model`'s contract rules MUST require core's `Problem` and `ProblemError`
  schemas for error responses, a named component for every nested object, and the `oauth2` scheme
  with roles as scopes per GR-AUTH-004.
- **FR-008**: The managed `auth.py` MUST export the security scheme `oauth2` (type `oauth2`,
  client-credentials flow) and declare each `/v1` operation's `require_role` role as its scope; the
  401 and 403 behaviour MUST stay unchanged.
- **FR-009**: Gate 1 MUST take the `oauth2` flows' URLs and scope descriptions from the canon, and MUST
  fail, naming each role, when a role an exposed operation requires is not a scope of the canon's
  scheme or a scope of the canon's scheme is used by no canon operation (planned ones included).
- **FR-010**: `af-fastapi` MUST show the single-member discriminated union pattern and the managed
  request types.
- **FR-011**: A managed module MUST provide `Moment`, `Uuid`, `JsonInt` and `JsonBool` that refuse the
  lax values of #326, accept the canon's values (`1.0` as an integer) and keep `Field` constraints in
  the exported schema when the constraint is written on the field.
- **FR-012**: `gates.py`, `schema_compare.py`, `tests/contract/conftest.py` and
  `tests/contract/test_canon.py` MUST be managed files of the stack package, adopting their template
  versions by hash.
- **FR-013**: The golden slice MUST use the new forms (oauth2 roles, a planned operation, a managed
  request type) and `golden.py` MUST hold a mutation for each new gate failure (an exposed planned
  operation; a changed role).
- **FR-014**: `af-derive-model`, `af-fastapi`, `af-roadmap` and the stack's documentation sections
  MUST name the P3 → P4 path of a fastapi product.

### Key Entities

- **Planned operation**: a canon operation with `x-planned: <item>`, waiting for the roadmap item that
  implements it; invisible to gates 1 and 3 until then, refused at P5.
- **Role scope**: a role `<Object>.<Role>` that the canon lists as a scope of `oauth2` and as an
  operation's security requirement; the application declares it through `require_role`.
- **Managed request type**: a named type of the managed module that accepts only the JSON form the
  canon allows.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A fresh fastapi product follows P3 (canon with every operation planned) and two P4
  stories with green CI on each pull request, with no allowlist entry.
- **SC-002**: Each of the five form differences named in #316 that are pure syntax produces no gate 1
  difference in a unit test.
- **SC-003**: The golden slice passes every gate with `oauth2` roles and no allowlist; its mutations for
  an exposed planned operation and a changed role each fail.
- **SC-004**: Every lax value listed in #326 is refused by the managed types in a unit test.
- **SC-005**: Gate 1's post-processing folds only the forms named in FR-006 and FR-009, each with a
  unit test. It grows past ADR-0050's revisit trigger (about 50 lines; now about 95 lines of folding,
  lifting and pruning besides the planned-operation and role checks): G2 and G3 chose it over an
  allowlist per product, and the revisit the trigger asks for is roadmap item T-21 (E7), which this
  pull request names to the maintainer.

## Assumptions

- Stages come from `docs/roadmap.md` ("- Current: P<n>"), as `gates.py` already reads them.
- The P4 → P5 gate is where markers must be gone; no new requirement row is needed (the issue names
  none, `FR: –`).
- The `oauth2` token URL in the canon is documentation of the identity provider; the application does
  not issue tokens (ADR-0045).
- report-service run1 is archived; the next product is made from v0.3.0, so no migration of existing
  products' canons is needed beyond what product sync adopts.
- T-30, US-26 and US-27 follow this item and are out of scope.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #328 | issue body, 2026-12-08 | scope of T-29 |
| #311 | issue body | contract-first P3 pull request |
| #316 | issue body | canon form against the export |
| #325 | issue body | security scheme and roles |
| #326 | issue body | Pydantic lax mode |
| ADR-0050 | accepted 2026-12-04 | the three gates, the allowlist, the revisit trigger |
| ADR-0045 | OIDC resource server | roles from the token, `require_role` |
| ADR-0061 | CI scope | the `db` job runs on every non-docs pull request |
| ADR-0051 | decimals as strings | forced schemas of named types |
| US-32 spec | `specs/336-fastapi-data-model/spec.md`, Clarifications | API names, golden model |
| Feature grilling | 2026-12-08, the maintainer via the coordinating session | G1–G5 above |
