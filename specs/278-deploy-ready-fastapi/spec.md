# Feature Specification: Deploy-ready `fastapi` service (US-26)

**Feature Branch**: `feat/278-deploy-ready-fastapi`

**Created**: 2026-12-08

**Status**: Draft

**Input**: Issue #278 (roadmap US-26, epic E4 #277) with its sub-issue #323. A `fastapi` product
made by core gets a container image with a product hook for extra system packages, a production
server, database migrations run as a separate step, a readiness probe that checks the database
beside `/health`, and the image built and smoke-tested in the managed CI workflow. The scope follows
the roadmap row, not the issue body: deployment to Azure, the ADR on the Azure target service and
the Azure runbook moved to US-31 (E7) on 2026-12-08 (issue comment). Binding from T-30 (spec
`specs/329-problem-responses/`): the production server and any proxy never answer 413 below the
application's body limit (`MAX_BODY_SIZE`, 10 MiB by default).

## Clarifications

### Session 2026-12-08 (feature grilling round 1; the maintainer's answers relayed by the coordinating session; every answer is the recommended option)

- Q1: Which production server? → A: Uvicorn (already a dependency), one process per container by
  default (the platform scales replicas), started by a managed `scripts/serve.py` that reads its own
  settings (`PORT`, `WEB_CONCURRENCY`, `FORWARDED_ALLOW_IPS` with loopback as the default, a graceful
  shutdown timeout) and logs through the application's JSON logger. Uvicorn 0.55 has no request body
  limit (only `limit_concurrency`, a 503), so it never answers 413 itself. Not chosen: Gunicorn with
  `uvicorn-worker`, Granian, Hypercorn.
- Q2: Which base image? → A: the official `python:3.14-slim-trixie` and `uv` from
  `ghcr.io/astral-sh/uv`, both pinned by digest; a multi-stage build (a build stage runs `uv sync
  --locked --no-dev` and compiles bytecode; the runtime stage holds only the environment and the
  code, no compilers); a non-root user (UID 10001). Not chosen: Ubuntu with Python from `uv`,
  distroless or Chainguard.
- Q3: Who owns the image files? → A: `api/Dockerfile` and its ignore file are managed: core's fixes
  (a new base digest) reach products through sync; a product customises the image only through
  hooks. A product with its own `api/Dockerfile` gets a sync conflict.
- Q4: What is the build context? → A: the repository root (`docker build -f api/Dockerfile .`), so
  the image holds `contracts/upstreams.yaml` where `app/core/upstream.py` looks for it; the ignore
  file `api/Dockerfile.dockerignore` is an allowlist, so `.env` never enters the context.
- Q5 (#323): The hook for system packages? → A: the product's `api/system-packages.txt` (a template
  file, empty but for comments; one Debian package per line), installed by the image's runtime stage
  and by the CI jobs `API test`, `API database` and `API image` on the runner. A name must exist on
  Debian (the image) and Ubuntu (the runner). macOS development: `sections/tech.md` says to install
  the libraries with Homebrew and to export `DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib` in the
  shell (the dynamic loader reads it at process start; `.env` is read too late).
- Q6 (#323): Licences of native libraries? → A: every line of `system-packages.txt` carries the
  package's licence and the reason it is needed; the image smoke refuses a line without them; the
  product reviews its system libraries and the approval follows the organisation's legal policy, as
  for `licence-exceptions.toml`; ADR-0024's Python allowlist is unchanged. The transitive packages
  `apt` pulls in are not covered (a full software bill of materials of the image belongs with the
  registry in US-31).
- Q7: Migrations as a separate step? → A: a managed `scripts/migrate.py` runs `alembic upgrade head`
  under a PostgreSQL advisory lock (a second run at the same time waits, then finds nothing to do),
  logs JSON and exits non-zero on failure; the same image runs it with another command (`python -m
  scripts.migrate`); `compose.yaml` gets a `migrate` service, and the `app` service waits for its
  successful completion. The application never migrates at start.
- Q8: The readiness probe? → A: `GET /ready` beside `/health` (liveness, unchanged, no
  dependencies), outside the exported schema and `/v1`, without authentication; 200
  `{"status": "ok"}` or a 503 problem document (no details, as every 5xx). It checks the database
  connection with a short timeout and that migrations are not behind: the database's Alembic
  revision is the code's head, or a revision the code does not know (a newer release, so old
  replicas stay ready during a rolling deployment with expand/contract); a known older revision or
  no version table is 503. A managed module `app/core/readiness.py` holds it; the template `main.py`
  includes it; an existing product adds one line (sync runbook).
