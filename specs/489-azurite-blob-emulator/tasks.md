# Tasks: Azure Blob Storage emulator in the fastapi stack

**Input**: Design documents from `specs/489-azurite-blob-emulator/` (spec.md, plan.md)

**Tests**: the spec asks for them (FR-007, FR-008, SC-001 to SC-003): the unit pins of the
compose service and the workflow step, and the golden slice's Blob step.

## Phase 1: Setup

- [x] T001 Roadmap row T-74 under E7 in `docs/roadmap.md` (ID reserved by the coordinator) and `T-74` in the title of #489

## Phase 2: Foundational

- [x] T002 Service `azurite` under the profile `blob` in `stacks/fastapi/managed/compose.yaml`, with its header comment (FR-001, FR-002, FR-005)

## Phase 3: User Story 1 – A product developer runs Blob tests locally (P1)

- [x] T003 [US1] Test in `generator/tests/test_fastapi_workflow.py`: `azurite` has the profile `blob`, an image pinned by digest, the port `${BLOB_PORT:-10000}:10000`, a health check, no volume; `db` and `idp` have no profile
- [x] T004 [US1] The commented Blob block in `stacks/fastapi/template/.env.example` (FR-006)

## Phase 4: User Story 2 – The product's CI runs the same tests (P1)

- [x] T005 [US2] Test: the job `API database` alone has the emulator step, guarded by the scope, before its `db` tests, naming the compose service; its script, run with a fake `docker`, starts `azurite` and writes `BLOB_CONNECTION_STRING` only for a lock with `azure-storage-blob`
- [x] T006 [US2] The step in `stacks/fastapi/managed/fastapi.yml` (FR-003, FR-004)
- [x] T007 [US2] The Blob step in `stacks/fastapi/golden/golden.py`: the workflow step's script on the template's lock (nothing started), then with `azure-storage-blob` (started), a test marked `db` that puts, reads and deletes a blob; `--profile blob down` at the end (FR-007)

## Phase 5: User Story 3 – A product without Blob storage pays nothing (P1)

- [x] T008 [US3] Run the template smoke of `fastapi` unchanged (FR-009) and the golden slice: both passed on 2026-12-10, no container left

## Phase 6: User Story 4 – The developer knows how to opt in (P2)

- [x] T009 [P] [US4] `stacks/fastapi/sections/tech.md` and `structure.md`: the Blob row, the opt-in, the names, the start and stop commands (FR-010)
- [x] T010 [P] [US4] `skills/af-fastapi/SKILL.md`: a short Blob paragraph (FR-010)
- [x] T011 [P] [US4] Core's `docs/tech.md` (the `fastapi` row) and `docs/structure.md` (the managed compose line) (FR-010)

## Phase 7: Polish & cross-cutting

- [x] T012 `uv run generator/factory_sync.py --check` and the generated-file checks; the checks of `AGENTS.md` the change touches (unit tests, doc IDs, sources, spec artefacts, commits, breaking): on 2026-12-10 1332 script tests OK (27 skipped), 386 generator tests OK, the template smoke of `fastapi` and the golden slice ("golden blob emulator: ok") passed locally
- [ ] T013 Roadmap row T-74 `done` in `docs/roadmap.md` (the pull request closes #489)

## Dependencies

T001 first. T002 before T003. Tests before their implementation (T003 before T002's review, T005
before T006). T007 after T006. T008 after T007. T009–T011 in parallel after T006. T012, T013 last.

## Parallel example

T009, T010 and T011 touch different files and can be done together after T006.
