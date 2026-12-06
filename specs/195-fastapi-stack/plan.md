# Implementation Plan: Stack package `fastapi`

**Branch**: `feat/195-fastapi-stack` | **Date**: 2026-12-06 | **Spec**: [spec.md](spec.md)

## Summary

Add the backend stack package `stacks/fastapi/` (provides `api`, directory `api/`): a template
without domain code, its sections, a managed workflow and a managed `compose.yaml`, the data
layer on PostgreSQL 16, the three contract gates and the canon check, the outbound upstream
factory, two new policy domains (`api`, `auth`), the Spec Kit preset and bundle, and the stack
skill `af-fastapi` v0 with evals. A golden slice inside the package runs through every gate in
core's `Template smoke` for `[fastapi]` and `[react, fastapi]`; mutations of it prove that each
gate fails. One pull request, four phases (spec clarification "How is the work split").

## Technical Context

- **Template:** Python 3.14 (`requires-python = ">=3.14,<3.15"`), `uv` with a committed
  `uv.lock`, sync FastAPI (`def` endpoints), Pydantic 2 schemas apart from SQLAlchemy 2 typed
  models, pg8000 through SQLAlchemy only, Alembic, pytest.
- **Core:** the generator (`generator/`, Python with PyYAML through `uv`), `scripts/ci/`
  (standard library; external tools through `uvx` or Docker by digest, like `check_contract.py`).
