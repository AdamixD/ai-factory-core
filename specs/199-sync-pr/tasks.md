# Tasks: Product sync from core tags

**Input**: [spec.md](spec.md), [plan.md](plan.md)

Parts A, B and C own disjoint files (plan "Project Structure"); they meet only at the fixed
interfaces I1–I4 of the plan. Tests come first in every part: write them, see them fail,
then implement. `[P]` = can run in parallel with the other part.

## Setup

- [x] T001 Spec, plan, tasks, ADR-0064 (proposed) and its index row; roadmap rows US-13 and US-25 (spec Input; plan Part C.1)

## Part A – generator (owner: `generator/**`, `stacks/common/agents-block.md`, `stacks/common/template/AGENTS.md`)

- [ ] T010 [P] Tests first: `generator/tests/test_product_sync.py` with the fixture (tagged throwaway core, init `--skip-speckit` product, bare `origin`, fake `gh`, fake Spec Kit runner) and the cases of spec US1–US4 and SC-001; they fail (spec US1–US4; plan A.8)
- [ ] T011 Split `init.plan()` into `layers()` and `plan()`; product mode's file selection by layer (spec FR-001; plan A.1)
- [ ] T012 `stacks/common/agents-block.md` and the block insertion; template `AGENTS.md` text (spec FR-001, US2.4; plan I2)
- [ ] T013 `generator/factory/product.py`: expected files, manifest, lock, conflict rule, report (spec FR-001, FR-003, FR-004; plan A.2, A.3, I2)
- [ ] T014 Source guard and `--unreleased` (spec FR-005, US3; plan A.4)
- [ ] T015 `generator/factory/speckit.py`: `SPECKIT_PATHS`, temp install, apply, compare; a test that `SPECKIT_PATHS` equals the helper's (after T020) (spec FR-002, FR-007; plan A.5, I2)
- [ ] T016 `--check` in product mode (spec FR-007, US4; plan I1)
- [ ] T017 `--pr`: the sync issue (created or reused by exact title, type Task when available), branch, commit `chore: #<N> sync …`, force-with-lease push, `gh pr create`/`edit`, body with `Closes #<N>` and the first-sync `Catalogue` override line (spec FR-006, US1.1–2; plan A.6)
- [ ] T018 `factory init` writes the block, the manifest and the lock; `test_init.py` updated (spec FR-003; plan A.7)
- [ ] T019 CLI in `generator/factory_sync.py` per I1 (usage errors, exit codes, output) (spec FR-001–FR-007; plan I1)

## Part B – CI (owner: `scripts/ci/**`, `scripts/factory_status.py`, `scripts/tests/**`, `stacks/common/stack.yaml`, `stacks/common/managed/*.yml`, `stacks/react/managed/ci.yml`, `.github/workflows/ci.yml`)

- [ ] T020 [P] Tests first: `scripts/tests/test_sync_exemption.py` (plan B.1 cases), then `scripts/ci/sync_exemption.py` per I3 (spec FR-009, US5; plan B.1, I3)
- [ ] T021 Tests first, then the skip in `check_spec_artifacts.py` and `check_review_record.py`; `test_check_spec_artifacts.sh` and `test_check_review_record.py` keep the ADR-0042 cases and add exempt and extra-file cases (spec US5.1–3; plan B.2, B.7)
- [ ] T022 Tests first, then the skip in `check_catalogue_changes.py` and the helper copy in `stacks/react/managed/ci.yml` (spec US5.1–2; plan B.3)
- [ ] T023 `check_commits.py` unchanged for titles and commits; its branch rule only after plan Q5 is answered (plan B.4)
- [ ] T024 `review_summary.py` line for an exempt sync pull request; `factory_status.py` recognises `sync/core-vX.Y.Z`; their tests (plan B.5)
- [ ] T025 Job `Core sync` in `stacks/common/managed/ci.yml` (no lock or `tag: null` → pass with the notice "not synced yet") and `scripts/tests/test_core_sync_job.py`; managed entry of the helper in `stacks/common/stack.yaml` (spec FR-008, US4; plan B.6, I4)
- [ ] T026 Core `Init smoke`: product-mode `--check --unreleased` on the smoke product (after T018, T019) (spec SC-003; plan B.6)

## Part C – documents (owner: `docs/**`, `AGENTS.md`, `policies/git/POLICY.md` and its regenerated `.claude/rules/af-git.md`)

- [ ] T030 [P] `docs/architecture.md`, `docs/tech.md`, `docs/structure.md` (spec FR-010; plan C.2–C.4)
- [ ] T031 [P] `docs/runbooks/product-sync.md`: local run, sync issue, conflicts, first-sync `Catalogue` override, "not synced yet", and the requirement for US-25 that its App also needs `issues: write` (spec FR-010, SC-004; plan C.5)
- [ ] T032 `AGENTS.md`; GR-GIT-003 in `policies/git/POLICY.md` only if plan Q5 keeps `sync/core-vX.Y.Z` (then `uv run generator/factory_sync.py`) (spec FR-010; plan C.6)

## Finish

- [ ] T040 Answer to plan Q5 applied (T017, T020, T023, T032); Q1–Q4 are answered and already in T015, T017, T022, T025, T031
- [ ] T041 Run the checks of `AGENTS.md` (spec SC-002, SC-003):
  ```bash
  python3 scripts/ci/check_doc_ids.py
  python3 scripts/ci/check_speckit_drift.py --offline
  uv run generator/factory_sync.py --check
  uv run --no-project --with pyyaml==6.0.4 --with skills-ref==0.1.1 python scripts/ci/check_must_coverage.py --list
  python3 scripts/ci/check_sources.py
  python3 scripts/ci/check_env_files.py
  python3 -m unittest discover -s scripts/tests -p 'test_*.py'
  uv run --no-project --with pyyaml==6.0.4 --with skills-ref==0.1.1 python -m unittest discover -s generator/tests -t generator
  python3 scripts/ci/check_commits.py --title "feat: #199 sync products from core tags" --range origin/develop..HEAD --head-branch "$(git branch --show-current)"
  python3 scripts/ci/check_spec_artifacts.py --base origin/develop --head-branch "$(git branch --show-current)"
  python3 scripts/ci/check_review_record.py --base origin/develop --head-branch "$(git branch --show-current)"
  d="$(mktemp -d)/react"; uv run generator/factory_init.py --product smoke --stack react --skip-speckit "$d" && uv run generator/stack_smoke.py --stack react "$d"
  d="$(mktemp -d)/api"; uv run generator/factory_init.py --product smoke --stack fastapi --skip-speckit "$d" && uv run generator/stack_smoke.py --stack fastapi "$d" && python3 stacks/fastapi/golden/golden.py run "$d"
  bash scripts/tests/test_check_commits.sh
  bash scripts/tests/test_check_spec_artifacts.sh
  bash scripts/tests/test_create_feature_branch.sh
  ```
- [ ] T042 Review with `af-code-review` (round in `specs/199-sync-pr/review.md`), then `af-pr`
