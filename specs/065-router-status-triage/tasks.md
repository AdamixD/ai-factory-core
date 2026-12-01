# Tasks: Router `af-factory`, `factory status` and bug triage

**Input**: [spec.md](spec.md), [plan.md](plan.md)

**Tests**: included for the script (the plan names them); skills are tested by
evals.

## Phase 1: Foundation – the state command (User Story 2, P1; blocks US1 and US3)

- [x] T001 [US2] Write `scripts/tests/test_factory_status.py` first: temporary git repositories for a product without roadmap, P0b, P1 with a ready item, a due clarification, an invalid roadmap, files in `incoming/`, feature steps `specify` → `clarify-plan` → `tasks` → `analyze-implement` → `implement` → `review` (missing and blocking) → `pr`, lean, spike, detached HEAD, core on `develop`; a `gh` stub on `PATH` for `ci`, `merge` and `done`; `--offline`, missing `gh`, failing `gh`; determinism (two runs byte-identical); exit 2 outside a repository. Run it and see it fail (FR-001..006, SC-001, SC-002)
- [x] T002 [US2] Write `scripts/factory_status.py` (profile, stage and roadmap through `check_roadmap`, sources, requirements, branch, feature, review coverage through `check_review_record`, steps, gates, GitHub, text and JSON output) until T001 passes (FR-001..006)
- [x] T003 [US2] Add `scripts/factory_status.py` to the `managed:` list of `stacks/common/stack.yaml` and a step to `Init smoke` in `.github/workflows/ci.yml` that runs it offline in the `ui: none` product and asserts schema 1, kind `product` and exit 0 (FR-007, SC-005)

## Phase 2: User Story 1 – the router (P1)

- [x] T004 [US1] Write `skills/af-factory/references/status.md` (schema 1: keys, steps, next, gates, GitHub; plan decision 1)
- [x] T005 [P] [US1] Write `skills/af-factory/references/paths.md` (kinds of work → recognition → path → skills → branch; bugs → `af-triage`)
- [x] T006 [US1] Write `skills/af-factory/SKILL.md` (run the command, classify, gates from the script and judgement gates, answer, hand over, never do the work) (FR-008..010)
- [x] T007 [US1] Write `skills/af-factory/evals/fixture.py` (states `p0b`, `p1` from the af-roadmap fixture; `p1-plan`, `p1-review`, `p1-incoming`) and `skills/af-factory/evals/evals.json` (six cases, Polish and English) (FR-014)

## Phase 3: User Story 3 – bug triage (P2)

- [x] T008 [P] [US3] Write `skills/af-triage/references/defect-spec.md` (defect grounded input, mapping onto the spec template, first task = failing regression test; change request hand-over) (FR-012, FR-013)
- [x] T009 [US3] Write `skills/af-triage/SKILL.md` (ground, reproduce or ask, classify, `fix/` vs `hotfix/`, hand over; issue only on a yes) (FR-011..013)
- [x] T010 [US3] Write `skills/af-triage/evals/evals.json` (three cases on the af-roadmap fixture state `p2`, Polish and English) (FR-014)

## Phase 4: User Story 4 – decisions, docs and generation (P3)

- [x] T011 [US4] Run `uv run generator/factory_sync.py`; commit the generated `.claude/skills/af-factory/` and `.claude/skills/af-triage/`; validate both with `skills-ref` (FR-014)
- [x] T012 [P] [US4] Write ADR-0033 and ADR-0034 (`proposed`) and their index rows in `docs/adr/README.md`; add the ADR-0034 pointer to ADR-0006 "More Information" (FR-015, plan decision 3)
- [x] T013 [P] [US4] Add FR-21 and FR-22 (`proposed`) to `docs/requirements/requirements.md` (FR-015)
- [x] T014 [US4] Update `AGENTS.md` (start every session with `af-factory`), `stacks/common/template/AGENTS.md` (the command, bugs through `af-triage`), `docs/tech.md`, `docs/structure.md`, `docs/architecture.md`, `docs/GLOSSARY.md` (FR-016)

## Phase 5: Verification

- [x] T015 Run the evals of `af-factory` and `af-triage` in fresh fixture products with sub-agents that see only the product directory; record the results in `specs/065-router-status-triage/evals-results.md` (SC-003, SC-004)
- [x] T016 Run every check in `AGENTS.md`, Init smoke (`factory_init.py --product smoke --ui none` with network, then the product's checks and `factory_status.py --offline`) and Template smoke locally (SC-006)
- [x] T017 Review with `af-code-review`; record the round in `specs/065-router-status-triage/review.md`; fix P0/P1 findings and review again
- [x] T018 Prepare the pull request with `af-pr`; push and open it only on the maintainer's yes

T017 and T018 complete with the last review round and the pull request; they are
checked in the commit before the last round, so that round covers the final HEAD.

## Dependencies

- T001 → T002 → T003; T002 → T004..T010 (the skills cite the real output).
- T004, T005 → T006 → T007; T008 → T009 → T010.
- T011 after T006 and T009; T012..T014 after T002.
- T015 after T011 and T003 (the fixture product needs the managed script);
  T016 after T014; T017 after T015 and T016; T018 after T017.
