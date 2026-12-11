---

description: "Tasks of #593: Jira In Progress from the GitHub claim, tracker-sync on events"
---

# Tasks: Jira In Progress from the GitHub claim, tracker-sync on events

**Input**: Design documents from `specs/593-jira-claim-in-progress/`

**Prerequisites**: plan.md, spec.md, research.md (D1–D8), data-model.md, contracts/

**Tests**: requested: ADR-0109's Confirmation names the bot's tests on the fake Jira, the workflow and
relay test, the `stale-claim` tests and the router's gate test; each story writes its tests first.

**Organization**: Tasks are grouped by user story (spec.md) so each can be tested on its own.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1–US5)

## Phase 1: Setup

- [X] T001 Run the baseline checks on the branch before any change and note failures that are not this
  feature's (`python3 -m unittest discover -s scripts/tests -p 'test_*.py'`,
  `bash scripts/tests/test_create_feature_branch.sh`, `uv run generator/factory_sync.py --check`)

## Phase 2: Foundational

None: the stories touch separate files; US3's workflow and US2's extension are independent.

---

## Phase 3: User Story 1 - Claimed work is In Progress in Jira (Priority: P1) 🎯 MVP

**Goal**: the bot computes In Progress for an open, assigned, non-intake issue without an open pull
request (research D1; data-model.md, "Computed state of an open issue").

**Independent Test**: the fake Jira and fake GitHub: a claimed `ready` row → In Progress; unassigned →
To Do; open pull request → In Review; intake assignee → no change.

- [X] T002 [US1] Tests first in `scripts/tests/test_tracker_sync_projection.py`, class `Claims`: a
  `ready` and a `planned` row's issue with an assignee → In Progress; the assignee removed → the row's
  state; an open pull request (a draft too) → In Review; a claimed Bug issue → In Progress; a claimed
  `dropped` row, a `T-` row `done` and a closed issue → the Done rules; an assigned issue labelled
  `intake` named by a row → the row's state; the run after the claim needs no push (spec US1 1–6)
- [X] T003 [US1] Implement the claim in `of_issue` of `scripts/tracker_sync.py`: an assignee (not
  `intake`, data-model.md `Claim.Holds when`) or a work branch → In Progress, after the open-pull-request
  check; update the docstring of `compute` (ADR-0109)

**Checkpoint**: US1 tests pass; the existing `test_tracker_sync*` suites pass.

---

## Phase 4: User Story 2 - The claim follows the work (Priority: P1)

**Goal**: the branch-creating script claims the issue; a withdrawal removes the claim; the skills say
when a claim is kept or removed (research D2, D3).

**Independent Test**: the Bash test with a stub `gh`; the withdrawal test with its GitHub stub.

- [X] T004 [P] [US2] Tests first in `scripts/tests/test_create_feature_branch.sh`: a stub `gh` first on
  `PATH` records its arguments; existing cases expect `"CLAIMED":true` and one call
  `issue edit <N> --add-assignee @me`; a failing stub → exit 0, the branch created, the warning of
  `contracts/create-feature-branch-claim.md` and `"CLAIMED":false`; no `gh` on `PATH` → the same with
  `gh is not installed`; `--dry-run` and every refusal → no `gh` call; text output `CLAIMED: @me`
- [X] T005 [US2] Implement the claim in `speckit/extensions/ai-factory/scripts/bash/create-feature-branch.sh`
  (contract `create-feature-branch-claim.md`); update its header comment
- [X] T006 [US2] Update `speckit/extensions/ai-factory/commands/speckit.ai-factory.feature.md` (the
  claim, `CLAIMED`, the warning is reported, not retried) and bump `speckit/extensions/ai-factory/extension.yml`
  to 0.2.0
