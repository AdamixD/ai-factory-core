# Tasks: ADR and FR checks

**Input**: [spec.md](spec.md), [plan.md](plan.md), [research.md](research.md)
**Tests**: required by the spec (SC-001): one failing case per rule in
`scripts/tests/test_check_doc_ids.py`, written before the rule.

## Phase 1: Setup

- [x] T001 Rebase `feat/354-adr-fr-checks` onto an `origin/develop` that contains #353 (`git log origin/develop --oneline | grep '#353'`); recheck the 23 ADRs of research.md and that the repository passes `check_doc_ids.py`

## Phase 2: User Story 2 – inconsistent data fails CI (P1)

- [x] T002 [US2] Tests in `scripts/tests/test_check_doc_ids.py`: asymmetric `superseded-by`; accepted `supersedes` without the old ADR's `superseded-by` / status; proposed `supersedes` passes; `superseded` without `superseded-by`; unknown supersede target; unknown requirement status; withdrawn `deprecated` passes; missing `deprecated (→ X)` target; unknown FR / ADR / CR in a spec's Sources table; spec-local `FR-001`, `core ADR-0044` and IDs outside the table pass; a spec without Sources passes
- [x] T003 [US2] `scripts/ci/check_doc_ids.py`: frontmatter parser and the supersede rules (plan 1, 3)
- [x] T004 [US2] `scripts/ci/check_doc_ids.py`: requirement status set and deprecation targets (plan 4)
- [x] T005 [US2] `scripts/ci/check_doc_ids.py`: `check_specs` for Sources tables (plan 5); docstring

## Phase 3: User Story 1 – "Refined by" (P1)

- [x] T006 [US1] Tests: matching cell passes; missing and wrong refiner fail with the expected value; unknown and self `refines` fail; three-column index passes without `refines` and fails with one; `-` accepted for `–`
- [x] T007 [US1] `scripts/ci/check_doc_ids.py`: `refines` and the "Refined by" column (plan 2)
- [x] T008 [US1] `refines:` in the 23 ADRs of research.md (frontmatter only)
- [x] T009 [US1] `docs/adr/README.md`: the column in every row, the frontmatter and CI bullets

## Phase 4: User Story 3 – the skills (P2)

- [x] T010 [US3] `skills/af-adr/SKILL.md` (Refines step, index column, verify) and `assets/adr-template.md` (`refines:`); eval `en-adr-refines` in `skills/af-adr/evals/evals.json`
- [x] T011 [US3] `skills/af-requirements/SKILL.md` step 6 (`implemented` at acceptance with evidence); evals `en-accept-implemented` (evidence on `develop`: `implemented`, new fixture state `p1-done-implemented` in `skills/af-roadmap/evals/fixture/fixture.py`) and `en-accept-implemented-no-evidence` (`accepted` only) in `skills/af-requirements/evals/evals.json`
- [x] T012 [US3] `uv run generator/factory_sync.py` (generated copies)

## Phase 5: Polish

- [x] T013 `docs/requirements/requirements.md` rules header (status flow at acceptance, the CI bullet)
- [x] T014 `docs/roadmap.md`: T-24 narrowed, issue #354, in-progress; T-37 appended after T-24 (`planned`)
- [x] T015 Run the two evals in fresh fixtures (one subagent each) and record them in `evals-results.md`
- [ ] T016 Run every check of AGENTS.md "Checks" that the change touches: script and generator tests, `factory_sync.py --check`, `check_must_coverage.py --list`, `check_doc_ids.py`, `check_sources.py`, `check_commits.py`, `check_spec_artifacts.py`

## Dependencies

T001 before T008, T009, T013, T014. T002 before T003–T005; T006 before T007; T007 before T009
(the column values come from the check). T010–T011 before T012.
