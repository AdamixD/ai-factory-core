---

description: "Tasks for GitHub rulesets on main and develop (#467)"
---

# Tasks: GitHub rulesets on `main` and `develop`

**Input**: Design documents from `specs/467-rulesets/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/cli.md, quickstart.md

**Tests**: requested – ADR-0089 Confirmation and the issue's acceptance require tests on recorded API answers.

**Organization**: by user story; US1–US3 share the script and land together, US4 adds `--disable`, US5 the
setup list.

## Format: `[ID] [P?] [Story] Description`

## Phase 1: Setup

- [X] T001 Create `scripts/setup_rulesets.py` with the module docstring (ADR-0089, contracts/cli.md), argument
  parsing (`--repo`, `--dry-run`, `--disable [develop|main]`), the guarded `import yaml` that prints the `uv`
  command and exits 2 (research R4), and an injectable `gh` runner returning (code, stdout, stderr)
- [X] T002 Create `scripts/tests/test_setup_rulesets.py` with `skipUnless(yaml)`, a recorded-answers fake `gh`
  (maps `(method, path)` to an answer or an error line `gh: <message> (HTTP <code>)`, records every call with its
  body) and a helper that writes workflow files into a temporary directory

## Phase 2: Foundational

- [X] T003 In `scripts/setup_rulesets.py` build the desired ruleset per branch exactly as `data-model.md`
  Ruleset (`name`, `target`, `enforcement`, `bypass_actors`, `conditions.ref_name`, the four rules with their
  parameters; required checks as data-model.md Required check), sorted and deterministic

## Phase 3: User Story 1 – one command protects both branches (P1) 🎯 MVP

**Goal**: create or update both rulesets idempotently; dry run only reads.

**Independent Test**: recorded answers without rulesets → two POSTs with the data-model bodies; with them → no write.

- [X] T004 [US1] Tests in `scripts/tests/test_setup_rulesets.py`: create both (bodies equal data-model.md
  Ruleset for `develop` and `main`: strict only on `develop`, merge methods `[squash]` vs `[merge, squash]`, no
  bypass, no `creation` rule, `do_not_enforce_on_create`); unchanged on a re-run with GitHub's extra fields;
  update in place (PUT to the found id) when a check or a rule differs, naming what changed; dry run makes GET
  calls only; another active ruleset covering a branch is named and left alone; no derived check for a branch → no `required_status_checks` rule in its body; `--repo` default from
  `gh repo view`
- [X] T005 [US1] Implement in `scripts/setup_rulesets.py`: list the repository's rulesets
  (`includes_parents=true`, ours by name and `source_type: Repository`), read the found one by id, compare the written fields (research R1), plan
  create/update/unchanged, print the plan (contracts/cli.md Output), and send POST/PUT through `gh api --input -`
  unless `--dry-run`

## Phase 4: User Story 2 – required checks always report (P1)

**Goal**: derive the checks per branch from the workflows; refuse what cannot be required safely.

**Independent Test**: fixtures in a temporary directory give the expected names and refusals.

- [X] T006 [US2] Tests in `scripts/tests/test_setup_rulesets.py`: `on:` as string, list and mapping; branch
  filters (`develop` only, patterns, `!` negation, `branches-ignore`); `types` without `synchronize` → not
  required and noted; `paths:`/`paths-ignore:` → exit 2 naming the workflow and no API write; job name or id;
  fixed matrix → `<name> (<v>)` per combination (several keys in order); matrix `include`/expression, `${{` in
  `name:`, `uses:` → exit 2 naming the job; duplicate names once; invalid YAML → exit 2; workflows without
  `pull_request` ignored; and core's own `.github/workflows/` derives the 25 names seen on pull request #563
- [X] T007 [US2] Implement the derivation in `scripts/setup_rulesets.py` (research R2: trigger reading, the
  branch-pattern match, matrix expansion, refusals collected before any API call)

## Phase 5: User Story 3 – a plan without rulesets (P1)

**Goal**: exit 0 with the convention line on the plan refusal; other refusals exit 1.

**Independent Test**: recorded 403 "Upgrade to GitHub Pro…" → exit 0, no write.

- [X] T008 [US3] Tests in `scripts/tests/test_setup_rulesets.py`: 403 upgrade message → 0 and the line naming
  ADR-0002; 404 on a private repository → 0; 404 on a public one, 403 on POST (no admin), 502 → 1 with GitHub's
  answer; `gh` missing → 1
- [X] T009 [US3] Implement the refusal reading in `scripts/setup_rulesets.py` (research R3)

## Phase 6: User Story 4 – emergency disable (P2)

**Goal**: `--disable` sets enforcement disabled; a plain run sets it active.

**Independent Test**: recorded answers with both active → one PUT with `enforcement: disabled` for `develop` only.

- [X] T010 [US4] Tests in `scripts/tests/test_setup_rulesets.py`: `--disable develop` changes only that
  ruleset's `enforcement` (the PUT carries only `enforcement`; GitHub keeps the rest); `--disable` both; already disabled → unchanged;
  missing ruleset → 1; a plain run on a disabled ruleset → update to active
- [X] T011 [US4] Implement `--disable` in `scripts/setup_rulesets.py` (data-model.md State transitions)
- [X] T012 [P] [US4] `docs/runbooks/merge-train.md`: section `Rulesets` – what the two rulesets hold, the apply
  command and when to re-run it (a workflow adds or removes a job), the check, and the emergency step (issue with
  reason and start, `--disable`, the one action, re-run, close the issue with the end); no bypass actor
- [X] T013 [P] [US4] `stacks/common/template/docs/runbooks/bootstrap.md`: in step 6 the rulesets sub-step (after
  the bootstrap push; the `uv` command; a plan without rulesets → convention; core
  `docs/runbooks/merge-train.md#rulesets`), and the emergency step; no renumbering

## Phase 7: User Story 5 – the setup list asks for the rulesets (P2)

**Goal**: `rulesets` leaves `PENDING`; runbook points at the Rulesets section.

**Independent Test**: no covering ruleset → `todo` with the new runbook; 403 → `n/a`.

- [X] T014 [US5] `scripts/factory_status.py`: remove `rulesets` from `PENDING`, runbook
  `docs/runbooks/merge-train.md#rulesets`; update the comment above `SETUP_STEPS`
- [X] T015 [US5] `scripts/tests/test_factory_status.py`: expectations for `todo` without a covering ruleset, the
  runbook, and the T-67 pending test

## Phase 8: Polish & Cross-Cutting

- [X] T016 `stacks/common/stack.yaml`: managed entry `scripts/setup_rulesets.py`
- [X] T017 [P] `.github/workflows/ci.yml`: a step in job `Generated files` running
  `scripts/tests/test_setup_rulesets.py` through `uv` with PyYAML
- [X] T018 [P] `docs/tech.md`: the rulesets row in the branch protection layers, the Convention row and intro
  sentence, the setup list line about T-67; `docs/structure.md`: the script
- [X] T019 [P] `docs/roadmap.md`: T-67 `done` with #467 (the merge plus the maintainer's documented apply step
  meet the acceptance)
- [X] T020 Run the checks of `AGENTS.md` that the change touches (unit tests, `factory_sync --check`, doc IDs,
  sources, MUST coverage list, template smoke for `stacks/`, commits, spec artefacts) and the quickstart dry run
  against core (read only)

- [X] T021 Review round 1 follow-ups: `skills/af-factory/references/status.md` and the `rulesets` lines of
  `skills/af-setup/SKILL.md` and `skills/af-setup/references/steps.md` (then `uv run generator/factory_sync.py`),
  `docs/architecture.md` Risks row, the `AGENTS.md` line of the new tests, and the regenerated
  `dashboard/src/test/dashboard.fixture.json`

## Dependencies & Execution Order

- T001–T003 before every story; US1 (T004–T005), US2 (T006–T007) and US3 (T008–T009) share the script and
  are done in order; US4 after US1; US5 independent of the script; T016–T019 any time; T020 last.

### Parallel Opportunities

- T012, T013 (two runbooks) in parallel; T014–T015 in parallel with the script work; T017–T019 in parallel.

## Implementation Strategy

MVP: T001–T009 (the script with create/update, derivation and the plan refusal). Then the emergency and
runbooks, the setup list, docs and checks, all in this one pull request.