- **Versions** (rechecked 2026-12-06 on PyPI and GitHub; the issue's list was 2026-12-03):

  | Tool | Version | Licence | Role |
  |---|---|---|---|
  | FastAPI | 0.165.2 | MIT | runtime (0.165.1 in the issue; patch release) |
  | Pydantic / pydantic-settings | 2.14.4 / 2.16.4 | MIT | runtime |
  | SQLAlchemy | 2.1.10 | MIT | runtime (2.1.9 in the issue) |
  | Alembic | 1.20.1 | MIT | runtime |
  | pg8000 | 1.31.8 | BSD-3-Clause | runtime driver (replaces psycopg 3, LGPL-3.0-only) |
  | httpx2 | 2.18.0 | BSD-3-Clause | runtime (upstream factory, `TestClient`; replaces httpx, deprecated by Starlette 1.10) |
  | uvicorn | 0.55.0 | BSD-3-Clause | runtime |
  | opentelemetry-instrumentation-fastapi | 0.67b1 | Apache-2.0 | runtime, opt-in |
  | ruff | 0.17.6 | MIT | dev |
  | mypy | 2.4.1 | MIT | dev, the type gate |
  | ty | 1.2.0 | MIT | dev, non-blocking (1.1.0 in the issue) |
  | import-linter | 2.17 | BSD-2-Clause | dev |
  | Schemathesis | 4.35.0 | MIT | dev, gate 3 (4.34.4 in the issue) |
  | squawk-cli | 2.74.0 | Apache-2.0 OR MIT | dev |
  | pip-audit | 2.10.1 | Apache-2.0 | dev, nightly |
  | pytest | 9.2.0 | MIT | dev |
  | jsonschema | 4.26.0 | MIT | dev (log format test) |
  | oasdiff | v1.42.0, `tufin/oasdiff@sha256:e40b7fc48900e9d25da18a3dfe0d81b6df2ffa15f3e118b93ee75292ce3b7f6e` | Apache-2.0 | gates 1 and 2 (v1.41.0 in the issue) |
  | PostgreSQL | `postgres:16.16@sha256:ce81150802644ddfac1db4da9e63be6f2a3818aa6ee98a7a28838aeea65dc37a` | PostgreSQL | the existing pin of core's `Data model` job |

- **Verified on 2026-12-06** (open question 6 of the issue):
  - ruff 0.17.6: `TID251` catches `from os import environ`, `os.environ[...]` and
    `security.HTTPBasic` through a module alias; `--ignore-noqa` also ignores `# ruff: noqa`.
  - Schemathesis 4.35.0: `schemathesis.openapi.from_path(<canon>)` with
    `case.call_and_validate(app=app)` calls the ASGI app in process and fails an undocumented
    status (`UndefinedStatusCode`). Gate 3 uses this pytest form, not a CLI flag.
  - oasdiff v1.42.0: a canon's `type: [string, "null"]` and FastAPI's
    `anyOf: [{type: string}, {type: null}]` differ; so do `operationId` and the automatic 422.
    The post-processing of gate 1 normalises all three (decision 9).
  - Not verified: how `ty` handles SQLAlchemy; it is non-blocking, so a gap costs nothing.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – grilling, specify, clarify (in grilling), plan, tasks, analyze, implement |
| II. `docs/` living state | Pass – `docs/tech.md`, `docs/structure.md`, `stacks/README.md`, register, roadmap row US-04 in this pull request |
| III. Stable IDs | Pass – FR-39, FR-40, NFR-11, GR-API-001, GR-AUTH-001..003 are new; no ID is reused |
| VI. Guardrails are checks | Pass – every `MUST` for the package's file classes has a check named with its ID (decision 5); T-04's coverage script runs after the rebase |
| VII. Decisions recorded | Pass – ADRs accepted; feature decisions in the spec's Clarifications and below; no new ADR (pg8000 and `compose` stay inside ADR-0024 and ADR-0055) |
| VIII. English, attributed | Pass |

## Decisions

1. **Package layout.**

   ```text
   stacks/fastapi/
   ├── stack.yaml
   ├── sections/{tech,structure}.md
   ├── managed/fastapi.yml        → .github/workflows/fastapi.yml
   ├── managed/compose.yaml       → api/compose.yaml (service db)
   ├── template/                  → api/ (copied once)
   │   ├── pyproject.toml, uv.lock, .python-version, alembic.ini, .env.example
   │   ├── app/main.py            create_app(): /health (include_in_schema=False), router /v1
   │   ├── app/core/              settings, logging, problems, telemetry, db, upstream, auth, adapters
   │   ├── app/integrations/      one package per upstream (empty in the template)
   │   ├── migrations/            env.py, script.py.mako, versions/ (empty)
   │   ├── scripts/               gates.py, schema_compare.py, baseline_migration.py, check_licenses.py
   │   └── tests/                 core tests, tests/rules/ (fixtures per rule)
   └── golden/                    core only: the overlay of the golden slice and its mutations
   ```

   Gate scripts live in the template, like `react`'s `scripts/check-*.mjs`; only the workflow
   and `compose.yaml` are managed. A product owns `api/`; product sync (F2.3) decides later
   which template files become managed.
2. **`stack.yaml`.** `directory: api`, `provides: [api]`, `dev-port: 8000`,
   `file-classes: {source: ["app/**", "migrations/**", "scripts/**", "tests/**"]}`, `managed`
   (decision 1), `smoke` (decision 14) and `backend-contract` (decision 15).
3. **Application core (`app/core/`).**
   - `settings.py`: `pydantic-settings`, the only reader of the environment; secrets as
     `SecretStr`; `database_url` built from parts with the `postgresql+pg8000` driver.
   - `logging.py`: a stdlib `logging.Formatter` writing one JSON object per entry with
     `timestamp`, `level`, `service`, `event`, `trace_id` (from a context variable set by a
     middleware from `traceparent`, else generated; `null` outside a request); a filter that
     replaces fields named `password`, `secret`, `token`, `api_key`, `authorization`, `cookie`
     (case-insensitive, also as a suffix) with `[REDACTED]`, nested dicts and headers included.
   - `problems.py`: handlers for `HTTPException`, `RequestValidationError` (422 with `errors[]`
     carrying a `code`) and any other exception (500 with only `type`, `title`, `status`,
     `trace_id`; details logged), all `application/problem+json`.
   - `telemetry.py`: OpenTelemetry instrumentation only when `OTEL_EXPORTER_OTLP_ENDPOINT` is set.
   - `db.py`: the engine and a session dependency; the only module that knows the driver.
   - `auth.py`: the authentication extension point of ADR-0045: a dependency
     `current_principal` that the template wires to a no-op for `/health` and to "not
     configured" (401 problem) for `/v1` until US-15 plugs in OIDC.
   - `adapters.py`: `SourceAdapter[T]` validating incoming payloads against a Pydantic type,
     logging `source_payload_rejected` and raising, never coercing (ADR-0039).
4. **Lint and types.** ruff (`select` incl. `E`, `F`, `B`, `S`, `TID`, `BLE`, `UP`, `I`,
   `ANN`), CI with `--ignore-noqa`; `TID251` bans listed in FR-003 (`os.environ` allowed only
   by a per-file ignore for `app/core/settings.py`, which `--ignore-noqa` does not touch,
   because `per-file-ignores` are configuration, checked by the rule test of GR-SEC-001).
   mypy `strict = true` with the Pydantic plugin; `ty check` in a separate, non-blocking job.
   import-linter contracts: `layers` (`router` → `service` → `repository` per domain package),
   `forbidden` (`app.*.router` must not import `sqlalchemy`, `app.core.db`, `*.repository`,
   `*.models`), `forbidden` (`httpx2` only in `app.core.upstream` and `app.integrations`; plain `httpx` banned).
5. **Checks named by rule ID** (ADR-0058: a CI step or a test named with the ID that verifies
   the effective configuration or the behaviour). Tests in `api/tests/rules/test_<domain>.py`,
   each `test_GR_<DOM>_<NNN>_<what>`, with an invalid and a valid case: fixture files under
   `tests/rules/fixtures/GR-<DOM>-<NNN>/` for a rule a tool checks, both cases inside the test for
   a rule checked by behaviour (spec FR-007); the workflow's step names start with the ID they
   prove. The exact form follows T-04's coverage script at rebase.

   | Rule | Check |
   |---|---|
   | GR-ERR-001 | ruff `S110`, `BLE001`, `SIM105` in the effective config (`ruff check --show-settings`) and run on the fixtures |
   | GR-ERR-002 | ruff `B904` effective, fixtures |
   | GR-ERR-003 | test: 404, 422, 500 and a domain error return `application/problem+json` with `type`, `title`, `status` |
   | GR-ERR-004 | test: a 5xx body has exactly `type`, `title`, `status`, `trace_id` |
   | GR-LOG-001 | test: entries validate against `policies/logging/log-entry.schema.json` (copied into the template's tests as a fixture, compared with core's in core's smoke) |
   | GR-LOG-002 | ruff `T20` (print) effective, fixtures |
   | GR-LOG-003 | test: each sensitive name and suffix, nested and in headers, is `[REDACTED]` |
   | GR-SEC-001 | ruff `TID251` `os.environ` effective (settings module the only exception); gitleaks stays in common `Secrets` |
   | GR-SEC-002 | test: `api/.gitignore` ignores `.env*` except `.env.example`; common `check_env_files.py` stays |
   | GR-API-001 | `check_contract.py` rule (decision 11) and a test of the decimal type pattern |
   | GR-AUTH-001 | import-linter contract on `httpx2` and `httpx`; ruff `TID251` on `requests`, `urllib.request` |
   | GR-AUTH-002 | `scripts/ci/check_upstreams.py` (decision 12) on the fixtures |
   | GR-AUTH-003 | ruff `TID251` on the Basic and API-key classes; test of `securitySchemes` in `app.openapi()` |

6. **Licences.** `scripts/check_licenses.py` reads every installed distribution of the locked
   environment (`importlib.metadata`: `License-Expression`, else the licence classifiers),
   runtime against ADR-0024's permissive list, dev also MPL-2.0, CC-BY-4.0, Python-2.0;
   exceptions per `name==version` with evidence, as `react` does.
7. **Data layer.**
   - `api/compose.yaml` (managed): service `db` with the core digest, `POSTGRES_PASSWORD` from
     `.env` (an `.env.example` placeholder), health check, port from `AF_DB_PORT`.
   - Tests: a session-scoped fixture creates a throwaway database per run; a missing database
     fails with the `docker compose -f api/compose.yaml up db` hint; `tests/rules` has a test
     that no setting, URL or dependency names SQLite (GR-free check of ADR-0055 rule 3).
   - `baseline_migration.py`: refuses when `migrations/versions/` is not empty; writes
     `0001_baseline.py` with `op.execute()` of `docs/generated/schema.sql` as it is now, and a
     downgrade that drops the created objects in reverse order.
   - `schema_compare.py`: two empty databases; one gets `schema.sql`, the other
     `alembic upgrade head`; compares tables, columns (type, nullable, default), primary and
     foreign keys (with `ondelete`), unique and check constraints and indexes through
     `sqlalchemy.inspect`; prints each difference with table and column. Skips with a
     `::warning::` when there is no `schema.sql`, no table in `Base.metadata` and no
     migration; with `No stored entities` in `docs/data-model.md` it passes.
   - In the `db` job: `alembic heads` must print one head; `alembic check`; `alembic upgrade
     head --sql | squawk` (Squawk's defaults, `--exclude` none).
   - `app/core/migrations.py`: `require_fits(conn, sql_count, conversion=None)` – the narrowing
     check of ADR-0039, raising with the count; the expand/contract recipe is in
     `sections/structure.md` and `af-fastapi`.
8. **Golden slice** (`stacks/fastapi/golden/`, core only). An overlay copied onto a fresh
   product by core's smoke: `contracts/openapi.yaml` (1.0.0, one resource `items` with list,
   get and create, a nullable field, a decimal field as a string, `problem+json` errors),
   `contracts/upstreams.yaml` (one `basic` and one `api-key` upstream), `docs/data-model.md`,
   `docs/generated/schema.sql` (generated by `scripts/data_model_ddl.py` in the smoke),
   `api/app/items/{router,schemas,service,repository,models}.py`,
   `api/app/integrations/catalog/client.py`, `api/migrations/versions/0001_baseline.py` and
   tests. `golden/mutations.py` applies each failing fixture to a copy (a field missing from
   the canon, a removed required field against a 1.0.0 base, a wrong status, a `contracts/`
   change without a spec, a drifted column, a second head, a `sqlmodel` import, `HTTPBasic`,
   `basic` with `in-idp: true`) and asserts that the named step fails and the others pass.
9. **Gate 1** (`scripts/gates.py structure`): export `create_app().openapi()`, post-process
   (at most about 50 lines, ADR-0050's revisit trigger): `anyOf` of one typed schema and
   `{type: null}` → `type: [<t>, "null"]`; Pydantic `title`s dropped (see the implementation
   notes for what changed while building). Then `oasdiff diff --fail-on-diff --exclude-elements
   description,examples,title,summary` of the canon against the export, minus the entries of
   `api/contract-allowlist.yaml` (each with a reason). Pydantic class names equal the canon's
   schema names; `separate_input_output_schemas=False`. The failure message ends with "Fix the
   code, not `contracts/openapi.yaml`; after two failed attempts stop and ask the maintainer
   (ADR-0050)".
10. **Gate 2** (`gates.py breaking --base <ref>`): `oasdiff breaking --fail-on ERR` of the
    base's canon against the head's when the base canon's `info.version` is 1.0.0 or later;
    below 1.0.0 it reports with a `::notice::`. **Gate 3** (`tests/contract/test_canon.py`,
    run by `gates.py behaviour`): Schemathesis from the canon file against `create_app()` on a
    migrated test database; pull requests run `--hypothesis-max-examples=25` on the operations
    whose paths changed against the base, nightly runs all with the default. **Skip rule**
    (FR-014): `gates.py` skips gates 1 and 3 with a `::warning::` while the export has no
    paths; fails when it has paths and the canon is missing; fails from stage P4 (read from
    `docs/roadmap.md` through the managed `check_roadmap.py` module) when the canon is missing.
11. **Canon check and GR-API-001 in `scripts/ci/check_contract.py`** (common, all products):
    - rule 5 (with `--base`): a change under `contracts/` needs the branch's new spec
      directory's `spec.md` to name each changed `contracts/` file; the message says the
      canon changes only with its feature's spec (ADR-0050);
    - rule 6: a schema with `format: decimal` must be `type: string` with a `pattern`
      (GR-API-001, ADR-0051).
    `af-derive-model` gets one line on rule 5. The docstring records that OpenAPI documents
    built at test time in a temporary directory are not files of the repository.
12. **Upstreams.** `contracts/upstreams.yaml` (schema 1): `upstreams: [{name, base-url-env,
    mode: basic|api-key|oidc-delegated|oidc-client-credentials, in-idp, header (api-key),
    in: header|query, reason (query), secrets: {<role>: <ENV_NAME>}, audience, scope}]`,
    validated by `.factory/schemas/upstreams.schema.json` (managed by common, like the vectors'
    schema). `scripts/ci/check_upstreams.py` (common, standard library plus the schema through
    `uvx` like `check_contract.py`) fails a schema error, `basic`/`api-key` with `in-idp: true`
    (GR-AUTH-002), a query key without a reason, and a secret value instead of a name; it runs
    in the common `Contract` job when the file exists. `app/core/upstream.py` builds one
    `httpx.Client` per upstream from `Settings` and the list: `httpx2.BasicAuth`, an
    `ApiKeyAuth(httpx2.Auth)`, a mandatory `httpx2.Timeout`, an event hook that propagates
    `traceparent`, HTTPS required unless the host is `localhost`, `127.0.0.1` or a
    `*.localhost` name, and a log of each call without secrets. OIDC modes raise
    "not available until US-15".
13. **Policies.** `policies/api/POLICY.md` (domain `api`, `applies-to: [contract, source]`,
    GR-API-001 `MUST`, money as a future rule in the rationale) and `policies/auth/POLICY.md`
    (domain `auth`, `applies-to: [source, contract]`, GR-AUTH-001..003 `MUST` with
    `scope: provides:api`). Only new directories; existing policies and `policies/README.md`
    stay with the review track (coordinator, 2026-12-06).
14. **Smoke and workflow.** `smoke:` in `api/`: `uv sync --locked`, `uv run ruff check
    --ignore-noqa .`, `uv run ruff format --check .`, `uv run mypy`, `uv run lint-imports`,
    `uv run python scripts/check_licenses.py`, `uv run pytest -m "not db"`, then the
    database part (`docker compose -f compose.yaml up -d --wait db`, `uv run pytest -m db`,
    `uv run python scripts/gates.py all`, `uv run python scripts/schema_compare.py`, the
    Alembic checks), and `docker compose down`. The managed `fastapi.yml` has jobs `lint`
    (ruff, format, mypy, import-linter, licences, rule tests), `types` (ty, `continue-on-error`),
    `test` (pytest without the database) and `db` (PostgreSQL service by digest, migrations,
    Squawk, schema comparison, gates 1–3, database tests), path filters `api/**`,
    `contracts/**`, `docs/data-model.md`, `docs/generated/**`, `tests/vectors/**`, the
    workflow itself, ADR-0061's `CI scope` rules, and a nightly `pip-audit` plus the full
    Schemathesis run. Core `Template smoke` gets a matrix `[react]`, `[fastapi]`,
    `[react, fastapi]` with the golden overlay and mutations for the two `fastapi` entries.
15. **Backend contract.** `stack.yaml` `backend-contract:` maps each proof to the smoke or
    workflow step that proves it: `must-checks`, `contract-gates`, `vectors`, `schema-comparison`,
    `log-format`, `upstream-factory`, `auth-extension-point`, `compose-db`. `vectors` is
    `{pending: "#196"}` (US-05 adds the runner); a pending entry must name an open issue. A
    generator test (`test_backend_contract.py`) reads the table in `stacks/README.md` and
    fails a package providing `api` that lacks a row or names a step that does not exist.
    `stacks/README.md` gets the row `<directory>/compose.yaml` with service `db`.
16. **PostgreSQL digest.** A core test (`scripts/tests/test_postgres_pin.py`) reads the digest
    from every `api` package's `managed/compose.yaml` and workflow, core `ci.yml` and
    `docs/tech.md`, and fails on two different values.
17. **`compose` and the glue (findings R1-2, R2-1).** `api/compose.yaml` is the backend's own
    dependency, not glue: ADR-0055's Confirmation names it in the package, and ADR-0047 rule 4
    stays met because US-05's `[ui, api]` glue writes the root compose file that includes it.
    Trade-off recorded: a common glue `needs: [api]` would give a later `node` package the pin
    for free (ADR-0055 rule 1 is stack-independent), but glue exists for combinations and
    "stores data" is not the capability `api`; a `node` package copies ten lines and the
    digest test covers it. The findings are closed with this reason (maintainer, 2026-12-06).
18. **Spec Kit.** `speckit/presets/ai-factory-fastapi/` (plan section: layers, schemas named
    like the canon, the gates, migrations; tasks section: per story the router, service,
    repository, models, migration, gate runs) and `speckit/bundles/ai-factory-fastapi/` (core
    extension, base preset, fastapi preset; tools `git`, `uv`, `docker`).
19. **`af-fastapi` v0** (`skills/af-fastapi/`, `metadata.scope: stack:fastapi`, under 500
    lines): the golden slice's shape, Incorrect/Correct pairs (layers, schemas vs models,
    problem errors, settings, logging, decimals, upstream clients, migrations and
    expand/contract, gate failures), absorbed upstream parts with source and FastAPI version
    (MIT attribution). Evals: five tasks in English and Polish, three runs, two arms (the
    skill alone; plus FastAPI's and Pydantic's upstream skills from the tags of the locked
    versions, unpatched), graded by expectations and the product's CI result. Drift job in
    core (`.github/workflows/ci.yml` nightly step or a separate job): when `uv.lock` of the
    template changes FastAPI or Pydantic, diff the upstream skill between the two tags and
    open an issue.
20. **Docs and register.** `docs/tech.md` (stack row, versions, the PostgreSQL pin),
    `docs/structure.md` (`stacks/fastapi/`), `stacks/README.md` (compose row), FR-39, FR-40 and
    NFR-11 appended (`proposed`), roadmap row US-04 `in-progress` then `done` with the new IDs;
    deferred-findings issue #162's R1-2 and R2-1 closed with decision 17's reason.

## Implementation notes (found while building, 2026-12-06)

- **Errors in the export.** Routes declare their error statuses with
  `app.core.problems.problem_responses(...)` and `create_app()` adds `Problem` and
  `ProblemError` to the exported components, so gate 1 compares error responses too; FastAPI's
  automatic 422 then never appears. A body FastAPI cannot decode (its 400) becomes the 422
  problem (`json_invalid`), found by gate 3.
- **Gate 1 post-processing** (`scripts/gates.py`: `normalise`, `align_export`, `as_document`) is
  38 lines of logic, under ADR-0050's "about 50": nullable `anyOf`, `title` and `default: null`
  normalised, `info` from the canon, reusable `components` (responses, parameters) inlined;
  descriptions, examples and `x-` extensions excluded by oasdiff. Plan decision 9's rewrite of
  `operationId` and of the automatic 422 is dropped: an `operationId` is the endpoint's name
  and every error status is declared with `problem_responses`, so a missing one is a difference
  to fix in the code. The allowlist stays empty.
- **Gate 3** binds the canon file to the app with `schemathesis.pytest.from_fixture` and
  `schema.app` (the `app=` argument of `call_and_validate` breaks the `ignored_auth` check);
  a test principal accepts only one bearer token, so `ignored_auth` stays meaningful. Pull
  requests run 25 examples per operation on every operation (not only the changed paths), the
  nightly run 100.
- **Layers.** The service is a class dependency taking the session, so the router imports only
  the service (`Annotated[ItemService, Depends()]`).
- **Database checks.** Comments in `schema.sql` come from the data model and are not repeated in
  models: the models-vs-migrations comparison ignores comment operations. Every migration sets
  `lock_timeout` and `statement_timeout` (Squawk); Squawk's `prefer-text-field` is excluded
  because it only hits Alembic's own `alembic_version`.
- **Logs.** httpx2 logs every request with its full URL, which leaks a key sent as a query
  parameter; its loggers are set to WARNING, and `upstream_called` logs the path only.
- **Common layer.** `check_contract.py` (rules 5, 6), `check_upstreams.py` and
  `upstreams.schema.json` are common-layer files, because the canon and the list of upstreams are
  shared canons (ADR-0047 rule 3); the common `Contract` job runs them.
- **pyyaml** is a runtime dependency (the factory reads `contracts/upstreams.yaml`).
- **Telemetry.** Plan decision 3's `app/core/telemetry.py` with
  `opentelemetry-instrumentation-fastapi` is dropped: FastAPI 0.165 has native OpenTelemetry,
  turned on by `FASTAPI_OTEL_AUTO_CONFIGURE=true`; the template ships `opentelemetry-sdk` and the
  OTLP HTTP exporter (1.46.1) so the opt-in needs no code.
- **Backend contract.** `backend-contract:` maps each proof to `{file, step}`: the package's file
  and the `smoke:` command that runs it; the generator test checks both.

## Phases

1. Package, quality gates, `MUST` checks for errors, logs and secrets, data layer, workflow,
   smoke and the golden slice's data part (decisions 1–8, 14–18).
2. Contract gates, canon check, GR-API-001 (decisions 9–11, 13).
3. Upstreams and GR-AUTH (decisions 12, 13).
4. `af-fastapi` and evals, drift job, docs, register, findings (decisions 19, 20).

After each phase: the package's smoke, the checks of `AGENTS.md`, a commit. The formal
`af-code-review` (rounds in `review.md`, ADR-0056) runs once on the whole branch after phase 4,
because a passing round ends the review. The branch is rebased on T-04 before the review and
the coverage script must pass.

## Risks

- Gate 1's post-processing grows past about 50 lines → ADR-0050's revisit trigger; report it.
- Schemathesis time in the `db` job → bounded examples on pull requests.
- pg8000 differences from psycopg in SQLAlchemy (isolation, `numeric`) → the golden slice
  covers `numeric`, and the driver stays behind `app/core/db.py`.
- T-04's evidence format may differ from decision 5 → adapt names at the rebase.