- [X] T007 [US2] Reinstall the extension with the pinned Spec Kit (`docs/tech.md`, "Work branches and
  spec directories") so `.specify/extensions/ai-factory/`, `.specify/extensions.yml` and both
  integrations' `speckit-ai-factory-feature` skills follow; run `python3 scripts/ci/check_speckit_drift.py`
- [X] T008 [P] [US2] Tests first in `scripts/tests/test_withdraw.py`: the preview names "remove the
  assignees @a of issue #N"; `--yes` removes the assignees of each closed issue after the issues are
  closed (call order); an issue already closed (record) and an issue without assignees get no
  `--remove-assignee` call; a failed removal stops with what was done
- [X] T009 [US2] Implement in `scripts/withdraw.py`: `assignees` read with the view, kept on
  `IssuePlan`, described in the preview, removed in `execute` after the issues (research D3; data-model.md
  `Claim.Ended by`); update the module docstring
- [X] T010 [P] [US2] Skills and agent: `skills/af-handoff/SKILL.md` (a pause keeps the claim; an
  abandonment removes it with `gh issue edit <N> --remove-assignee @me`), `skills/af-orchestrate/SKILL.md`
  (every work branch through the extension script, which claims; park keeps the claim; abandon removes
  it), `agents/af-worker.md` (the start of the item covers the claim of its issue),
  `skills/af-factory/references/withdrawal.md` (the assignees go after the issues), `skills/af-pr/SKILL.md` ("Approval and workers", the worker exception: the start of the item also
  covers the claim of its issue, made when its branch is created; ADR-0109)
- [X] T011 [P] [US2] `AGENTS.md` and `stacks/common/template/AGENTS.md`: starting an item with a worker
  also approves the claim of its issue (ADR-0109 refining ADR-0100); the branch-creating script claims

**Checkpoint**: US2 tests pass; `factory_sync.py --check` and the drift check pass after T007, T010.

---

## Phase 5: User Story 3 - The bot follows issue and pull-request events (Priority: P1)

**Goal**: triggers on `issues` and `pull_request`, a relay without secrets, the one writer kept
(research D4; `contracts/tracker-sync-workflow.md`).

**Independent Test**: `scripts/tests/test_tracker_sync_workflow.py`.

- [X] T012 [US3] Tests first in `scripts/tests/test_tracker_sync_workflow.py`: the triggers and types;
  no `pull_request_target`; `profile` skipped on `pull_request`; `jira`'s `if` excludes
  `pull_request` and holds the only `secrets.` and `environment:`; `concurrency` only on job `jira`; the
  relay's `if` (same repository, not Dependabot), permissions `contents: read` and `actions: write`, no
  secret, no environment, a pinned checkout of `develop` without credentials; the relay step run with a
  stub `tracker_sync.py` (`jira`, `none`) and a stub `gh`: dispatch arguments for `jira`, none for
  `none`; the mode step maps `issues` to `project`
- [X] T013 [US3] Implement in `stacks/common/managed/tracker-sync.yml` (header comment included) and
  regenerate core's copy `.github/workflows/tracker-sync.yml` with `uv run generator/factory_sync.py`

**Checkpoint**: workflow tests pass; `factory_sync.py --check` passes.

---

## Phase 6: User Story 4 - The row on `develop` before the work (Priority: P2)

**Goal**: the router's `feat/` gate reads `develop`'s roadmap (research D5).

**Independent Test**: `scripts/tests/test_factory_status.py`: a row only on the branch → gate.

- [X] T014 [US4] Tests first in `scripts/tests/test_factory_status.py`: a `feat/` branch whose issue's
  row is added only on the branch → `not-in-roadmap` naming `develop`; the row on `develop` and removed
  on the branch → no gate; no roadmap on `develop` but one on the branch → the gate; existing gate tests
  still pass
- [X] T015 [US4] Implement in `compute_gates` of `scripts/factory_status.py`: parse the roadmap at
  `context.base` (only inside the gate)
- [X] T016 [P] [US4] `skills/af-roadmap/SKILL.md`: a new `US-` or `T-` row lands on `develop` in a lean
  pull request before its work starts (the router checks `develop`, ADR-0109)

**Checkpoint**: router tests pass.

---

## Phase 7: User Story 5 - A forgotten claim is visible (Priority: P3)

**Goal**: `stale-claim` as a warning (research D6; `contracts/check-consistency-warnings.md`;
data-model.md, "Drift warning `stale-claim`").

**Independent Test**: `scripts/tests/test_check_consistency.py` rules and command line.

- [X] T017 [US5] Tests first in `scripts/tests/test_check_consistency.py`: rules on built facts (5
  working days → warning, 4 → none, a weekend not counted; a branch or an open or merged pull request →
  none; intake, Epic and an `E` row's issue → none; the latest `assigned` event of a current assignee
  counts); only warnings → exit 0 and `"warnings"` in the JSON; the text output's line; the fake `gh`
  answers branches, pulls and events, and no extra call when no issue is assigned
- [X] T018 [US5] Implement in `scripts/ci/check_consistency.py`: `Report.warnings`, the assignees in the
  listing, the reads only for candidates, the working-day count, `now` injectable; update the docstring
- [X] T019 [US5] Confirm the router's gate `consistency` and `scripts/release.py`'s refusal read
  `drift` only (a test in `scripts/tests/test_factory_status.py` with a warning only)

**Checkpoint**: consistency and router tests pass.

---

## Phase 8: Polish & Cross-Cutting

- [X] T020 [P] `docs/tech.md`: "Bot `tracker-sync`" (the state rule with the claim, the workflow's
  triggers and the relay, job-level concurrency), "Work branches and spec directories" (the claim),
  the consistency check (`stale-claim`, warnings)
- [X] T021 [P] `docs/runbooks/jira-overlay.md`: the trigger list ("After bootstrap"), the claim and the
  states, "When a ticket is Done" precedence, core's default branch `develop` (the schedule already runs
  from it), the relay and its 404 before the workflow is on `develop`, a default branch other than
  `develop`/`main`
