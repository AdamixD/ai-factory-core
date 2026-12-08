# Tasks: Deploy-ready `fastapi` service (US-26)

**Input**: [spec.md](spec.md), [plan.md](plan.md)
**Tests**: required by the spec (FR-006, FR-007, FR-008, FR-011): each managed module comes with its
managed test, written first. Paths below are under `stacks/fastapi/` unless they start elsewhere.
**Parts**: A and B run in sub-sessions (own worktrees from this branch); C here (plan, "Split").

## Phase 1: Part A – image and server (US1, US2)

- [x] T001 [P] [A] [US1] `managed/api/tests/test_system_packages.py`, then `managed/api/scripts/system_packages.py` (plan 3)
- [x] T002 [P] [A] [US1] `template/system-packages.txt` (comments only) (plan 3)
- [x] T003 [A] [US1] `managed/api/Dockerfile`, `managed/api/Dockerfile.dockerignore` (plan 1, 2); build a fresh product's image by hand
- [x] T004 [A] [US2] `managed/api/scripts/http_probe.py` (plan 5)
- [x] T005 [A] [US2] `managed/api/tests/serve_probe.py`, `managed/api/tests/test_serve.py`, then `managed/api/scripts/serve.py` (plan 4, 6)

## Phase 2: Part B – migration step and readiness (US3, US4)

- [x] T006 [P] [B] [US3] `managed/api/tests/test_migrate.py`, then `managed/api/scripts/migrate.py` (plan 7)
- [x] T007 [P] [B] [US4] `managed/api/tests/test_readiness.py`, then `managed/api/app/core/readiness.py` (plan 8)
- [x] T008 [B] [US4] `template/app/main.py`: include the readiness router (plan 9)
- [x] T009 [B] [US3] `managed/compose.yaml`: services `migrate` and `app` (plan 10)

## Phase 3: Part C – CI, smoke, contract and docs (US5)

- [x] T010 [P] [C] [US5] `managed/api/scripts/image_smoke.py` (plan 11)
- [x] T011 [P] [C] [US5] `managed/fastapi.yml`: job `API image`, system packages steps; its entry in `scripts/tests/test_ci_scope.py` (plan 12)
- [x] T012 [C] `stack.yaml` managed entries, file classes, smoke, backend contract; `stacks/README.md` keys (plan 13)
- [x] T013 [P] [C] `docs/adr/ADR-0075-*.md` and its row in `docs/adr/README.md`
- [x] T014 [P] [C] `sections/tech.md`, `sections/structure.md`, `skills/af-fastapi/SKILL.md`, `template/.env.example`, `docs/runbooks/product-sync.md` (plan 14)
- [x] T015 [C] `docs/roadmap.md`: US-26 `in-progress`, the T-30 binding in Notes
- [x] T016 [C] `uv run generator/factory_sync.py` and `--check`

## Phase 3b: Bug #370 (after review round 1)

- [x] T020 [US2] `template/tests/rules/test_error_rules.py` raw-read tests, then `template/app/core/problems.py` `body_too_large` and its use in `_unexpected` and the `trace` middleware of `template/app/main.py` (FR-016)

## Phase 4: Integration and polish

- [x] T017 Merge parts A and B into this branch; run the template smoke with the image (SC-001) and the golden slice
- [ ] T018 Every check of AGENTS.md "Checks" and every `scripts/tests/*.sh`
- [ ] T019 Self-review (`af-code-review` axes) and `review.md`; PR body for the coordinator; prune images and part worktrees

## Dependencies

Parts A, B and C (T010–T016) run in parallel on disjoint files. T017 needs A, B and T010–T012.
T018 after T017; T019 last.
