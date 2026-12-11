---

description: "Tasks of spec 547: the product dashboard snapshot on GitHub Pages"
---

# Tasks: The product dashboard snapshot on GitHub Pages

**Input**: Design documents from `specs/547-product-dashboard-pages/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

**Tests**: requested by the spec (SC-002 to SC-005 are "checked by a test"): each story has its tests.

**Organization**: by user story; US1 and US2 share the workflow file, so they run in order.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can run in parallel (different files, no dependencies)
- **[Story]**: US1–US4 of spec.md

## Phase 1: Setup

- [X] T001 Read core's `.github/workflows/dashboard.yml` (jobs `snapshot`, `pages`, the pinned action SHAs), `stacks/common/managed/tracker-sync.yml` (managed header) and `scripts/tests/test_core_sync_job.py` (`job`, `steps`, `run_block`) as the patterns for `stacks/common/managed/dashboard.yml` and `scripts/tests/test_dashboard_workflow.py`

---

## Phase 2: Foundational

- [X] T002 Add `- {from: stacks/common/managed/dashboard.yml, to: .github/workflows/dashboard.yml}` after the `tracker-sync.yml` line of `stacks/common/stack.yaml` (contracts/dashboard-workflow.md; research R1)

---

## Phase 3: User Story 1 – A public product publishes its dashboard on Pages (P1) 🎯 MVP

**Goal**: the managed workflow builds the site (bundle + `dashboard.json`) and publishes it from `develop`.

**Independent Test**: `python3 -m unittest scripts/tests/test_dashboard_workflow.py` – the triggers, jobs, permissions and the site assembly; the decision gives `publish=true` for a push to `develop` of a public repository with the bundle and Pages from GitHub Actions.

- [X] T003 [US1] Write `stacks/common/managed/dashboard.yml`: the managed header, `name: dashboard`, the triggers and top-level `permissions` of contracts/dashboard-workflow.md "Triggers"; job `snapshot` (`Dashboard snapshot`: permissions incl. `pages: read`, concurrency, output `publish`, steps checkout → `Assemble the site` (research R2: bundle first, document last) → `Decide the publication` (id `decide`, data-model.md "Publication decision", every notice of the contract, exits 0) → artefact `dashboard-snapshot` → Pages artefact `if: steps.decide.outputs.publish == 'true'`); job `pages` (`Dashboard on Pages`: `needs`, the `if:` of the contract, permissions, concurrency, environment, configure → deploy → `Name the setup step` `if: failure()` with the error of research R6), actions pinned at core's SHAs
- [X] T004 [US1] Write `scripts/tests/test_dashboard_workflow.py`: the triggers (no `pull_request_target`, `workflow_run`, `paths`), least permissions (top level `contents: read`; only `pages` writes), the job names, no Node (`setup-node`, `npm` absent), the same action SHAs as core's `dashboard.yml`, the checkout of `develop` except on a pull request, the managed `stack.yaml` line
- [X] T005 [US1] In `scripts/tests/test_dashboard_workflow.py`, run `Assemble the site` in a temporary product tree with a stub `python3 scripts/factory_dashboard.py` and a fake bundle: the site holds every bundle file unchanged and the run's own `dashboard.json` (also when the bundle holds one)
- [X] T006 [US1] In `scripts/tests/test_dashboard_workflow.py`, run `Decide the publication` with a stub `gh` answering `{"build_type":"workflow"}`: push and dispatch on `refs/heads/develop` → `publish=true`, no notice
- [X] T007 [US1] In `scripts/tests/test_dashboard_workflow.py`, derive the required checks with `setup_rulesets.derive` on a directory holding the managed workflow (skipped without PyYAML): `Dashboard snapshot` and `Dashboard on Pages` for `develop` and `main`, no refusal (research R10)

**Checkpoint**: the workflow publishes in the happy path.

---

## Phase 4: User Story 2 – A private product never publishes (P1)

**Goal**: no Pages artefact and no Pages job from a private repository, a pull request, `main` or another branch.

**Independent Test**: the decision cases and the `if:` conditions of the Pages artefact and job.

- [X] T008 [US2] In `scripts/tests/test_dashboard_workflow.py`, decision cases (data-model.md "Publication decision"): `PRIVATE=true` → `false` with the private notice and no `gh` call; `pull_request` → `false`, no notice, no call; `refs/heads/main` and another branch → `false` with the branch notice; assert the Pages artefact's and the Pages job's `if:` (contracts/dashboard-workflow.md)

---

## Phase 5: User Story 3 – The setup list carries the Pages setting (P1)

**Goal**: the step `pages` with its states and reasons (data-model.md "Setup step `pages`").

**Independent Test**: `python3 -m unittest scripts/tests/test_factory_status.py` – the eight scenarios of spec US3.

- [X] T009 [US3] In `scripts/factory_status.py`: the tuple `("pages", "agent", <check of contracts/setup-step-pages.md>, "docs/runbooks/product-sync.md#the-dashboard-on-pages")` after `rulesets` in `SETUP_STEPS`; in `local_decision` the `n/a` without `.github/workflows/dashboard.yml` (research R8); `visibility` in the `repo view` call and in `local`; `pages_fact` (research R7: visibility, the Pages site, the environment, the branch policies with `fnmatch`) registered in `readers`; the module docstring and the `SETUP_STEPS` comment name the step
- [X] T010 [US3] In `scripts/tests/test_factory_status.py`: the gh stub's `setup_key` answers `pages`, `pages-env`, `pages-policies`; `product_answers`/`core_answers` carry `visibility: PUBLIC` and a set-up Pages; the list order test gains `pages` after `rulesets` and the count 8; one test per scenario of spec US3 (off, branch, environment without `develop`, done ×4 variants, no workflow, marked, unknown, private, internal, core done), and the call log (at most three `pages*` calls, none for `n/a`)
- [X] T011 [P] [US3] Add the `pages` row to the step table of `skills/af-setup/references/steps.md` (contracts/setup-step-pages.md "The wizard": actor agent, the `POST`/`PUT` command, the environment fix, the yes of ADR-0100, the check) and run `uv run generator/factory_sync.py` for the generated copies
- [X] T012 [US3] Check `skills/af-setup/evals/fixture.py` and `evals.json` against the new step (a fixture product without the workflow reads `n/a`); answer the new calls in its stub only if a fixture needs them

**Checkpoint**: the router and the wizard see the step.

---

## Phase 6: User Story 4 – A product without a bundle or without Pages stays green (P2)

**Goal**: every "no" is a notice and the step exits 0.

**Independent Test**: the decision cases below all exit 0 with `publish=false` and their notice.

- [X] T013 [US4] In `scripts/tests/test_dashboard_workflow.py`: no `.factory/dashboard/index.html` → the bundle notice, `false`, no `gh` call; `gh` answering HTTP 404 → "Pages is off" notice; `{"build_type":"legacy"}` → the branch notice; HTTP 502 → "could not be read" with the cause; each exits 0; and the Pages job's failure step names the setup step `pages` and `develop` in `github-pages`

---

## Phase 7: Polish & cross-cutting

- [X] T014 [P] Add the section "The dashboard on Pages" to `docs/runbooks/product-sync.md` (spec FR-013: what the workflow does, the setting and its command, private repositories, the notices, the red environment case, re-running `setup_rulesets.py`)
- [X] T015 [P] Name the product snapshot workflow in `docs/tech.md` (the dashboard section) and the managed workflow in `docs/structure.md` (local lines only)
- [X] T016 Add roadmap row T-86 (E7, FR-33, `done`, what was built) to `docs/roadmap.md` through `af-roadmap`
- [X] T018 Name the step in `skills/af-setup/SKILL.md` and `skills/af-factory/references/status.md` (the list's order, the `pages` rules, the call bound) and regenerate `dashboard/src/test/dashboard.fixture.json` with `DASHBOARD_FIXTURE_UPDATE=1` (the contract script's document holds the setup list; the application does not show it) – added at review round 1 (R1-3)
- [X] T017 Run the checks of quickstart.md and AGENTS.md "Checks" that the change touches: unit tests, the rulesets test with PyYAML, `factory_sync.py --check`, generator tests, `check_doc_ids.py --base origin/develop`, `check_sources.py`, `check_spec_artifacts.py`, the `factory init` smoke (quickstart step 4) and the site in it (step 5)

---

## Dependencies & Execution Order

- T001 → T002 → T003 → T004–T008, T013 (one test file, in order).
- T009 → T010; T011 and T012 after T009 (they read the step's final wording).
- US3 (T009–T012) is independent of US1/US2/US4 (other files) and may run beside them.
- T014–T016 after the code (they describe it); T017 last.

## Parallel Example

```text
T003–T008 (workflow + its tests)   |   T009–T012 (setup step + its tests)
T014 (runbook)                      |   T015 (tech, structure)
```

## Implementation Strategy

MVP: US1 (the workflow publishes). Then US2 and US4 (the guards, same files), US3 (the setup step),
the docs and the roadmap row; T017 before review round 1.