- [X] T022 Run every check of `AGENTS.md` ("Checks") that the change touches: unit tests, generator
  tests, `factory_sync.py --check`, `check_speckit_drift.py`, `check_doc_ids.py --base origin/develop`,
  `check_sources.py`, `check_must_coverage.py --list`, `check_spec_artifacts.py`, the Bash tests
- [X] T023 `docs/roadmap.md`: US-54 → `done` through `af-roadmap`
- [X] T024 Walk `quickstart.md` and tick every task
- [X] T025 Found while checking: the bundles `speckit/bundles/{ai-factory,ai-factory-react,ai-factory-fastapi}/bundle.yml`
  pin the extension (0.2.0, each bundle's version bumped; `.specify/bundle-records.json` by the reinstall);
  the term "claim" in `docs/GLOSSARY.md`; the `not-in-roadmap` row of `skills/af-factory/references/status.md`
- [X] T026 Review round 1: `docs/architecture.md` (the triggers, the relay, the claim); AC US2/5 in
  `skills/af-orchestrate/evals/evals.json` (`park-keeps-the-claim`, `abandon-removes-the-claim`) and
  `scripts/tests/test_claim_rules.py`; the base's roadmap read with the facts (`BranchContext.base_issues`
  in `scripts/factory_status.py`); `Sequence` in `scripts/ci/check_consistency.py`
- [X] T027 Review round 2: an abandoned item keeps owning its files until the human deletes its worktree and
  brief (`skills/af-orchestrate/SKILL.md`, the overlap check of `references/brief.md`)

## Dependencies & Execution Order

- T001 first. US1 (T002–T003), US2 (T004–T011), US3 (T012–T013), US4 (T014–T016) and US5
  (T017–T019) are independent of each other; within a story the tests come first.
- T007 after T005–T006. T013's regeneration after T010 and T011 do not matter (different files), but
  `factory_sync.py --check` in T022 needs T010 and T013 done.
- Polish (T020–T024) after the stories.

## Parallel Example

```text
T004 (create-feature-branch test) ‖ T008 (withdraw test) ‖ T010 (skills) ‖ T011 (AGENTS.md)
T016 (af-roadmap) ‖ T020 (docs/tech.md) ‖ T021 (runbook)
```

## Implementation Strategy

US1 first (the MVP: the bot shows claims), then US3 (runs on events) and US2 (claims are set), which
together meet the acceptance; then US4 and US5. Commit per story.
