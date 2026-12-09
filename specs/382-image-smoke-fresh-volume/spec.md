# Feature Specification: Image smoke on a fresh PostgreSQL volume (#382)

**Feature Branch**: `fix/382-image-smoke-fresh-volume`

**Created**: 2026-12-09

**Status**: Draft

**Input**: Bug #382 from the pilot report-service run2, a product made by `factory init --stack
fastapi` on v0.3.0 (run https://github.com/AdamixD/ai-factory-report-service/actions/runs/48236553470).
The check `API image` fails in every fresh product: `CREATE DATABASE "image_smoke_<hex>"` ends with
`ERROR: database "image_smoke_<hex>" already exists`. Defect of FR-39 as spec 278 (US-26) extends
it: FR-011 (the image smoke runs on a throwaway database of the compose `db`) and SC-001 (in a fresh
product the image smoke passes all its checks). Released as v0.3.1.

## Clarifications

### Session 2026-12-09 (triage; the variant was left to this session by the coordinating session)

- Q: Is this a defect or a requirements change? → A: Defect: spec 278 FR-011 and SC-001 require the
  image smoke to pass in a fresh product; on a fresh volume it fails before its first check of the
  image.
- Q: fix or hotfix? → A: fix: `develop`, then the patch release v0.3.1 from `develop` (the
  precedent of v0.2.1). Products get it with their sync.
- Q: Which variant: the compose `db` independent of the smoke's `DB_NAME`, or an idempotent
  `CREATE DATABASE`? → A: the first. The image smoke starts `db` from the product's own values
  (its `api/.env` and the shell), never from its own `DB_NAME`, and never recreates a `db` that
  exists. Why not the idempotent `CREATE`:
  - On a fresh volume it would leave `db` initialised with the throwaway database as its only
    database. The smoke drops that database at the end, so a developer who runs the smoke first
    has no product database (`app`) until the volume is removed.
  - The smoke's `DB_NAME` would still change the `db` service's configuration, so every smoke
    recreates a running `db` container (compose compares the configuration), and the next
    `up -d --wait db` recreates it again.
  - A throwaway database with a random name that already exists points to a fault; a strict
    `CREATE` keeps reporting it.
  - `compose.yaml` keeps `POSTGRES_DB: ${DB_NAME:-app}`: a product that sets `DB_NAME` in
    `api/.env` still gets its database at initialisation.
- Q: Do the other throwaway databases share the pattern? → A: No. `api/tests/databases.py` (the
  tests of `scripts/migrate.py` and of readiness), `scripts/schema_compare.py`, and the template's
  `tests/conftest.py` and `scripts/db_checks.py` create `test_<hex>` databases through a connection
  to `postgres`. They never set `DB_NAME` for compose, so PostgreSQL never creates their database at
  initialisation. `scripts/migrate.py` creates no database.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - `API image` is green in a fresh product (Priority: P1)

A product made by `factory init --stack fastapi` runs `API image` on a runner where no database
runs yet. The image smoke starts the compose `db` on a fresh volume, creates its throwaway database
and passes every check, without a change in the product.

**Why this priority**: every fresh product has a red `develop`, so its merge train refuses every
pull request.

**Independent Test**: the golden run removes the compose volumes and runs the image smoke again.

**Acceptance Scenarios**:

1. **Given** a product whose compose `db` has no container and no volume, **When** `uv run python
   -m scripts.image_smoke --image <tag>` runs, **Then** it exits 0.
2. **Given** the same start, **When** the smoke has finished, **Then** `db` runs, holds the
   product's database (`DB_NAME`, `app` by default), and no `image_smoke_<hex>` database is left.
3. **Given** a running compose `db` (the golden run, a developer), **When** the smoke runs,
   **Then** it exits 0 and the `db` container is not recreated.

### Edge Cases

- A stopped `db` container from an earlier run: started as it is.
- A `migrate` service container left by an earlier `--profile app up`: removed before the smoke's
  own `up app`, so the check of the start order runs the image under test.
- `DB_NAME` exported in the caller's shell wins over the smoke's env file, as before; not changed
  here.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The managed `api/scripts/image_smoke.py` MUST start the compose `db` from the
  product's values only (the product's `api/.env` when present, and the shell), without the
  smoke's `DB_NAME`, and MUST NOT recreate an existing `db` container, in every `up` it runs. Its
  check of the start order MUST remove an earlier `migrate` container first and MUST check that
  the `migrate` that ran used the image under test.
- **FR-002**: The image smoke MUST keep creating its throwaway database with a plain
  `CREATE DATABASE` and dropping it afterwards.
- **FR-003**: The golden run MUST run the image smoke on a running `db`, with an earlier run's
  `migrate` container left under another image name, and check that `db` was not recreated; and
  run it a second time after removing the compose volumes, and check that the product's database
  exists afterwards and no `image_smoke_<hex>` database is left.
- **FR-004**: `docs/tech.md` MUST say that the golden run proves the image smoke on a fresh volume.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The golden run's two image smoke steps fail on v0.3.0's `image_smoke.py`, the
  running-`db` step fails without either `--no-recreate` of `up app` or the removal of `migrate`,
  and both pass after the fix.
- **SC-002**: A product made by `factory init --stack fastapi` from this branch passes the image
  smoke on a fresh volume with no change to the product.
- **SC-003**: The golden run and every core check of `AGENTS.md` pass with the change.

## Assumptions

- The change is not breaking (ADR-0074): no managed file, compose service or variable goes, and
  `compose.yaml` and `fastapi.yml` are unchanged; the smoke runs the same checks.
- Docker Compose 2.20 or newer (already required) supports `up --no-recreate`.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #382 | Bug, 2026-12-09 | the report, cause, scope |
| https://github.com/AdamixD/ai-factory-report-service/actions/runs/48236553470 | report-service run2, `API image` | the failure |
| `specs/278-deploy-ready-fastapi/spec.md` | FR-011, FR-012, SC-001 | the requirement the defect violates |
| FR-39 | `docs/requirements/requirements.md` | the stack `fastapi` in a fresh product |
| ADR-0075 | accepted | the image smoke in CI |
| ADR-0074 | accepted | the breaking-change self-assessment |
| https://hub.docker.com/_/postgres | "Environment Variables", `POSTGRES_DB`, read 2026-12-09 | PostgreSQL creates `POSTGRES_DB` only when it initialises an empty data directory |
