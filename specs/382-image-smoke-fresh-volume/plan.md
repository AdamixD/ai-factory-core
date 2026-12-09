# Implementation Plan: Image smoke on a fresh PostgreSQL volume

**Branch**: `fix/382-image-smoke-fresh-volume` | **Date**: 2026-12-09 | **Spec**: [spec.md](spec.md)

## Summary

The image smoke writes `DB_NAME=image_smoke_<hex>` to its env file and starts the compose `db` with
it. `compose.yaml` sets `POSTGRES_DB: ${DB_NAME:-app}`, so on a fresh volume PostgreSQL creates the
throwaway database at initialisation and the smoke's `CREATE DATABASE` fails. Core CI missed it,
because the golden run starts `db` before the smoke. The smoke now starts `db` from the product's
own values and never recreates it, and the golden run proves the smoke on a fresh volume.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (`stacks/`) |
| II. `docs/` living state | Pass – `docs/tech.md` (the golden run); a Bug has no roadmap row |
| III. Stable IDs | Pass – no new ID |
| VI. `MUST` rules have checks | Pass – the golden run's fresh-volume step is the regression check |

## Design

- `stacks/fastapi/managed/api/scripts/image_smoke.py`:
  - `env_files(overrides=None)`: without overrides, only the product's `api/.env` (when present).
  - `main` starts `db` with `env_files()` and `up -d --wait --no-recreate db`: a fresh volume
    initialises the product's database, and a running or stopped `db` is used as it is.
  - `compose_order` removes the `app` and `migrate` containers, then runs
    `up -d --wait --no-recreate … app`: `migrate` and `app` are created with the smoke's values,
    while `db`, whose configuration differs only by `POSTGRES_DB`, is not recreated.
  - The module docstring says so. The checks and their order are unchanged.
- `stacks/fastapi/golden/golden.py`: a check `image smoke, fresh volume` after `image smoke`:
  `docker compose down --volumes`, the image smoke, then `psql -d ${DB_NAME:-app}` on `db`.
- `docs/tech.md`: the golden run proves the image smoke on a fresh volume.
- Not changed: `compose.yaml`, `fastapi.yml`, `api/tests/databases.py`, `scripts/migrate.py` and
  the tests of migrate and readiness (spec, Clarifications).

## Breaking change (ADR-0074)

Not breaking. No managed file, capability, compose service or variable goes, nothing is stricter,
and products need no change. `image_smoke.py` is a managed file that products run (signal W1): it
runs the same checks; only the way it starts `db` changes.

## Tests

- Red: in a product made by `factory init --stack fastapi` from `develop` (`73a92d9`), the image
  smoke after `docker compose down --volumes` exits 1 with `database "image_smoke_<hex>" already
  exists`; the golden step's command fails the same way.
- Green: the same product with the fixed managed file; the full golden run, the stack smoke and the
  checks of `AGENTS.md`.
