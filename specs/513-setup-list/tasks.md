---
description: "Tasks of US-48, the setup list in the repository state"
---

# Tasks: The setup list in the repository state (#513)

**Input**: `specs/513-setup-list/` (spec.md, plan.md, research.md, data-model.md, contracts/setup-section.md,
quickstart.md)

**Tests**: requested (issue acceptance: tests of `factory_status.py` cover each state and the gate; the
coordinator asked for a test of the `next` entry with and without `af-setup`).

**Organization**: by user story; one script carries the behaviour, so most tasks touch
`scripts/factory_status.py` and `scripts/tests/test_factory_status.py` in order (few [P]).

## Phase 1: Setup

- [x] T001 Extend the `gh` stub in `scripts/tests/test_factory_status.py` (`gh_stub`, `Base`) with a `setup`
  argument that answers the setup calls of research R2: `repo view`, `api graphql` (issue types), `api` for
  `contents/.github/sync-products.json`, `actions/policies` and a policy, `rulesets` and a ruleset,
  `environments/jira/deployment-branch-policies`, `variable list`, `secret list` (repo and `--env jira`),
  `run list --workflow product-sync.yml` and `run view --json jobs`; an entry may be an HTTP error; without
  `setup` every such call exits 2 as today (unknown). Add helpers that write a core lock
  (`.factory/factory.lock` with `core.repository`) and a workflow with a `pull_request_target` trigger.

## Phase 2: Foundational

