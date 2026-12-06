```text
api/
├── pyproject.toml, uv.lock, .python-version   dependencies (exact), ruff, mypy, import-linter, pytest
├── compose.yaml             PostgreSQL 16 for development and tests (managed by ai-factory-core)
├── alembic.ini, migrations/ Alembic; versions/0001_baseline.py is the frozen copy of schema.sql
├── .env.example             placeholders; .env is git-ignored
├── app/
│   ├── main.py              create_app(): problems, trace middleware, /health, router v1
│   ├── routes.py            v1 = APIRouter("/v1") with the principal; include each domain router
│   ├── core/                settings (the only reader of the environment), logging, problems,
│   │                        db (engine, session, Base), auth (extension point), upstream
│   │                        (client factory), adapters (fail-fast source records), migrations
│   ├── integrations/<name>/ the client of one upstream of contracts/upstreams.yaml
│   └── <domain>/            router.py → service.py → repository.py, schemas.py (Pydantic,
│                            named like the canon's schemas), models.py (SQLAlchemy)
├── scripts/                 check_licenses, baseline_migration, schema_compare, db_checks
└── tests/
    ├── conftest.py          app, client, database (a throwaway database migrated to head)
    └── rules/               one test per MUST rule, named with its ID, with fixtures
```

- **One domain slice.** A feature adds `app/<domain>/` with the five modules and includes its
  router in `app/routes.py`. The router validates and maps; the service holds the rules and
  the transaction; the repository is the only place with queries; models never leave the
  repository and schemas never reach it.
- **The canon first.** Operations, schemas and statuses come from `contracts/openapi.yaml`;
  Pydantic class names equal the canon's schema names. When a gate says the code differs,
  fix the code, not the canon; the canon changes only with its feature's spec
  (ai-factory-core ADR-0050).
- **Fixed-precision decimals** are strings with a pattern in the canon and a named `Decimal`
  type in the schemas that accepts only strings (ai-factory-core ADR-0051).
- **Migrations.** `uv run alembic revision --autogenerate -m "<change>"`, then correct the file
  by hand so the result still equals `docs/generated/schema.sql`. After production a type
  change runs as expand/contract: add the new column, write both and backfill, switch reads,
  drop the old column in a later release; a narrowing change starts with
  `require_fits(connection, "<count of rows that would not fit>")` (ADR-0039).
- **Source data** from files or upstreams enters through a `SourceRecord` type and
  `parse_source`: a payload that does not match is logged and rejected, never coerced.
