```text
api/
├── pyproject.toml, uv.lock, .python-version   dependencies (exact), ruff, mypy, import-linter, pytest
├── compose.yaml             PostgreSQL 16 and the local issuer for development and tests; profile app:
│                            the image's migrate and app services; profile blob: the Azure Blob
│                            Storage emulator azurite, opt-in by locking azure-storage-blob
│                            (managed by ai-factory-core)
├── Dockerfile, Dockerfile.dockerignore   the image, built from the repository root (managed)
├── system-packages.txt      the product's Debian packages for the image and CI, each with licence and reason
├── alembic.ini, migrations/ Alembic; versions/0001_baseline.py is the frozen copy of schema.sql
├── .env.example             placeholders; .env is git-ignored
├── app/
│   ├── main.py              create_app(): problems, body limit, trace middleware, /health, /ready, router v1
│   ├── routes.py            v1 = APIRouter("/v1") with the principal; include each domain router
│   ├── authz.py             authorize(principal, action, resource): per-object rules, deny by default
│   ├── invariants.py        INVARIANTS: the registry of the invariant vectors (one entry per
│   │                        tests/vectors/<invariant>.json of the product root)
│   ├── core/                settings (the environment; oidc reads only OIDC_*), logging, problems,
│   │                        db (engine, session, Base, AUDIT_PREFIX, USER_TABLE), auth and oidc (managed:
│   │                        tokens, roles, introspection), oidc_client (managed: client credentials,
│   │                        delegated tokens), audit (managed: the audit columns from the caller),
│   │                        upstream (managed: the client factory), adapters (fail-fast source records), migrations,
│   │                        decimals (DecimalString, Percent3), jsontypes (managed: request field
│   │                        types Moment, JsonDate, Uuid, JsonInt, JsonBool), invariants (pydantic_check),
│   │                        readiness (managed: /ready, the database and the migration state)
│   ├── integrations/<name>/ the client of one upstream of contracts/upstreams.yaml
│   └── <domain>/            router.py → service.py → repository.py, schemas.py (Pydantic,
│                            named like the canon's schemas), models.py (SQLAlchemy)
├── idp/local.json           personas of the local OIDC issuer (service idp of compose.yaml); the
│                            product's IdP manifest is contracts/idp.yaml at the root
├── licence-exceptions.toml  hand-reviewed licence exceptions (the product's; read by scripts/check_licenses)
├── scripts/                 check_licenses, gates and schema_compare (managed: the contract gates and
│                            the schema comparison), baseline_migration (and the system user's seed),
│                            db_checks, dev_token (a persona's token from the local issuer); managed:
│                            serve (the production server), migrate (the migration step),
│                            image_smoke, system_packages, http_probe
└── tests/
    ├── conftest.py          app, client, database (a throwaway database migrated to head)
    ├── vectors.py           the runner of the invariant vectors (test_vector_runner.py proves it)
    ├── test_invariants.py   the product's vectors against app/invariants.py, one test per case
    ├── contract/            gate 3 (managed); overrides.py: the product's fakes of upstreams and
    │                        its own request limit raised for gate 3
    └── rules/               one test per MUST rule, named with its ID, with fixtures
```

- **One domain slice.** A feature adds `app/<domain>/` with the five modules and includes its
  router in `app/routes.py`. The router validates and maps; the service holds the rules and
  the transaction (through `AuditedSession`, which fills the audit columns); the repository is the
  only place with queries; models never leave the service and schemas never reach the repository.
  A schema names its fields after the columns with the canon's camelCase names as aliases, and a
  response is built from the row: `id` from `<table>_uid`, a reference `<parent>Id` from the
  parent's `_uid`, never a surrogate key (ai-factory-core ADR-0068).
- **The canon first.** Operations, schemas, statuses and roles come from `contracts/openapi.yaml`;
  Pydantic class names equal the canon's schema names. An operation marked `x-planned: <item>`
  is built by that roadmap item, whose pull request removes the marker (ai-factory-core T-29). When a gate says the code differs,
  fix the code, not the canon; the canon changes only with its feature's spec
  (ai-factory-core ADR-0050).
- **Fixed-precision decimals** are strings with a pattern in the canon and a named `Decimal`
  type in the schemas that accepts only strings (ai-factory-core ADR-0051): `Percent3` for a
  percent with three decimals, `DecimalString(<pattern>)` for another precision.
- **Invariant vectors.** Every `tests/vectors/<invariant>.json` at the product root has an entry
  in `app/invariants.py` that wraps the schema type the endpoint uses with `pydantic_check` and
  maps Pydantic error types to the vector's error codes; the rule lives in the type, the cases
  only in the vector file, and no test asserts a message (ai-factory-core FR-29, ADR-0016). The
  entry comes with the pull request that builds the first operation that reaches the invariant:
  while only planned operations (`x-planned`) reach it, the runner skips the file; an invariant
  that no operation reaches still needs its entry (ai-factory-core #395).
- **Migrations.** `uv run alembic revision --autogenerate -m "<change>"`, then correct the file
  by hand so the result still equals `docs/generated/schema.sql`. After production a type
  change runs as expand/contract: add the new column, write both and backfill, switch reads,
  drop the old column in a later release; a narrowing change starts with
  `require_fits(connection, "<count of rows that would not fit>")` (ADR-0039).
- **Source data** from files or upstreams enters through a `SourceRecord` type and
  `parse_source`: a payload that does not match is logged and rejected, never coerced.
