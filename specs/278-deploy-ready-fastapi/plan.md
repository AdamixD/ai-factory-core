# Implementation Plan: Deploy-ready `fastapi` service (US-26)

**Branch**: `feat/278-deploy-ready-fastapi` | **Date**: 2026-12-08 | **Spec**: [spec.md](spec.md)

## Summary

A managed image (`api/Dockerfile`, its allowlist ignore file) built from the repository root on
`python:3.14.10-slim-trixie` with `uv`, the product's system packages from `api/system-packages.txt`
(#323), the production server `scripts/serve.py` (Uvicorn, no body limit of its own), the migration
step `scripts/migrate.py` under an advisory lock, the readiness router `app/core/readiness.py`
(`GET /ready`: database and migration state), the compose services `migrate` and `app`, the image
smoke `scripts/image_smoke.py`, and the CI job `API image`. ADR-0075 records the shape; three new
backend-contract keys make a later backend give the same.

## Technical Context

**Language**: Python 3.14 (template), Dockerfile, GitHub Actions YAML, Markdown.
**New dependencies**: none in `pyproject.toml`. Images: `python:3.14.10-slim-trixie@sha256:f57c4c23b985d95deea5bc5249e2f9c8a512b4cc9d5d3fd31900cbd2f5f0a604`,
`ghcr.io/astral-sh/uv:0.13.13@sha256:b22461f453ec935bce4a4c3f81f6a0b108868936a28d19ba268187a561bb27af`.
Actions: `docker/setup-buildx-action@f87e5991a6d7451dcb8d9637bfbc97413f497069` (v4.4.1),
`docker/build-push-action@c3c9e263c25d99ce0380d002d59b67737d91b0dc` (v7.4.0).
**Testing**: the template's pytest (new managed tests), the template smoke (`stack.yaml` `smoke:`
including the image build and the image smoke), the golden slice, core's checks.
**Constraints**: US-27 files untouched (`upstream.py`, `oidc*.py`, `auth.py`, `dev_token.py`,
`idp/**`); shared files (`pyproject.toml`, `uv.lock`, `.env.example`, `settings.py`, `stack.yaml`,
`skills/af-fastapi/SKILL.md`, `docs/runbooks/product-sync.md`) get only added lines in their own
section. Managed modules never depend on a template field added by this change (a product's
template files are older): new settings live in the managed module that reads them.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec-driven | Pass – spec, plan, tasks; grilling Q1–Q14 in the spec |
| II. `docs/` is the living state | Pass – stack sections, `af-fastapi`, the sync runbook, ADR-0075, roadmap row in this pull request |
| VII. Decisions are recorded | Pass – ADR-0075 (proposed) |
| VIII. English | Pass |

## Design decisions

1. **Dockerfile** (managed, `api/Dockerfile`). Stages: `uv` (the pinned uv image), `build`
   (`WORKDIR /srv/api`; `COPY api/pyproject.toml api/uv.lock api/.python-version`; `uv sync --locked
   --no-dev --no-install-project` with a cache mount; `UV_COMPILE_BYTECODE=1`, `UV_LINK_MODE=copy`,
   `UV_PYTHON_DOWNLOADS=never`, `UV_PROJECT_ENVIRONMENT=/srv/api/.venv`), `runtime` (the system
   packages, a user `api` with UID/GID 10001, the environment from `build`, `COPY contract[s]
   /srv/contracts/` – a wildcard so a product without `contracts/` builds, and the ignore file lets
   only `upstreams.yaml` in – then `alembic.ini`, `migrations/`, `scripts/`, `app/`).
   `upstream.py` reads `parents[3]` of `/srv/api/app/core/upstream.py`, that is `/srv/contracts/`.
   `ENV PATH=/srv/api/.venv/bin:$PATH PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
   ENVIRONMENT=production`; `USER 10001`; `EXPOSE 8000`; `CMD ["python", "-m", "scripts.serve",
   "--host", "0.0.0.0"]` (the default host in code stays loopback: ruff S104). No `HEALTHCHECK`
   (platforms probe `/health` and `/ready`; compose has its own).
2. **Ignore file** `api/Dockerfile.dockerignore` (BuildKit reads `<Dockerfile>.dockerignore` before
   the root one): `*`, then `!` for `api/pyproject.toml`, `api/uv.lock`, `api/.python-version`,
   `api/alembic.ini`, `api/app/`, `api/migrations/`, `api/scripts/`, `api/system-packages.txt`,
   `contracts/upstreams.yaml`; then `**/__pycache__`, `**/.env`, `**/.env.*` excluded again.
   Verified: a missing `contracts/` and a missing `system-packages.txt` build with the wildcard
   copies.
