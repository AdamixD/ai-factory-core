# Review record: 278-deploy-ready-fastapi

## Round 1 – 2026-12-08 – `13f1b87`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P0 | spec | stacks/fastapi/managed/fastapi.yml:229 | FR-004, Clarification Q5 | `API image` does not install `system-packages.txt` on the runner, although FR-004, Q5, `system-packages.txt` and `sections/tech.md` say it does. | fixed in `fe9bde9` |
| R1-2 | P1 | spec | stacks/fastapi/managed/api/Dockerfile.dockerignore:16 | AC US1/5 | Nothing proves that an `api/.env` stays out of the build context and the image. | fixed in `fe9bde9` |
| R1-3 | P1 | spec | stacks/fastapi/managed/api/Dockerfile:43 | AC US1/6 | Nothing proves that the running image reads `contracts/upstreams.yaml` where `upstream.py` looks for it. | fixed in `fe9bde9` |
| R1-4 | P1 | spec | stacks/fastapi/managed/compose.yaml:82 | AC US3/4, FR-010 | Nothing proves that `app` starts only after `migrate` completed; the image smoke uses `--no-deps`. | fixed in `fe9bde9` |
| R1-5 | P1 | spec | stacks/fastapi/managed/api/app/core/readiness.py:111 | AC US4/5, FR-008 | No test shows that `/ready` stays 200 with an unreachable identity provider. | fixed in `fe9bde9` |
| R1-6 | P1 | spec | docs/structure.md:142 | II | The `stacks/fastapi/` entries omit the `API image` job, the new managed files and `system-packages.txt`. | fixed in `fe9bde9` |
| R1-7 | P1 | spec | docs/tech.md:26 | II | The stack row and the template smoke paragraph do not record the base images, the image, the server, ADR-0075 or that the smoke and the golden slice build the image. | fixed in `fe9bde9` |
| R1-8 | P2 | spec | specs/278-deploy-ready-fastapi/plan.md:181 | T-30 | The raw-read 500 defect of T-30's template files is not tracked by an issue. | fixed in `fe9bde9` |
| R1-9 | P3 | spec | scripts/tests/test_ci_scope.py:180 | – | The `image` job's entry in `test_ci_scope.py` is named neither in the plan nor in the tasks. | fixed in `fe9bde9` |
| R1-10 | P1 | standards | stacks/fastapi/managed/api/tests/test_serve.py | FR-005 | Nothing tests that `serve.py` passes `WEB_CONCURRENCY`, `FORWARDED_ALLOW_IPS` and `GRACEFUL_SHUTDOWN_TIMEOUT` to Uvicorn, nor JSON logs with more than one worker. | fixed in `fe9bde9` |
| R1-11 | P2 | standards | stacks/fastapi/managed/api/scripts/image_smoke.py:94 | FR-011 | `http_probe.ProbeError` and a `JSONDecodeError` escape the smoke's handling: no retry while starting, no container log on failure. | fixed in `fe9bde9` |
| R1-12 | P3 | standards | stacks/fastapi/managed/fastapi.yml:225 | – | Two blank lines before the `image` job. | fixed in `fe9bde9` |
| R1-13 | P3 | standards | stacks/fastapi/managed/api/scripts/image_smoke.py:68 | – | Duplicated helpers (`header()`, `free_port`, the `empty_database` fixture and `HINT`). | carried: R2-1 |
| R1-14 | P3 | standards | stacks/fastapi/managed/api/scripts/image_smoke.py:100 | – | `system_packages()` runs the script twice; `has_migrations()` rechecks the suffix of a `*.py` glob. | fixed in `fe9bde9` |

Verdict: blocked

## Round 2 – 2026-12-08 – `bcd27f1`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

R1-1 to R1-12 and R1-14 are fixed; R1-13 is fixed in part and carried as R2-1.

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P3 | standards | stacks/fastapi/managed/api/scripts/image_smoke.py:55 | – | Still copied: `free_port()` (image smoke, `test_serve.py`, `test_readiness.py`), `HINT` and the `empty_database` fixture (`test_readiness.py`, `test_migrate.py`); the managed tests cannot share a template `conftest.py` change. | carried: R3-1 |
| R2-2 | P2 | standards | stacks/fastapi/template/app/core/problems.py:171 | FR-016 | The `body_too_large` branch of `_unexpected` is not reached through `create_app` (the `trace` middleware answers first), so no test covers it. | fixed in `eb56a2b` |
| R2-3 | P3 | standards | stacks/fastapi/managed/api/tests/test_serve.py:285 | – | `test_every_worker_logs_json` waits for the server without the fixture's kill fallback. | fixed in `eb56a2b` |
| R2-4 | P3 | standards | stacks/fastapi/managed/fastapi.yml:263 | – | The system packages step is repeated word for word in three jobs. | carried: R3-2 |
| R2-5 | P3 | spec | stacks/fastapi/managed/api/scripts/image_smoke.py:17 | plan.md item 11 | Plan item 11 lists neither the new image smoke checks (`.env`, `upstreams.yaml`, the compose order) nor `names` instead of `check`. | fixed in `eb56a2b` |
| R2-6 | P3 | spec | specs/278-deploy-ready-fastapi/spec.md:308 | – | FR-016 stands before FR-015. | fixed in `eb56a2b` |

Verdict: pass with remarks

## Round 3 – 2026-12-08 – `b04aacc`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

R2-2, R2-3, R2-5 and R2-6 are fixed; no new finding. R2-1 and R2-4 are carried. One reviewer covered both axes of the one-commit delta. R1-8 was fixed under bug #370.

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P3 | standards | stacks/fastapi/managed/api/scripts/image_smoke.py:55 | – | Still copied: `free_port()`, `HINT` and the `empty_database` fixture across the managed tests and the image smoke (R2-1). | open |
| R3-2 | P3 | standards | stacks/fastapi/managed/fastapi.yml:263 | – | The system packages step is repeated word for word in three jobs (R2-4). | open |

Verdict: pass with remarks