- Q9: Does readiness also check the identity provider of US-27 (JWKS or the token endpoint)? → A: no,
  the database only. The identity provider is a shared external dependency: when it is down, every
  replica would become unready at once and a partial outage would become a full one; the cached
  JWKS keeps validating tokens, and outbound token requests fail per call. The provider's health
  belongs to monitoring.
- Q10: The image build in CI? → A: a new job `API image` in the managed `fastapi.yml` (behind the
  same `CI scope`): `docker buildx` with the GitHub Actions cache, no publishing; then a managed
  `scripts/image_smoke.py` runs through `compose.yaml` (services `db`, `migrate`, `app`, profile
  `app`): `/ready` is 503 before the migration and 200 after it, `/health` is 200, an oversize body
  through the server is a 413 problem document, a body at the limit is not refused by the server, the
  system packages are installed, and the process is not root. The template smoke (`stack.yaml`
  `smoke:`) runs the same steps. Registry and tags: US-31.
- Q11: An image vulnerability scan? → A: not now; a separate item with the registry in US-31.
- Q12: The test of the T-30 binding? → A: a managed `tests/test_serve.py` starts `python -m
  scripts.serve` (the image's command) as a subprocess and checks that a declared length over the
  limit and a chunked body over it are 413 problem documents and that a body at the limit reaches
  the application; it runs in `API test` without Docker; the image smoke repeats the declared case
  through the container.
- Q13: The backend contract and an ADR? → A: three new keys in the table "The backend contract" of
  `stacks/README.md` (`image`, `migrate-step`, `readiness`), each with its file and smoke step in
  `stack.yaml`, so a later `node` package gives them too; and ADR-0075 (proposed), "A deploy-ready
  backend: image, production server, a separate migration step and readiness", the
  platform-independent part US-31 builds on.
- Q14: Is the pull request breaking (ADR-0074)? → A: yes, `feat(fastapi)!: #278 deploy-ready
  service: image, production server, migration step, readiness probe`. ADR-0074 point 1.5: the new
  job `API image` is a stricter check an unchanged product can fail (report-service needs
  `system-packages.txt` for WeasyPrint; a product with its own `api/Dockerfile` conflicts with the
  new managed file; `/ready` needs a line in `main.py`). The description and
  `docs/runbooks/product-sync.md` say what a product does.

### Session 2026-12-08 (after review round 1; the maintainer's answer relayed by the coordinating session)

- Q15 (#370, found by part A): an endpoint that reads the raw body (`request.body()`,
  `request.stream()`) answers a chunked body over the limit with 500, because the template's `trace`
  middleware (`BaseHTTPMiddleware`) wraps the limit's 413 in an exception group. Fix it here or
  later? → A: here, inside US-26: unwrap an exception group whose only member is a 413
  `HTTPException` into the 413 problem, with a rule test for both raw reads.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The product ships a production image (Priority: P1)

A product team builds one container image from its repository and runs it on any container platform:
the image starts the production server as a non-root user, holds only what the service needs at
runtime, and installs the system libraries the product declares (for example WeasyPrint's Pango and
HarfBuzz for report-service).

**Why this priority**: without an image nothing is deployable; every later item (US-31's Azure
deployment) consumes it.

**Independent Test**: in a fresh product, build the image from the repository root and start it
against the compose database; `/health` answers 200, the process is not root, and a package listed
in `system-packages.txt` is installed.

**Acceptance Scenarios**:

1. **Given** a fresh product, **When** `docker build -f api/Dockerfile .` runs at its root, **Then**
   the image builds from the lock file without development dependencies, and its default command
   starts the production server on port 8000.
2. **Given** the image, **When** it runs, **Then** the server process runs as a non-root user and
   logs one JSON object per line (GR-LOG-001).
3. **Given** a line `libpango-1.0-0  # LGPL-2.1-or-later – PDF rendering` in `system-packages.txt`,
   **When** the image is built, **Then** the package is installed in the runtime stage, and the CI
   test jobs install it on the runner too.
4. **Given** a line without a licence or a reason, **When** the image is built or smoke-tested,
   **Then** it fails and names the line.
5. **Given** a `.env` file in `api/`, **When** the image is built, **Then** the file is not in the
   build context.
6. **Given** a product with `contracts/upstreams.yaml`, **When** the image runs, **Then** the
   upstream factory reads the same list as in development; without the file, the image still builds.

---

### User Story 2 - The body limit holds through the production server (Priority: P1)

A client sends a body larger than the application's limit through the production server; it gets
the application's 413 problem document, never a server's own answer. A body at the limit reaches
the application.

**Why this priority**: the T-30 binding (GR-ERR-003 for every error) depends on the server choice.

**Independent Test**: `tests/test_serve.py` starts the production server command and sends the
three bodies; the image smoke repeats the declared case through the container.

**Acceptance Scenarios**:

1. **Given** the production server with the default limit, **When** a request declares
   `Content-Length` of the limit plus one byte, **Then** the answer is 413
   `application/problem+json`.
2. **Given** the same server, **When** a chunked request streams more than the limit, **Then** the
   answer is the same 413 problem document.
3. **Given** the same server, **When** a body of exactly the limit is sent, **Then** the application
   receives all of it.
4. **Given** an endpoint that reads the raw body (`request.body()` or `request.stream()`), **When** a
   body over the limit is declared or streamed, **Then** the answer is the 413 problem document, not
   500 (#370).

---

### User Story 3 - Migrations run as their own step (Priority: P1)

An operator (or the deployment platform of US-31) runs the image's migration command before a
release starts serving; two runs at the same time do not race; the application never migrates at
start.

**Why this priority**: migrating at start races between replicas and couples a schema change to
every restart.

**Independent Test**: on a fresh database, run the migration command twice at the same time: both
end with exit code 0 and the database is at head; the application started without it reports
not-ready.

**Acceptance Scenarios**:

1. **Given** an empty database, **When** `python -m scripts.migrate` runs, **Then** the database is
   at the code's head and the command exits 0.
2. **Given** two runs started at the same time, **When** both end, **Then** both exit 0 and the
   migrations ran once.
3. **Given** a failing migration, **When** the command runs, **Then** it exits non-zero and logs the
   failure as JSON.
4. **Given** `compose.yaml` with the profile `app`, **When** the `app` service starts, **Then** the
   `migrate` service has completed successfully first.

---

### User Story 4 - The platform knows when a replica is ready (Priority: P1)

The platform's readiness probe calls `/ready`: a replica that cannot reach its database, or whose
database is behind the code's migrations, gets no traffic; a replica of the previous release stays
ready while the next release's expand migration has run.

**Why this priority**: liveness alone sends traffic to replicas that can only answer 500.

**Independent Test**: with the database at head `/ready` is 200; with an empty database or an
unreachable one it is a 503 problem document; with a revision the code does not know it is 200.

**Acceptance Scenarios**:

1. **Given** a reachable database at the code's head, **When** `/ready` is called, **Then** it
   answers 200 `{"status": "ok"}`.
2. **Given** an unreachable database, **When** `/ready` is called, **Then** it answers 503 with a
   problem document within a few seconds, and logs the reason.
3. **Given** a database without the version table or at a known older revision, **When** `/ready`
   is called, **Then** it answers 503.
4. **Given** a database at a revision the code does not know, **When** `/ready` is called, **Then**
   it answers 200.
5. **Given** the identity provider is down, **When** `/ready` is called, **Then** the answer depends
   only on the database.
6. **Given** the exported OpenAPI schema, **When** the gates run, **Then** `/ready` is not in it and
   needs no token, as `/health`.

---

### User Story 5 - CI builds and smoke-tests the image (Priority: P2)

Every pull request of a product (unless `CI scope` skips the API) builds the image with a cache and
runs the image smoke; core's template smoke does the same for a fresh product.

**Why this priority**: the image breaks only where it is built; building it in CI is the acceptance
of this item.

**Independent Test**: the job `API image` of `fastapi.yml` and the template smoke pass for a fresh
product and fail when the image smoke finds a defect.

**Acceptance Scenarios**:

1. **Given** a product pull request that touches `api/`, **When** CI runs, **Then** `API image`
   builds the image without publishing it and runs `scripts/image_smoke.py` against it.
2. **Given** a documentation-only pull request, **When** CI runs, **Then** `API image` reports a skip
   notice and passes, as the other API jobs.
3. **Given** core's `Template smoke`, **When** it runs the `fastapi` smoke, **Then** it builds the
   image and runs the same image smoke.

### Edge Cases

- `system-packages.txt` missing (a product made before this change): the image builds and the CI
  steps install nothing; the runbook asks the product to add the file.
- `contracts/upstreams.yaml` missing: the image builds; the upstream factory finds no upstreams, as
  in development.
- A product with no migration yet (the fresh template): `/ready` checks the connection only, and the
  migration command succeeds without doing anything.
- Two Alembic heads: refused already by the database checks (ADR-0039); readiness treats the database
  as current only at a head.
- A database that hangs instead of refusing: the probe answers 503 within its timeout, never blocks
  the probe of the platform for longer.
- `WEB_CONCURRENCY` above 1: the server starts that many worker processes; each configures JSON logs.
- SIGTERM from the platform: the server stops accepting connections and finishes running requests
  within the graceful shutdown timeout.
- A proxy in front with a lower body limit: forbidden (T-30); documented for US-31.
- The local profile of OIDC inside the image: the image defaults to `ENVIRONMENT=production`, where a
  local profile is refused (GR-AUTH-005); the compose `app` service sets `development`.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The stack MUST deliver a managed `api/Dockerfile` that builds from the repository root
  with a multi-stage build on `python:3.14-slim-trixie` and `uv`, both pinned by digest, installs the
  locked runtime dependencies only (`uv sync --locked --no-dev`), copies only `app/`, `migrations/`,
  `scripts/`, `alembic.ini` and `contracts/upstreams.yaml` (when present) beside the environment,
  runs as UID 10001, sets `ENVIRONMENT=production`, exposes port 8000 and starts `python -m
  scripts.serve`.
- **FR-002**: The stack MUST deliver a managed `api/Dockerfile.dockerignore` that allows only the
  files of FR-001, `api/pyproject.toml`, `api/uv.lock`, `api/.python-version` and
  `api/system-packages.txt` into the build context.
- **FR-003**: The template MUST hold `api/system-packages.txt`: comments, then one package per line
  as `<debian-package>  # <licence> – <reason>`. A managed `scripts/system_packages.py` (standard
  library only, Python 3.12 compatible for the runner) MUST list the names and refuse a line
  without a valid name, licence or reason; a missing file lists nothing.
- **FR-004**: The image's runtime stage and the CI jobs `API test`, `API database` and `API image`
  MUST install the packages of FR-003 with `--no-install-recommends`.
- **FR-005**: A managed `scripts/serve.py` MUST start Uvicorn with `app.main:app` (or `--app`), with
  the host and port from arguments (default `127.0.0.1` and `PORT`, 8000), workers from
  `WEB_CONCURRENCY` (1), trusted proxies from `FORWARDED_ALLOW_IPS` (loopback), a graceful shutdown
  timeout, no server header, and the application's JSON logging instead of Uvicorn's own log
  configuration. It MUST NOT set any request body limit.
- **FR-006**: A managed `tests/test_serve.py` MUST start `scripts.serve` in a subprocess and prove
  User Story 2 (declared oversize, chunked oversize, body at the limit) and that its log lines are
  JSON entries of the log schema.
- **FR-007**: A managed `scripts/migrate.py` MUST run `alembic upgrade head` while holding a
  PostgreSQL advisory lock, log JSON events before and after (revisions from and to), exit 0 on
  success and non-zero on failure; a managed test MUST prove two concurrent runs both succeed.
- **FR-008**: A managed `app/core/readiness.py` MUST provide a router with `GET /ready` (outside the
  schema) that answers 200 `{"status": "ok"}` when the database answers within the timeout and its
  migration state is current or ahead (Q8), and a 503 problem document otherwise, logging the reason
  as an event; it MUST NOT check the identity provider.
- **FR-009**: The template `app/main.py` MUST include the readiness router; `/health` stays as it is.
- **FR-010**: The managed `compose.yaml` MUST gain the services `migrate` and `app` under the
  profile `app`, built from the repository root, configured for the compose `db`, with `app`
  depending on `migrate` completing successfully and `migrate` on `db` being healthy; `docker
  compose up -d --wait db idp` MUST keep starting only those two.
- **FR-011**: A managed `scripts/image_smoke.py` MUST run the checks of Q10 against a given image on
  a throwaway database of the compose `db`, clean up after itself and exit non-zero on the first
  failed check with a message naming it.
- **FR-012**: The managed `fastapi.yml` MUST gain the job `API image` (skip behaviour of ADR-0061 as
  the other API jobs) that builds the image with Buildx and the GitHub Actions cache, without
  publishing, and runs the image smoke.
- **FR-013**: `stacks/fastapi/stack.yaml` MUST list the new managed files, run the image build and
  the image smoke in `smoke:`, and declare the backend-contract keys `image`, `migrate-step` and
  `readiness`; `stacks/README.md` MUST define those keys.
- **FR-014**: `stacks/fastapi/sections/tech.md` and `structure.md`, `skills/af-fastapi`, and
  `docs/runbooks/product-sync.md` MUST describe the image, the hook and its licence line, macOS
  development, the server and its settings, the migration step, readiness and what an existing
  product does at sync.
- **FR-015**: ADR-0075 (proposed) MUST record the platform-independent deploy shape of Q1–Q13 and
  the roadmap row of US-26 MUST record the T-30 binding in its Notes.
- **FR-016** (#370): `app/core/problems.py` MUST turn an exception group whose only member is a 413
  `HTTPException` into the 413 problem, in the `trace` middleware of `app/main.py` and in the
  handler of unexpected errors; a GR-ERR-003 rule test MUST cover a raw read and a streamed read
  over the limit.

### Key Entities

- **Image**: the one deployable artefact of the backend, built from the repository root.
- **System package list**: the product's Debian packages with a licence and a reason each.
- **Migration step**: the command that brings the database to the code's head, once per release.
- **Readiness**: whether a replica may take traffic: database reachable and migrations not behind.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: In a fresh product, the template smoke builds the image and the image smoke passes all
  its checks.
- **SC-002**: The three body cases of User Story 2 pass through the production server, with the
  default 10 MiB limit.
- **SC-003**: `/ready` answers 503 within 5 seconds when the database does not answer.
- **SC-004**: Two concurrent migration runs on one database both exit 0.
- **SC-005**: The golden slice and every core check of `AGENTS.md` pass with the change.

## Assumptions

- The next product is made from v0.3.0; existing products (report-service run1, archived) follow the
  sync runbook.
- GitHub-hosted runners have Docker with Buildx and Compose 2.24 or later (`env_file` with
  `required: false`).
- Registry, tags, image signing, vulnerability scan and the Azure deployment are US-31.
- No new FR row: the issue names none (`FR: –`); the decisions live in ADR-0075.
- `oidc.py`, `auth.py` and the US-27 files are not changed.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #278 | issue body and the scope comment of 2026-12-08 | scope of US-26 |
| #323 | issue body | the system package hook, macOS, native licences |
| #370 | issue body | a raw read over the body limit answers 500 |
| US-26, US-31 | `docs/roadmap.md`, E4 and E7 | scope boundary with Azure |
| T-30 | `specs/329-problem-responses/spec.md`, Clarifications P1 | the body limit binding |
| ADR-0024 | accepted | Python licence allowlist, unchanged |
| ADR-0039 | accepted | expand/contract, one head |
| ADR-0045 | accepted | OIDC, local profiles refused in production |
| ADR-0047 | accepted | stack packages, the backend contract |
| ADR-0055 | accepted | PostgreSQL pinned by digest in compose |
| ADR-0061 | accepted | CI scope skips |
| ADR-0074 | proposed | the breaking-change definition |
| https://www.uvicorn.org/settings/ | Uvicorn 0.55 settings | server options |
| https://docs.astral.sh/uv/guides/integration/docker/ | uv Docker guide | build stage |