- [x] T002 In `scripts/factory_status.py`: `SCHEMA = 3`; constants `SETUP_STEPS` (order, actor, check, runbook
  per kind; research R6), `PENDING` (`rulesets` → T-67 (#467), `vscode` → T-66 (#466)), `ISSUE_TYPES`,
  `SETUP_SKILLS` (research R7); profile reading of `agents` (absent = both, research R4), `external-tracker` and
  the block `setup-not-applicable` (research R5) into `profile.setup_not_applicable` (data-model.md "Setup
  marking"); update the module docstring and `--json` help to schema 3.
- [x] T003 In `scripts/factory_status.py`: `read_setup_facts(gh)` called from `read_github` after GitHub
  answered, stored on `GitHubFacts.setup` (not printed; research R1); each fact is a value or an error reason;
  secret and variable values are never read (names only).

## Phase 3: User Story 1 – see which setup steps are open (P1) 🎯 MVP

**Goal**: the `setup` section with every step's state.
**Independent test**: state of a core and a product with stubbed GitHub answers.

- [x] T004 [US1] Tests in `scripts/tests/test_factory_status.py` (class `SetupList`): per step `done`, `todo`,
  `n/a` and unknown (data-model.md "Setup step" `state` and `reason`, the precedence rules): issue-types (four,
  one missing, error); sync-list (core n/a, listed, not listed, no lock, error); sync-app (core names present or
  missing; product job success, job failure, no run with the job, error); actions-policy (no trigger n/a,
  allowing policy, policy without the event, no policy, error); rulesets (covering ruleset done, 403 n/a, none
  while pending n/a with T-67, none with `PENDING` emptied → todo); jira (overlay off n/a, complete, no
  Environment, token missing, error); vscode (no copilot n/a, copilot pending n/a with T-66); offline: GitHub
  steps `null` with "GitHub was not read: offline"; order and fields of contracts/setup-section.md; the number of `gh` calls of a product and of core stays within SC-003 (count the stub's
  calls); `collect(github=…)` with a reader that returns `GitHubFacts` carrying `setup` gives the same section
  (FR-011, the dashboard's cache).
- [x] T005 [US1] Implement `compute_setup(state)` in `scripts/factory_status.py` (data-model.md "Setup step":
  `id`, `state`, `actor`, `check`, `runbook`, `reason`; precedence 1–5) and add `setup` to `collect()`; the
  workflow-trigger reading of research R2 and the ruleset coverage rule.

## Phase 4: User Story 2 – new work stays closed (P1)

**Goal**: gate `setup-incomplete`.
**Independent test**: one `todo` step closes the gate; all done or `n/a` or unknown leaves it open.

- [x] T006 [US2] Tests in `scripts/tests/test_factory_status.py`: gate closed with one `todo` (reason: count,
  first step, actor, runbook – data-model.md "Gate `setup-incomplete`"), open when every step is `done`/`n/a`,
  open with only unknown steps.
- [x] T007 [US2] Add the gate to `compute_gates` in `scripts/factory_status.py`.

## Phase 5: User Story 3 – the next step resumes the setup (P2)

**Goal**: the `next` entry after the alarms on `develop`/`main`.
**Independent test**: with and without `skills/af-setup/SKILL.md`.

- [x] T008 [US3] Tests in `scripts/tests/test_factory_status.py`: on `develop` with a `todo` step the first
  entry after the alarms is the first `todo` step's runbook; with `skills/af-setup/SKILL.md` (and with
  `.claude/skills/af-setup/SKILL.md` only) it is `af-setup` naming the step; after a leading alarm (red
  `develop`) the entry is second; a work branch keeps its own `next`; a product in step `bootstrap` keeps the
  bootstrap runbook and still has `setup`.
- [x] T009 [US3] Implement the entry (`setup_step(state)`) and insert it in `collect()` after
  `leading_alarms` only for step `no-feature` on a protected branch, in `scripts/factory_status.py`.

## Phase 6: User Story 4 – mark a step not applicable (P2)

**Goal**: the profile marking.
**Independent test**: a marked step is `n/a` whatever GitHub answers; an unknown id is reported.

- [x] T010 [US4] Tests in `scripts/tests/test_factory_status.py`: `setup-not-applicable` with `rulesets` (quoted and
  unquoted reason, a trailing comment) → `n/a` "marked n/a: <reason>" online and offline; an unknown id →
  `profile.setup_not_applicable` holds it, no step changes, the brief names it; an empty or missing key → `{}`.
- [x] T011 [US4] Wire the marking into `compute_setup` (precedence 1) and the unknown-id line of `brief()`/`text()`
  in `scripts/factory_status.py`.

## Phase 7: User Story 5 – greeting and dashboard (P3)

**Goal**: the brief line, schema 3 in the dashboard and CI.
**Independent test**: brief output; dashboard typecheck, tests and contract check.

- [x] T012 [US5] Tests in `scripts/tests/test_factory_status.py`: the brief line with two `todo` steps (research
  R8), `Setup: unknown (…)` online with no `todo`, nothing offline or when all are `done`/`n/a`; its place after
  `Decisions:` and before the gates; schema 3 in `--json`. Update existing assertions of `schema == 2`.
- [x] T013 [US5] Implement the brief line and the setup line of `text()` in `scripts/factory_status.py`.
- [x] T014 [P] [US5] `dashboard/dashboard.schema.json`: `status.schema` const 3, `setup` in `status.required`;
  `dashboard/src/domain/dashboard.ts`: `Status.schema: 3` (no `setup` type: `Status` lists only the fields the
  dashboard reads); the
  status of `dashboard/src/test/dashboard.fixture.json` gets schema 3 and a `setup` list; update the schema's
  description text.
- [x] T015 [P] [US5] `.github/workflows/ci.yml` Init smoke step "The product reports its state for the router":
  assert schema 3 and the offline `setup` of a fresh product (seven ids in order; `actions-policy` `n/a` or
  `null` per the template's workflows; GitHub steps `null`; `jira` `n/a`; `vscode` `n/a`).

## Phase 8: Polish & cross-cutting

- [x] T016 [P] `skills/af-factory/references/status.md`: schema 3, the key `setup` (contract), the profile key
  `setup_not_applicable`, the gate row `setup-incomplete`, the `next` rule and the brief line; then
  `uv run generator/factory_sync.py` for the generated copies.
- [x] T017 [P] `docs/tech.md` (the factory status section: schema 3, setup list, the profile key
  `setup-not-applicable`), `docs/roadmap.md` row US-48 → `done` with a short note, `docs/GLOSSARY.md` (append
  "setup list" only if missing).
- [ ] T018 Run the checks of `AGENTS.md` that this change touches: unit tests (scripts, generator),
  `factory_sync.py --check`, `check_doc_ids.py --base origin/develop`, `check_sources.py`,
  `check_spec_artifacts.py`, the dashboard lint/typecheck/test/build, the init smoke locally, and the quickstart
  (core online: no `todo`, no gate).

## Dependencies & Execution Order

- T001 → T002 → T003 → US1 (T004–T005) → US2 (T006–T007) → US3 (T008–T009) → US4 (T010–T011) → US5 (T012–T013).
- T014 and T015 need only T002's schema decision and the contract; they run in parallel with US2–US4.
- T016, T017 after the behaviour is final; T018 last.

## Parallel Example

```text
After T005: T014 (dashboard) and T015 (CI) and T016 (status.md) in parallel with T006…T013 (one script).
```

## Implementation Strategy

MVP = US1 + US2 (the list and the gate). US3–US5 follow in the same pull request; the change ships whole with
`v0.4.0`.
