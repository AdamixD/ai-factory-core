# Tasks: Accept CR-024 and FR-63, deprecate FR-58

**Input**: [spec.md](spec.md), [plan.md](plan.md)

One user story (US1, P1); no setup or foundational phase, no tests requested (the repository's
checks are the validation, SC-001).

## Phase 1: User Story 1 – the records name the current Copilot parity requirement (P1)

**Independent test**: `check_doc_ids.py`, `check_roadmap.py`, `test_deprecated_citations.py` and
`factory_sync --check` pass.

- [x] T001 [US1] Statuses: CR-024 `accepted` in docs/requirements/changes.md; FR-58 `deprecated (→ FR-63)` and FR-63 `accepted` in docs/requirements/requirements.md, both Sources with "accepted by the maintainer 2026-12-11" (spec FR-001; plan decision 1)
- [x] T002 [P] [US1] Citations of FR-58 → FR-63 in .github/workflows/ci.yml, generator/factory/profile.py and generator/tests/test_copilot.py, then `uv run generator/factory_sync.py --check` (spec FR-002; plan decision 2)
- [x] T003 [P] [US1] Roadmap: FR-58 → FR-63 in the FR column of docs/roadmap.md (E6, T-63, T-64, US-42, US-43, US-44, T-65, T-66, T-69) (spec FR-002; plan decision 3)
- [x] T005 [P] [US1] Living docs: FR-58 → FR-63 in docs/tech.md, docs/product.md and docs/runbooks/copilot-harness-test.md (spec FR-003; plan decision 4; review R1-1 to R1-3)

## Phase 2: Polish

- [x] T004 Checks and their record under "Recorded checks" in specs/591-accept-cr024-fr63/tasks.md (spec SC-001; plan decision 5)

## Dependencies

T001 first (T002 and T003 make the deprecated-citations test and CI `Roadmap` pass only against the
new statuses); T002 and T003 touch different files and run in parallel; T004 last. MVP: the whole
story.

## Recorded checks (2026-12-11)

- AC US1/1: `check_doc_ids.py --base origin/develop` ok (requirements, changes, specs); CR-024 and
  FR-63 read `accepted`, FR-58 `deprecated (→ FR-63)`.
- AC US1/2: `python3 -m unittest discover -s scripts/tests -p 'test_*.py'` passes (1661 tests, 51
  skipped), `test_deprecated_citations` among them; `git grep FR-58` outside `docs/` and `specs/`
  finds nothing; `factory_sync.py --check` ok; the generator tests pass (488); `test_setup_rulesets`
  passes.
- AC US1/3: `check_roadmap.py` ok; `check_sources.py` and `check_spec_artifacts.py` (full path) ok.
- After T005 (review round 1): `grep -rn FR-58 docs` finds only the ADRs, the registers and the
  roadmap's non-FR columns; `check_doc_ids.py --base origin/develop`, `test_deprecated_citations`
  and `check_spec_artifacts.py` ok.
