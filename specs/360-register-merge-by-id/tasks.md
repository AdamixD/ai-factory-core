# Tasks: Merge the shared registers by ID

**Input**: [spec.md](spec.md), [plan.md](plan.md), [research.md](research.md)
**Tests**: required by the spec (SC-001, SC-002): unit cases per rule in
`scripts/tests/test_merge_registers.py` and the train cases in `scripts/tests/test_update_branch.sh`.

## Phase 1: Setup

- [x] T001 Roadmap row T-39 and issue #360 (Task, parent E4 #277) through `af-roadmap`; branch from `develop` at `e7357bb`
- [x] T002 Replay the merges of #349, #357, #358 and #359 with a prototype driver (research R1) and check how git runs drivers (R2)

## Phase 2: User Story 1 – parallel row changes land through the train (P1)

- [x] T003 [US1] Tests in `scripts/tests/test_merge_registers.py`: identical files unchanged; changed row beside appended row (#349); appends on both sides in merge order; identical addition once; different cells of one row; roadmap changes and appends on both sides (#357, #358); a row moved to Done; deletion; insertion keeps its place; appended column with a cell change; prose on both sides; CRLF; ID collision keeps both rows and warns
- [x] T004 [US1] `scripts/merge_registers.py`: parsing, skeleton merge, row and cell merge, order, collision, fallback (plan 1–4, 6, 7)
- [x] T005 [US1] `.gitattributes`: `merge=register` for the four files
- [x] T006 [US1] `scripts/update-pr-branch.sh`: pass the driver by `git -c` (plan 8); `scripts/tests/test_update_branch.sh`: the roadmap in the seed, a changed row next to appended rows, the duplicate-ID case with both rows kept

## Phase 3: User Story 2 – a real conflict stops with the ID named (P1)

- [x] T007 [US2] Tests: same cell changed differently; change against deletion; a row in the old layout after a column change (#359); prose conflict; ID in two tables falls back to text
- [x] T008 [US2] `scripts/merge_registers.py`: conflict markers per row, messages, layout check (plan 3, 5)
- [x] T009 [US2] `scripts/tests/test_update_branch.sh`: a same-cell roadmap conflict exits 3, names the file and the ID, pushes nothing

## Phase 4: User Story 3 – a session merging develop by hand (P2)

- [x] T010 [US3] `scripts/tests/test_update_branch.sh`: a hand merge with the setup line from a subdirectory merges the roadmap by ID
- [x] T011 [US3] `scripts/ci/check_review_record.py`: re-merge with the driver; test that a merge the driver resolved needs no round; the fake `git` of the re-merge test matches `merge-tree` after `-c`
- [x] T012 [US3] `scripts/factory_dashboard.py`: `merge=register` files are union files for collisions; test

## Phase 5: Polish

- [x] T013 ADR-0073 (`refines: ADR-0003`) and its index row; "Refined by" of ADR-0003
- [x] T014 `docs/tech.md` ("Shared registers", the collisions, local setup), `docs/structure.md`, `docs/GLOSSARY.md`, AGENTS.md (rule on "Update branch", Setup)
- [x] T015 [US4] Products per D2: managed `scripts/merge_registers.py`; `stacks/common/gitattributes-block`; block files in `generator/factory/product.py` and `init.py`; the template `.gitattributes`; `sync_exemption.py` rule 5; the setup line in `stacks/common/agents-block.md`; tests `GitattributesBlock` (old union lines and own lines, second sync, in-place replacement, conflict) and `test_sync_exemption.py` (block appended exempt, line outside changed not exempt, markers tied); the `Init smoke` assertions in `.github/workflows/ci.yml`; `docs/tech.md`, `docs/runbooks/product-sync.md`, `docs/structure.md`, `docs/architecture.md`, ADR-0073
- [ ] T016 Run every suite: `scripts/tests` and generator tests, every `scripts/tests/*.sh`, `check_doc_ids.py`, `check_roadmap.py`, `check_sources.py`, `factory_sync.py --check`, `check_must_coverage.py --list`, `check_commits.py`, `check_spec_artifacts.py`, ShellCheck on the changed shell files

## Dependencies

T002 before T004; T003 before T004; T007 before T008; T004 before T006, T009–T011; T013 before T014; T015 after D2; T016 last.
