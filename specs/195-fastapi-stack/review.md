# Review record: 195-fastapi-stack

## Round 1 – 2026-12-06 – `e96d5ef`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P0 | spec | stacks/fastapi/stack.yaml:31 | AC US6/1, FR-020 | `backend-contract:` maps each proof to a file of the package, and `test_backend_contract.py` only checks that the file exists. The clarification, plan decision 15 and AC US6/1 map each proof to the smoke or workflow step that proves it, so a package whose smoke never runs a proof passes. `stacks/README.md` describes files, and the plan records no deviation. | open |
| R1-2 | P1 | spec | .github/workflows/ci.yml:601 | FR-020, I | The golden slice and its mutations run only for the matrix entry `fastapi`. Plan decision 14 and FR-020 require them for `[react, fastapi]` too. | open |
| R1-3 | P1 | spec | stacks/fastapi/template/tests/rules/README.md:6 | FR-007 | FR-007 and plan decision 5 require an invalid and a valid fixture per `MUST` rule. GR-ERR-003, GR-ERR-004, GR-LOG-001, GR-LOG-003, GR-SEC-002, GR-API-001 and GR-AUTH-002 have no fixture directory, yet the README claims one for every rule. GR-AUTH-003's behaviour test checks only the allowed case. | open |
| R1-4 | P1 | spec | stacks/fastapi/template/scripts/db_checks.py | AC US2/4 | Nothing shows that Squawk fails a migration it flags; the golden slice has no unsafe-migration mutation. | open |
| R1-5 | P1 | spec | stacks/fastapi/template/scripts/baseline_migration.py:62 | AC US2/6 | No test shows that the baseline script writes a frozen copy of `schema.sql` or refuses when migrations exist. | open |
| R1-6 | P1 | spec | stacks/fastapi/template/scripts/check_licenses.py:123 | AC US1/5 | No test shows that the licence check fails on a licence outside ADR-0024's allowlist, naming the package and the licence. | open |
| R1-7 | P1 | spec | stacks/fastapi/template/scripts/gates.py:70 | AC US3/6, FR-014 | Only the skip case is exercised. Nothing tests "a route but no canon fails" or "stage P4 or later without a canon fails". | open |
| R1-8 | P1 | spec | stacks/fastapi/template/tests/conftest.py:28 | AC US2/7 | Nothing shows that database tests fail, not skip, with the compose hint when PostgreSQL is unreachable. | open |
| R1-9 | P1 | spec | docs/tech.md:57 | II | "Stack packages and the template smoke" lists the `stack.yaml` keys without `backend-contract` and describes `Template smoke` only for `react`. `Template smoke (fastapi)` and `Upstream skill drift (fastapi)` are not described. | open |
| R1-10 | P1 | spec | docs/tech.md:415 | II | The ADR-0061 skip table names only `react.yml`. Rule 3's path list omits `api/**`, which this change adds, and `fastapi.yml` is not mentioned. | open |
| R1-11 | P1 | spec, standards | docs/tech.md:23 | II | The product skill `af-fastapi` (scope `stack:fastapi`) is missing from the "Product skills" row and from the skills list of `docs/structure.md:75`. | open |
| R1-12 | P1 | spec | docs/roadmap.md:22 | FR-021 | The US-04 row does not cite NFR-11. The epic row E3 does not list FR-39 or FR-40. | open |
| R1-13 | P1 | standards | scripts/fastapi_skill_drift.py:85 | ADR-0040, ADR-0043 | The drift job opens its issue without `--type`. Every issue has a type (Task here); no type is only the fallback for an owner without types. | open |
| R1-14 | P1 | standards | generator/factory/init.py:34 | FR-35 | `NOT_COPIED` and `SKIPPED` now skip Python tool output, but no generator test fails without the change. | open |
| R1-15 | P2 | spec | .github/workflows/ci.yml:441 | III | Two new step names cite FR-37 (the dashboard requirement) where FR-39 is meant: lines 441 and 589. | open |
| R1-16 | P2 | spec | stacks/fastapi/template/pyproject.toml:17 | I | Plan decision 3 names `app/core/telemetry.py` with `opentelemetry-instrumentation-fastapi`. The template relies on FastAPI's native OpenTelemetry instead, and the plan's implementation notes do not record this. | open |
| R1-17 | P2 | spec | stacks/fastapi/golden/golden.py:273 | – | Plan decision 8 says each mutation fails its step "and the others pass". The runner checks only the named command. | open |
| R1-18 | P2 | standards | stacks/fastapi/template/app/core/problems.py:132 | plan decision 3 | `_data_error` matches pg8000's error repr for SQLSTATE 22021. This puts driver knowledge outside `app/core/db.py`, which claims to be the only module that knows the driver. | open |
| R1-19 | P2 | standards | docs/tech.md:26 | II | The fastapi row points its pins to `specs/195-fastapi-stack/plan.md`, a history record. The pins will be stale after the first bump. | open |
| R1-20 | P2 | standards | generator/factory/init.py:34 | – | The Python tool-output directories are listed twice, in `NOT_COPIED` and in `SKIPPED` (`generator/factory/__init__.py:24`). | open |
| R1-21 | P3 | standards | stacks/fastapi/template/app/core/upstream.py:35 | – | The httpx2 logger levels are set both at import here and in `configure_logging`. | open |
| R1-22 | P3 | standards | stacks/fastapi/template/scripts/check_licenses.py:68 | ADR-0024 | The certifi exception says "required by httpx". In `uv.lock` certifi comes through `requests` from the OTLP exporter; httpx2 uses truststore. | open |
| R1-23 | P3 | standards | scripts/tests/test_backend_packages.py:56 | – | `class GoldenSlice` comes after `unittest.main()`, as does `class CanonRules` in `scripts/tests/test_check_contract.py:172`; running either file directly skips them. | open |
| R1-24 | P3 | standards | scripts/tests/test_check_upstreams.py:64 | – | A `replace` call replaces a string with itself (dead code). | open |
| R1-25 | P3 | standards | stacks/fastapi/template/scripts/db_checks.py:4 | – | The docstring has a literal `\n   ` instead of a line break. | open |
| R1-26 | P3 | standards | stacks/fastapi/template/tests/conftest.py:18 | – | `hypothesis` is imported but not declared as a dev dependency; it arrives only through schemathesis. | open |

Verdict: blocked
