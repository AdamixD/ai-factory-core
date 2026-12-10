# Implementation Plan: Azure Blob Storage emulator in the fastapi stack

**Branch**: `feat/489-azurite-blob-emulator` | **Date**: 2026-12-10 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/489-azurite-blob-emulator/spec.md`

## Summary

- `stacks/fastapi/managed/compose.yaml` gains the service `azurite` under the profile `blob`:
  `mcr.microsoft.com/azure-storage/azurite:3.38.0@sha256:c26024d6…f6eec` (the multi-arch index),
  command `azurite-blob --blobHost 0.0.0.0 --blobPort 10000 --inMemoryPersistence
  --skipApiVersionCheck`, port `${BLOB_PORT:-10000}:10000`, a health check that opens a TCP
  connection to port 10000 with the image's `node` (the image's own start command uses it; no
  `wget` reaches an anonymous Blob endpoint with a 2xx). The header comment names the start and
  stop commands, the opt-in and the connection string.
- `stacks/fastapi/managed/fastapi.yml`, job `API database`: after "Install from the lock file", a
  step "Azure Blob Storage emulator …" (`if: needs.scope.outputs.api != 'skip'`) that, when
  `grep -qx 'name = "azure-storage-blob"' uv.lock`, runs `docker compose -f compose.yaml up -d
  --wait azurite` and appends `BLOB_CONNECTION_STRING=UseDevelopmentStorage=true` to
  `$GITHUB_ENV`; otherwise it prints that the lock has no Blob SDK. The job's env already sets
  `DB_PASSWORD`, which the compose file's interpolation requires.
- `stacks/fastapi/template/.env.example`: a commented block with the three names.
- `stacks/fastapi/golden/golden.py`: a Blob step after the mutations. It reads the workflow step's
  script from the product's `.github/workflows/fastapi.yml` (standard library: the literal block
  under the step's `run: |`), runs it in `api/` with a temporary `GITHUB_ENV`: on the template's
  lock it must start nothing and write nothing; then `uv add azure-storage-blob==12.31.1`, a test
  `tests/test_blob_golden.py` marked `db` (create a throwaway container, put, read, delete, delete
  the container), the step again (must start `azurite` and write the connection string), and
  `pytest -m 'db and not contract' tests/test_blob_golden.py` with that environment. The step's
  files are restored with git afterwards; the final `down` names `--profile blob`.
- `generator/tests/test_fastapi_workflow.py`: a class pinning the compose service (profile, digest,
  port, health check, no volume; `db` and `idp` without a profile) and the workflow step (only in
  `API database`, guarded by the scope, before the `db` tests, the compose service named, the lock
  condition), and running the step's script with a fake `docker` on `PATH` against a lock with and
  without the package.
- Docs: the stack's `sections/tech.md` (a Blob storage row, the commands) and `sections/structure.md`
  (the compose line), `skills/af-fastapi/SKILL.md` (a short Blob paragraph), core's
  `docs/tech.md` (the `fastapi` row) and `docs/structure.md` (the managed compose line); roadmap
  row T-74 `done` before the final review.

Not breaking under ADR-0074: no managed file goes, no key of `.factory/factory.yaml` changes, no
check gets stricter for a product without the Blob SDK; the workflow change is warning W1. The
pull request carries a `Not breaking:` line.

## Technical Context

- Docker Compose v2 (profiles; a service with a profile starts when named; `down` without the
  profile leaves it running – checked locally 2026-12-10 with Compose of Docker 29.10.1).
- Azurite 3.38.0 (built 2026-11-18, MIT), Blob only through `azurite-blob`.
- `azure-storage-blob` 12.31.1 (MIT): `BlobServiceClient.from_connection_string(
  "UseDevelopmentStorage=true")` resolves to `http://127.0.0.1:10000/devstoreaccount1` (checked).
- Core tests: `unittest` with PyYAML (`generator/tests`); golden.py is standard library only.

## Research

- R1 opt-in signal: `uv.lock` is committed and `--locked` in every job, so a lock entry is the
  product's real dependency; a `[[package]]` entry is the line `name = "<package>"` exactly.
- R2 credentials: the emulator's account key is public but would trip `check_env_files.py`
  (a `KEY` part) and gitleaks' generic rules; `UseDevelopmentStorage=true` avoids any key.
- R3 production credential: the template's ruff config bans `azure.identity` (GR-AUTH-006, "no
  identity-provider SDK"), so managed identity for `BLOB_ACCOUNT_URL` needs a decision in US-31
  (#488): an input for its ADR, not decided here.
- R4 `docker compose down` without `--profile blob` leaves `azurite` running (checked); the docs
  and golden.py use `--profile blob down`.

## Constitution Check

- I (spec-driven): full path, `specs/489-azurite-blob-emulator`, issue #489 – pass.
- II (`docs/` living state): stack sections, `af-fastapi`, `docs/tech.md`, `docs/structure.md` and
  the roadmap in the same pull request – pass.
- III (stable IDs): T-74 reserved by the coordinator; no new FR or ADR – pass.
- IV (no fork of Spec Kit): nothing under `.specify/` – pass.
- V (one source): the image is pinned once, in the managed compose file; CI starts it from there –
  pass.
- VI (guardrails are checks): the unit test pins the step; the golden slice proves it end to end –
  pass.
- VII (decisions recorded): the spec's Clarifications and the roadmap row – pass.
- VIII (English): every artefact in English – pass.

## Project Structure

### Documentation (this feature)

```text
specs/489-azurite-blob-emulator/
├── spec.md
├── plan.md
├── tasks.md
├── review.md        # af-code-review
└── checklists/requirements.md
```

### Source Code (repository root)

```text
stacks/fastapi/managed/compose.yaml           # service azurite, profile blob
stacks/fastapi/managed/fastapi.yml            # job API database: the opt-in step
stacks/fastapi/template/.env.example          # the commented Blob block
stacks/fastapi/golden/golden.py               # the Blob step
generator/tests/test_fastapi_workflow.py      # the pins and the step's script
stacks/fastapi/sections/{tech,structure}.md   # product docs
skills/af-fastapi/SKILL.md                    # product skill
docs/tech.md, docs/structure.md, docs/roadmap.md
```

## Complexity Tracking

None.
