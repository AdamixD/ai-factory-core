# Review record: 489-azurite-blob-emulator

## Round 1 – 2026-12-10 – `4ac575de`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | specs/489-azurite-blob-emulator/spec.md:150 | AC US4/1 | Acceptance scenario US4/1 (the `azurite` comment of `api/compose.yaml` names the profile, the start and stop commands, the CI trigger and `BLOB_CONNECTION_STRING=UseDevelopmentStorage=true`) has no test and no recorded check; `BlobEmulatorIsOptIn` pins only the YAML values. | fixed in `fdd4d1ac` |
| R1-2 | P2 | standards | skills/af-fastapi/SKILL.md:191 | US-31, GR-AUTH-006 | The skill, the stack's tech.md, the template's `.env.example` and the compose comment present "`BLOB_ACCOUNT_URL` in production with the platform's identity" as working today; the template's ruff bans `azure.identity` (GR-AUTH-006) and the production credential waits for US-31, which the product-facing text does not say. | fixed in `fdd4d1ac` |
| R1-3 | P2 | spec | docs/tech.md:28 | FR-010 | FR-010 asks each listed document to describe the service, the opt-in, the settings names and the stop command; core's `docs/tech.md` lacks `BLOB_ACCOUNT_URL`, `BLOB_CONTAINER` and the stop command, the compose comment lacks `BLOB_CONTAINER`, both `structure.md` files name only the service. | fixed in `fdd4d1ac` |
| R1-4 | P3 | spec | stacks/fastapi/sections/tech.md:12 | spec Edge Cases | The stack's tech.md and `af-fastapi` show `BLOB_PORT` without saying that another port needs an explicit connection string ("The docs say so"). | fixed in `fdd4d1ac` |
| R1-5 | P3 | spec | stacks/fastapi/golden/golden.py:507 | plan.md Summary | The plan says the Blob step's files are restored with git afterwards; `blob()` leaves the `uv add` changes and `tests/test_blob_golden.py` in place. | fixed in `fdd4d1ac` |
| R1-6 | P3 | spec | skills/af-fastapi/SKILL.md:58 | Clarifications Q3, plan R3 | The skill adds "no SAS to consumers" for production, which no clarification or FR decides; the production credential is US-31's. | fixed in `fdd4d1ac` |

Verdict: blocked

## Round 2 – 2026-12-10 – `fdd4d1ac`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
