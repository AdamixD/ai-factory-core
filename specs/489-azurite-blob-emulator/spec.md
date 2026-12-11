# Feature Specification: Azure Blob Storage emulator in the fastapi stack (#489)

**Feature Branch**: `feat/489-azurite-blob-emulator`

**Created**: 2026-12-10

**Status**: Draft

**Input**: Task #489, roadmap item T-74 of epic E7 (#379). report-service moves its report files
from PostgreSQL (`bytea`, a recorded deviation from GR-DATA-018) to Azure Blob Storage in its E5
(task T-03, AdamixD/ai-factory-report-service#57). Its local development and its CI need a Blob
endpoint, but `api/compose.yaml` and `.github/workflows/fastapi.yml` are managed by core, so the
product cannot add one. Core adds the Azurite emulator, opt-in, so that products without Blob
storage pay nothing. Deployment to Azure (US-31, #488) is out of scope: the maintainer's standing
decision of 2026-12-08 is no deployment to Azure resources.

## Clarifications

### Session 2026-12-10 (feature grilling of #489, the coordinator as the maintainer's proxy)

- Q: How does the managed compose file carry the emulator? → A: a service `azurite` under the
  profile `blob`: the Azurite image pinned by digest, the Blob service only, in-memory persistence
  (no volume), port `${BLOB_PORT:-10000}`, a health check so `--wait` works. It starts only when
  named (`up -d --wait db idp azurite`); a plain `up` and `up db idp` start nothing new.
- Q: What makes CI start it? → A: the lock file is the opt-in: the job `API database` starts
  `azurite` from `api/compose.yaml` (the one pin) only when `api/uv.lock` locks the package
  `azure-storage-blob`. The other jobs do not start it; tests that need it are marked `db`. The
  trigger is documented for products.
- Q: Which settings names, and which credentials? → A: `BLOB_CONNECTION_STRING` – local and CI
  only, value `UseDevelopmentStorage=true`, so the emulator's well-known key is in no file;
  `BLOB_ACCOUNT_URL` – production, `https://<account>.blob.core.windows.net` with managed identity
  (wired by US-31, nothing deployed here); `BLOB_CONTAINER` – the container's name. A commented
  block in the template's `.env.example` and the stack's docs; no field in the template's
  `Settings`. The product's code refuses a connection string in production, as GR-AUTH-005
  refuses local OIDC profiles.
- Q: Does core ship a managed Blob adapter? → A: no, not now: the product adds
  `azure-storage-blob` (MIT) under its licence check and writes its own adapter; revisit with
  US-31 or a second consumer.
- Q: How does core prove it? → A: the golden slice's run gains a Blob step (core only, core CI
  `Template smoke (fastapi)`): the Blob SDK added to the temporary product, a test marked `db`
  that puts, reads and deletes a blob against the emulator. A unit test pins the workflow step.
  The template smoke stays as it is, which shows nothing changes for a product without Blob.
- Q: Which path, which records, is it breaking? → A: the full Spec Kit path; no ADR and no new
  requirement; not breaking under ADR-0074 (only additions; the workflow change is warning W1).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A product developer runs Blob tests locally (Priority: P1)

A developer of a product that stores files in Azure Blob Storage starts the emulator from the
managed compose file next to PostgreSQL and the local issuer, sets the connection string from
`.env.example`, and runs the product's tests marked `db` that put, read and delete blobs.

**Why this priority**: without a local endpoint the product cannot develop or test its Blob code
(report-service T-03 is blocked on it).

**Independent Test**: in a product made by `factory init --stack fastapi` with
`azure-storage-blob` added, start `azurite` from `api/compose.yaml` and run a test marked `db`
that puts, reads and deletes a blob.

**Acceptance Scenarios**:

1. **Given** a product with the managed `api/compose.yaml`, **When** the developer runs
   `docker compose -f api/compose.yaml up -d --wait db idp azurite`, **Then** the emulator's Blob
   endpoint answers on `127.0.0.1:${BLOB_PORT:-10000}` once the command returns.
2. **Given** the emulator is running and `BLOB_CONNECTION_STRING=UseDevelopmentStorage=true`,
   **When** a test marked `db` creates a container, puts a blob, reads it and deletes it, **Then**
   the read returns the bytes put and the blob is gone afterwards.
3. **Given** the emulator is running, **When** the developer runs
   `docker compose -f api/compose.yaml --profile blob down`, **Then** no emulator container and no
   blob data are left.

---

### User Story 2 - The product's CI runs the same tests (Priority: P1)

A product that locks `azure-storage-blob` gets the emulator in its CI job `API database` without
editing the managed workflow.

**Why this priority**: the acceptance of #489 asks for the tests locally and in CI; the workflow
is managed, so the product cannot add the service itself.

**Independent Test**: read the managed workflow: the job `API database` starts `azurite` from the
product's `api/compose.yaml` before its `pytest -m 'db and not contract'` step, only when
`api/uv.lock` locks `azure-storage-blob`, and passes `BLOB_CONNECTION_STRING` to that step.

**Acceptance Scenarios**:

1. **Given** `api/uv.lock` locks `azure-storage-blob`, **When** the job `API database` runs,
   **Then** it starts `azurite` from `api/compose.yaml` and waits until it is healthy before the
   tests marked `db`.
2. **Given** the job started the emulator, **When** the tests marked `db` run, **Then**
   `BLOB_CONNECTION_STRING` is `UseDevelopmentStorage=true` in their environment.
3. **Given** the scope job skips the API jobs (ADR-0061), **When** the job `API database` runs,
   **Then** it starts nothing.

---

### User Story 3 - A product without Blob storage pays nothing (Priority: P1)

A product that does not use Blob storage sees no new container, no new image pull and no new
required setting, locally or in CI.

**Why this priority**: the managed files reach every `fastapi` product with the next sync; the
issue's acceptance requires that nothing changes for those that do not use Blob.

**Independent Test**: the template smoke and the golden slice's existing steps pass unchanged on a
product made by `factory init --stack fastapi`, whose lock does not contain `azure-storage-blob`.

**Acceptance Scenarios**:

1. **Given** a product without `azure-storage-blob` in `api/uv.lock`, **When** the job `API
   database` runs, **Then** it starts no emulator and pulls no Azurite image.
2. **Given** the same product, **When** the developer runs
   `docker compose -f api/compose.yaml up -d --wait db idp` or a plain `docker compose up -d`,
   **Then** no emulator starts.
3. **Given** the same product, **When** it runs its app, **Then** no Blob setting is required (the
   `.env.example` block is commented out and the template's `Settings` has no Blob field).

---

### User Story 4 - The developer knows how to opt in and which names to use (Priority: P2)

A developer or agent working in a product finds, in the managed compose file, the stack's docs
and the `af-fastapi` skill, how to opt in (lock `azure-storage-blob`), how to start and stop the
emulator, and the settings names for local, CI and production.

**Why this priority**: the opt-in has no switch of its own; it must be discoverable.

**Independent Test**: the comment of the `azurite` service, the stack's `tech.md` section and
`af-fastapi` name the trigger, the start and stop commands and the three settings names.

**Acceptance Scenarios**:

1. **Given** a product synced with this change, **When** the developer reads `api/compose.yaml`,
   **Then** the `azurite` service's comment names the profile, the start and stop commands, the CI
   trigger and `BLOB_CONNECTION_STRING=UseDevelopmentStorage=true`.

### Edge Cases

- `BLOB_PORT` other than 10000: `UseDevelopmentStorage=true` always means `127.0.0.1:10000`; a
  developer who moves the port sets an explicit connection string with the emulator's documented
  account (outside the repository). The docs say so.
- A plain `docker compose -f api/compose.yaml down` leaves a service started under a profile
  running: the docs name `--profile blob down` (as `--profile app` already needs).
- The image's services under the profile `app` (`migrate`, `app`) do not reach the emulator at
  `127.0.0.1` from inside a container, as they do not reach `idp`; local development of Blob code
  keeps `uv run uvicorn`. Out of scope.
- A product that uses another Blob client than `azure-storage-blob`: it does not trigger the CI
  step; the documented opt-in is that package.
- A newer `azure-storage-blob` than the pinned emulator knows: the emulator runs with
  `--skipApiVersionCheck`, so a newer service version is accepted.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The managed `api/compose.yaml` of the stack `fastapi` MUST define a service `azurite`
  under the profile `blob`: the Azurite image pinned by digest, the Blob service only, no volume,
  the host port `${BLOB_PORT:-10000}`, and a health check that `--wait` uses.
- **FR-002**: Starting the existing services (`up -d --wait db idp`, a plain `up -d`, `--profile
  app`) MUST NOT start `azurite`.
- **FR-003**: The managed workflow's job `API database` MUST start `azurite` from the product's
  `api/compose.yaml` and wait for it before its tests marked `db` exactly when `api/uv.lock` locks
  the package `azure-storage-blob` and the scope job did not skip the API jobs; no other job
  starts it.
- **FR-004**: When the job started the emulator, its tests marked `db` MUST run with
  `BLOB_CONNECTION_STRING=UseDevelopmentStorage=true`.
- **FR-005**: No repository file MUST hold the emulator's account key.
- **FR-006**: The template's `.env.example` MUST name `BLOB_CONNECTION_STRING`, `BLOB_ACCOUNT_URL`
  and `BLOB_CONTAINER` in a commented block; the template's `Settings` MUST NOT gain a Blob field.
- **FR-007**: The golden slice's run MUST prove, on a product made by `factory init --stack
  fastapi` with `azure-storage-blob` added, that a test marked `db` puts, reads and deletes a blob
  against the managed `azurite`, and that the workflow's opt-in condition holds for that lock and
  not for the template's.
- **FR-008**: A unit test in core MUST pin the workflow step: the service started is the compose
  file's `azurite`, in the job `API database` only, under the lock condition, before the `db`
  tests.
- **FR-009**: The template smoke MUST pass unchanged.
- **FR-010**: The managed compose comment, the stack's `tech.md` section, the skill `af-fastapi`
  and core's `docs/tech.md` MUST describe the service, the opt-in, the settings names and the stop
  command; the stack's `structure.md` section and core's `docs/structure.md` MUST name the service,
  its profile and the opt-in.

### Key Entities

- **Emulator service**: the compose service `azurite`, profile `blob`, pinned image, Blob only.
- **Opt-in signal**: `api/uv.lock` locking the package `azure-storage-blob`.
- **Blob settings**: `BLOB_CONNECTION_STRING` (local and CI), `BLOB_ACCOUNT_URL` (production),
  `BLOB_CONTAINER`.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The golden slice's Blob step passes: put, read and delete of one blob against the
  emulator started from the managed compose file, locally and in core CI `Template smoke
  (fastapi)`.
- **SC-002**: The template smoke of `fastapi` passes with no change to its steps.
- **SC-003**: The unit tests of the managed workflow pass, the new pin included.
- **SC-004**: report-service can move T-03 out of `planned` once the next core release carries the
  change, with no change to its managed files.

## Assumptions

- Products use the Azure SDK package `azure-storage-blob` for Blob storage (the issue names it).
- Azurite 3.38.0 (built 2026-11-18) is the pinned version; a later pin changes only in core.
- GitHub-hosted runners have Docker Compose v2 (the job `API image` already uses `api/compose.yaml`).
- The production path (managed identity, the storage account, its region) comes with US-31.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #489 | issue body, 2026-12-10 | scope and acceptance |
| #488 | US-31, issue body | context only: the Azure deployment that is out of scope |
| AdamixD/ai-factory-report-service#57 | report-service E5 grilling | the request (T-03) |
| ADR-0055 | accepted | managed compose pattern, images pinned by digest |
| ADR-0047 | accepted | stack package rules: `managed:` files reach products |
| ADR-0061 | accepted | CI scope: a skipped job starts nothing |
| ADR-0074 | accepted | breaking-change definition |
| ADR-0045 | accepted | local issuer pattern (GR-AUTH-005), mirrored for the connection string |
| GR-DATA-018 | policy `data-model` | binary content outside the row |
| GR-SEC-001, GR-SEC-002 | policy `secrets` | no key in files, `.env.example` placeholders |
| T-74 | docs/roadmap.md, E7 | the roadmap item |
