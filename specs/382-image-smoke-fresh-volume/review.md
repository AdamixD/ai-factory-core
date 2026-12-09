# Review record: 382-image-smoke-fresh-volume

## Round 1 – 2026-12-09 – `44b25ff`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | stacks/fastapi/golden/golden.py:88 | AC US1/3 | Nothing tests that the `db` container is not recreated, or that a stale `migrate` container is removed before `up app`: without `--no-recreate` (in `main` and `compose_order`) and the removal of `migrate`, both golden smoke steps still pass. Compare the `db` container before and after the smoke. | fixed in `8816e9a` |
| R1-2 | P1 | spec | stacks/fastapi/golden/golden.py:96 | AC US1/2 | The fresh-volume step does not check that no `image_smoke_<hex>` database is left. | fixed in `8816e9a` |
| R1-3 | P3 | standards | stacks/fastapi/golden/golden.py:98 | – | The fresh-volume step takes the database name and user from the shell's defaults, not from the product's `api/.env` that the smoke and compose read. | fixed in `8816e9a` |
| R1-4 | P3 | standards | stacks/fastapi/managed/api/scripts/image_smoke.py:197 | – | `env_files` drops the smoke's overrides file without a message when it is missing; only the optional `.env` needs the presence test. | fixed in `8816e9a` |

Verdict: blocked

## Round 2 – 2026-12-09 – `8816e9a`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P3 | standards | stacks/fastapi/golden/golden.py:87 | – | `set -- $(…get_settings…)` hides a failure of the settings command from `set -e`; the step still fails at `psql`, but names an empty role or database instead of the settings error. | deferred: #383 |

Verdict: pass with remarks