3. **System packages** (#323). Template `api/system-packages.txt`: a comment block explaining the
   line format `<package>  # <licence> – <reason>` (the dash may be `–` or `-`), the Debian/Ubuntu
   rule, the review rule, and no package. Managed `scripts/system_packages.py`, standard library,
   Python 3.12 syntax (the runner's `python3`): `names [FILE]` prints the names one per line after
   validating; `check [FILE]` validates only; a missing file is empty; a problem prints
   `<file>:<line>: <what>` and exits 1. Name pattern `^[a-z0-9][a-z0-9+.-]+$` (Debian policy), no
   version pins. Runtime stage: `COPY api/system-packages.tx[t] api/scripts/system_packages.py
   /tmp/sp/`, then `names` → `apt-get update && apt-get install -y --no-install-recommends … && rm
   -rf /var/lib/apt/lists/*` only when non-empty. CI jobs `API test`, `API database`, `API image`: a
   step `python3 scripts/system_packages.py names` piped into `sudo apt-get install` when non-empty.
   Managed `tests/test_system_packages.py` covers the format.
4. **Server** (managed `scripts/serve.py`). `ServerSettings(BaseSettings)` in the module (no
   template field): `port` (`PORT`, 8000), `web_concurrency` (`WEB_CONCURRENCY`, 1, ≥1),
   `forwarded_allow_ips` (`FORWARDED_ALLOW_IPS`, `127.0.0.1`), `graceful_shutdown_timeout`
   (`GRACEFUL_SHUTDOWN_TIMEOUT`, 25 s, below the usual 30 s termination grace). Arguments `--app`
   (default `app.main:app`), `--host` (default `127.0.0.1`), `--port`. It calls the application's
   `configure_logging` and `uvicorn.run(app, host, port, workers, proxy_headers=True,
   forwarded_allow_ips, timeout_graceful_shutdown, log_config=None, server_header=False)`:
   `log_config=None` leaves Uvicorn's loggers to propagate to the application's JSON handler. No
   limit argument (none exists for bodies; `limit_concurrency` stays unset so the server never
   answers 503 itself).
5. **Raw HTTP probe** (managed `scripts/http_probe.py`, standard library): one request over a
   socket with exact control of `Content-Length`, chunked transfer and `Expect: 100-continue`
   (`request(host, port, method, path, *, size=0, chunked=False, timeout=30.0) -> Response(status,
   headers, body)`). With a body it sends `Expect: 100-continue` and the body only after `100
   Continue`, so a server that answers 413 at once never races a reset with the client's upload;
   a chunked body is sent in 64 KiB chunks and reading stops at the first final response. Used by
   `test_serve.py` and `image_smoke.py`.
6. **Serve test** (managed `tests/test_serve.py`, `tests/serve_probe.py`). `serve_probe.py`:
   `app = create_app()` plus `POST /_probe` that reads the raw body and returns its length (the
   template has no operation that reads a body). The test starts `[sys.executable, "-m",
   "scripts.serve", "--app", "tests.serve_probe:app", "--port", <free>]` with the environment
   (`ENVIRONMENT=test`), waits for `/health`, and checks: `Content-Length` limit+1 → 413
   `application/problem+json` with status 413; chunked limit+1 → 413 problem; exactly the limit → 200
   `{"bytes": limit}`; every stderr line is a JSON object valid against
   `tests/rules/log-entry.schema.json`. The limit is `Settings().max_body_size` (10 MiB by default).
7. **Migration step** (managed `scripts/migrate.py`). `LOCK = 0x6166_6d69_6772_6174` (a fixed
   64-bit key, "afmigrat"). A connection takes `pg_advisory_lock(LOCK)` (logs
   `migration_lock_wait` first), reads the current revision, runs
   `alembic.command.upgrade(Config(api/alembic.ini), "head")` with `config.attributes["url"]`,
   logs `migration_finished` with `from`/`to`, releases the lock; any exception logs
   `migration_failed` with the exception and exits 1. Managed `tests/test_migrate.py` (`db`): two
   runs in threads on a fresh database both return 0; the database is at head; a lock held by
   the test delays a run until released.
8. **Readiness** (managed `app/core/readiness.py`). `router = APIRouter()`; `GET /ready`,
   `include_in_schema=False`, sync. `Probe` holds an engine made from `database_url(get_settings())`
   with `connect_args={"timeout": TIMEOUT}` (pg8000 socket timeout), `pool_size=1`,
   `max_overflow=0`, `pool_timeout=TIMEOUT`, `pool_pre_ping=True`; `TIMEOUT = 2.0`. `get_probe()`
   (cached) is a dependency tests override. `check()` runs `SELECT 1`, then reads `alembic_version`
   (`42P01` = no table) and compares with the script directory of `alembic.ini`:
   `migration_state(database, known, heads)` – a pure function: `"current"` when every database
   revision is a head, `"ahead"` when one is unknown to the code, `"behind"` when one is known but
   not a head or the table is empty while the code has revisions, `"none"` when the code has no
   revision (then the connection decides). 503 problem document (`problems.problem(503)`) for a
   connection error, a timeout or `"behind"`, logged as `readiness_failed` with `reason`; 200
   `{"status": "ok"}` otherwise. Managed `tests/test_readiness.py`: the pure function's cases
   without a database; with the `database` fixture (migrated to head) 200; an empty database 200
   when the code has no revision, otherwise 503; an unknown revision row 200; an unreachable port
   503 within 5 s; `/ready` absent from `app.openapi()`.
9. **main.py** (template): `from app.core import auth, problems, readiness` and
   `app.include_router(readiness.router)` beside `/health`.
10. **compose.yaml** (managed): services `migrate` and `app`, `profiles: [app]`, `image:
    ${API_IMAGE:-api:local}`, `build: {context: .., dockerfile: api/Dockerfile}`, `env_file: [{path:
    .env, required: false}]`, `environment` (`ENVIRONMENT: development`, `DB_HOST: db`, `DB_PORT:
    "5432"`, `DB_NAME`, `DB_USER`, `DB_PASSWORD` as for `db`, `OIDC_PROFILE`/`OIDC_ISSUER`/
    `OIDC_AUDIENCE` with the local defaults); `migrate`: `command: ["python", "-m",
    "scripts.migrate"]`, `depends_on: {db: {condition: service_healthy}}`; `app`: `ports:
    ["${APP_PORT:-8000}:8000"]`, `depends_on: {migrate: {condition:
    service_completed_successfully}}`. Calling `/v1` through the container with a local token needs an
    issuer the container reaches: documented as a limit; development keeps `uv run uvicorn`.
11. **Image smoke** (managed `scripts/image_smoke.py`, run from `api/`): `--image TAG` (required).
    Steps, each printed: `system_packages names` (it validates every line); `docker compose up -d --wait db`; create the
    database `image_smoke_<hex>` through `docker compose exec -T db psql`; start `app` with
    `--no-deps` on a free `APP_PORT` (environment `API_IMAGE`, `DB_NAME`); wait for `/health` 200 (60
    s); `/ready` 503 problem; `docker compose run --rm --no-deps migrate` exit 0; `/ready` 200;
    declared limit+1 → 413 problem; a declared body of exactly the limit to `/health` → not 413
    (405: the server passed it to the application); `id -u` in the container ≠ 0; `dpkg-query -W`
    for each listed package; no `.env` file under `/srv` and `upstream.LIST` at `/srv/contracts/upstreams.yaml` (present exactly when the product has the file); logs of the app container are JSON lines; the `depends_on` conditions of `compose config`, then `--profile app up --wait app` runs `migrate` first (exit 0) and `/ready` is 200. Always: remove `app`, drop
    the database. Exit 1 on the first failure, naming it, with the container's log.
12. **CI** (managed `fastapi.yml`): job `API image` with the skip pattern of the others; `env:
    DB_PASSWORD: ci`; steps: checkout, `docker/setup-buildx-action`, `docker/build-push-action` (`context: .`, `file:
    api/Dockerfile`, `load: true`, `push: false`, `tags: api:ci`, `cache-from: type=gha`,
    `cache-to: type=gha,mode=max`), setup-uv, `uv sync --locked`, `uv run python -m
    scripts.image_smoke --image api:ci`. `API test`, `API database` and `API image` get the system packages step (FR-004); `scripts/tests/test_ci_scope.py` lists the job `image` under `CI scope`, so its steps follow the skip rule (ADR-0061).
13. **stack.yaml**: managed entries for every new managed file; `file-classes.source` gains
    `Dockerfile`, `Dockerfile.dockerignore`, `system-packages.txt`; `smoke:` gains, before `docker
    compose … down`: `docker build -f Dockerfile -t api-smoke:local ..` and `uv run python -m
    scripts.image_smoke --image api-smoke:local`, and after `down`: `docker image rm api-smoke:local`;
    `backend-contract:` keys `image` (`managed/api/Dockerfile`, the build step), `migrate-step`
    (`managed/api/scripts/migrate.py`, `uv run pytest`), `readiness` (`managed/api/app/core/readiness.py`,
    the image smoke step). `stacks/README.md` defines the three keys (ADR-0075).
14. **Docs**: `sections/tech.md` rows Image, System packages, Server, Migration step, Readiness and the
    commands block; `sections/structure.md` lines; `af-fastapi` a deploy section; `.env.example`
    commented server variables; `docs/runbooks/product-sync.md` a US-26 section (create
    `system-packages.txt`, the `/ready` line, an own `Dockerfile` resolves the conflict, WeasyPrint's
    packages for report-service); ADR-0075 and its README row; roadmap US-26 `in-progress` with the
    binding in Notes; `docs/tech.md` if it names the stack's deploy parts.
15. **Breaking**: `feat(fastapi)!:`; the description says what a product does (runbook section).

## Split (maintainer: "podziel")

- **Part A – image and server** (sub-session, own worktree from this branch): Dockerfile, ignore file,
  `system-packages.txt`, `system_packages.py`, `serve.py`, `http_probe.py`, `serve_probe.py`, and the
  tests `test_system_packages.py`, `test_serve.py`.
- **Part B – migration step and readiness** (sub-session): `migrate.py`, `readiness.py`, template
  `main.py` line, `compose.yaml` services, tests `test_migrate.py`, `test_readiness.py`.
- **Part C – CI, smoke, contract and docs** (this session): `image_smoke.py`, `fastapi.yml`,
  `stack.yaml`, `stacks/README.md`, sections, `af-fastapi`, `.env.example`, the sync runbook,
  ADR-0075, roadmap; then the integration of A and B, the full checks and the review.

Files are disjoint; the interfaces between the parts are the commands and names above (decisions 1,
3–5, 7, 8, 10). A and B never edit `pyproject.toml`, `uv.lock`, `stack.yaml` or docs; a need there is
reported to this session.

## Deviations found while implementing

- **Probe app** (decision 6): `tests/serve_probe.py` takes the body as a parameter
  (`Annotated[bytes, Body(media_type="application/octet-stream")]`), the way product operations do,
  instead of `await request.body()`. A raw read of a chunked body over the limit answers 500, not
  413, because the template's `trace` middleware (Starlette's `BaseHTTPMiddleware`) wraps the
  limiter's exception in an exception group that FastAPI unwraps only for body parameters. The
  maintainer had it fixed here (#370, spec Q15, FR-016): `problems.body_too_large(exc)` unwraps a
  group of one and finds a 413 `HTTPException`; the `trace` middleware and `_unexpected` answer it
  with the 413 problem; `tests/rules/test_error_rules.py` covers `request.body()` and
  `request.stream()`, declared and streamed. The template files reach existing products through the
  sync runbook.
- **Server** (decision 4): `serve.py` logs a failed start (a refused OIDC configuration) as the JSON
  event `server_failed` and exits 1, instead of a bare traceback (GR-LOG-001); `ServerSettings` also
  reads `.env`, as `Settings` does.
- **Image** (decision 1): the user has a home directory (fontconfig and similar libraries write a
  cache there), `USER 10001:10001`; no `# syntax=` line, so no unpinned frontend image is pulled.
  `system_packages.py` also refuses a duplicate name and lists every bad line before it fails.
- **Readiness** (decision 8): `check()` also catches `OSError`: pg8000 lets a timeout of its SSL
  request through unwrapped. A pooled connection that hangs costs the pre-ping and a reconnect, so
  the worst case is about 4 s (SC-003 allows 5 s).
- **Migration step** (decision 7): it reads the version table with plain SQL (`to_regclass`) and
  `run()` takes an optional `alembic.ini`, so a test proves a failing migration exits 1 and releases
  the lock.
- **Compose** (decision 10): `app` has a healthcheck on `/health` (not `/ready`), so `up --wait`
  works and the image smoke can start `app` before the migration step.
- **Golden slice**: it builds the image and runs the image smoke with its baseline migration, so core
  CI proves `/ready` 503 before the migration step and 200 after it (the fresh template has no
  migration, where the connection alone decides).
