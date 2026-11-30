# Tasks: Stage skill eval follow-ups – change request register, stateless data model, eval fixture

**Input**: `specs/046-stage-eval-follow-ups/spec.md`, `plan.md`, `research.md`.

## Phase 1: Setup

- [x] T001 Create issue #46 and branch `feat/46-stage-eval-follow-ups` (core extension script) in a worktree from `origin/develop`
- [x] T002 Record the maintainer's decisions (spec, Clarifications) and the technical choices (research.md)

## Phase 2: Change request register (US1, US2)

- [x] T003 [US1] `docs/requirements/changes.md` in `stacks/common/template/` and core (plan §1); `merge=union` in both `.gitattributes`; register template rules point to it (FR-002)
- [x] T004 [P] [US2] `scripts/ci/check_doc_ids.py`: `check_changes()` (plan §4) (FR-005)
- [x] T005 [P] [US2] `scripts/tests/test_check_doc_ids.py`: US2 scenarios 1–5 and the existing ADR and requirement checks (FR-011)

## Phase 3: Skills (US1, US3, US4)

- [x] T006 [US1] [US3] `skills/af-requirements/SKILL.md` (change request operation, domain model step) and `references/change-requests.md` (FR-001)
- [x] T007 [P] [US3] `skills/af-grilling/references/product-level.md`: a change request is product-level grilling (FR-003)
- [x] T008 [P] [US1] `skills/af-prototype/SKILL.md` step 6 and `references/acceptance-record.md`; `skills/af-roadmap/references/roadmap-format.md` `dropped` rule (FR-004)
- [x] T009 [P] [US4] `skills/af-derive-model/references/data-model-format.md` (Computed values, No stored entities, references) and SKILL.md step 4 (FR-006)
- [x] T010 Skills review against `writing-for-agents` (steps with "Done when", formats in `references/`, under 500 lines); `uv run generator/factory_sync.py`

## Phase 4: Fixture and evals (US5)

- [x] T011 [US5] `skills/af-roadmap/evals/fixture/fixture.py`: `gh` stub, prototype code in `p2`, `p2-new-source`, `p3`, `CR-001` in `p1-cr`, docstring (FR-007)
- [x] T012 [US5] Run the fixture for every state; `check_sources.py`, `check_roadmap.py`, `check_contract.py`, `check_doc_ids.py` in each; `npm ci && npm run typecheck` in a `p3` product (SC-003)
- [x] T013 [US1] [US3] [US5] `skills/af-requirements/evals/evals.json` (new, two cases); `af-roadmap` case `en-issues-after-yes` and setup; updated expectations of `pl-acceptance`, `en-derive-ui`, `pl-zod-mismatch` (no setup), `en-service-from-postman` (FR-008)

## Phase 5: Documents

- [x] T014 ADR-0027 (`proposed`) through `af-adr` and its index row; FR-17 through `af-requirements` (`proposed`); `docs/structure.md` and the template's `docs/structure.md` name `changes.md` (FR-010)

## Phase 6: Verification

- [x] T015 Re-run 8 eval cases with sub-agents in fresh fixture products (af-roadmap `en-change-request`, `en-issues-after-yes`; af-prototype `pl-acceptance`; af-derive-model `en-derive-ui`, `pl-zod-mismatch`, `en-service-from-postman`; af-requirements `en-cr-variants`, `pl-cr-withdraw`); fix failures; record `evals-results.md` (FR-009, SC-001)
- [x] T016 Every check in `AGENTS.md`, including `Init smoke` steps and the template smoke (SC-002, SC-004); commit locally

## Dependencies

T003 before T004–T006; T006 before T013; T011 before T012, T013 and T015; T014 before T016.
