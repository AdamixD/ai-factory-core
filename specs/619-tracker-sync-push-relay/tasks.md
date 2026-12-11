---

description: "Task list for #619: a tracker-sync push run only relays"
---

# Tasks: A tracker-sync push run only relays (#619)

**Input**: Design documents from `specs/619-tracker-sync-push-relay/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

**Tests**: requested by the spec (each user story's Independent Test; ADR-0109's Confirmation names the workflow
tests): the structural and shell tests of the workflow and the reader's tests.

**Organization**: by user story; US1 and US2 change the same workflow file, so they run in sequence.

## Format: `[ID] [P?] [Story] Description`

## Phase 1: Setup

- [ ] T001 Confirm the baseline: `python3 -m unittest scripts/tests/test_tracker_sync_workflow.py scripts/tests/test_tracker_read.py` and `uv run generator/factory_sync.py --check` pass on the branch before any change

## Phase 2: Foundational

- [ ] T002 Write ADR-0110 (status `proposed`, refines ADR-0078 and ADR-0109; research D1, D6) with the `af-adr` skill in `docs/adr/ADR-0110-<slug>.md` and its index row at the end of the table in `docs/adr/README.md`

## Phase 3: User Story 1 – The merge train goes on after a merge that closes an issue (P1) 🎯 MVP

**Goal**: a push run holds only job `relay`, which never joins the group `tracker-sync` (FR-001, FR-002, FR-006).

**Independent Test**: the workflow test shows no job of a push run in the group or with the token; the relay,
run with a stub `gh`, dispatches mode `project` on the pushed branch.

- [ ] T003 [US1] Tests first in `scripts/tests/test_tracker_sync_workflow.py`: `profile` and `jira` skip `push` and `pull_request` (their `if:`), the mode step fails on `push` (`unexpected event push`), `relay`'s `if:` admits `push` and a repository pull request (not a fork's, not Dependabot's), its checkout ref and its `TARGET` env select `develop` for a pull request and the pushed commit / branch for a push (contracts/tracker-sync-workflow.md), `relay(tracker, target=…)` dispatches `--ref <target>` and prints `… on <target>`; run them and see them fail
- [ ] T004 [US1] Change `stacks/common/managed/tracker-sync.yml`: header comment (push relays, research D1–D3), `profile` and `jira` `if:` exclude `push` and `pull_request`, the mode `case` drops `push`, `relay` runs on `push` too, checks out `github.sha` for a push and `develop` for a pull request, and passes `TARGET` through `env`; the comment over job `jira`'s `concurrency` names #619
- [ ] T005 [US1] Regenerate core's copy `.github/workflows/tracker-sync.yml` with `uv run generator/factory_sync.py` (never by hand, ADR-0098) and run T003's tests green

## Phase 4: User Story 2 – Jira still follows every push, one writer at a time (P1)

**Goal**: the dispatch is retried (FR-005); job `jira` stays the one writer (FR-003, FR-004).

**Independent Test**: with a stub `gh` that fails n times and a stub `sleep`, the relay passes after one failure,
fails after three, and pauses 10 s between attempts; the group invariants hold.

- [ ] T006 [US2] Tests first in `scripts/tests/test_tracker_sync_workflow.py`: the stub `gh` fails its first n calls; n=1 → exit 0, two calls, one `sleep 10`, a `::warning`; n=3 → exit 1, three calls, two `sleep 10`, an `::error`; keep the invariants (one `concurrency:` in job `jira` with `cancel-in-progress: false`, one `secrets.`, one `environment:`, writes only `issues` and `actions`, no `pull_request_target`); update `test_mode_per_event` (`push` → exit 1)
- [ ] T007 [US2] Add the retry loop to the relay's dispatch step in `stacks/common/managed/tracker-sync.yml` (research D4), regenerate `.github/workflows/tracker-sync.yml` with `uv run generator/factory_sync.py`, run T006's tests green

## Phase 5: User Story 3 – The router reads the alarms of the latest bot run (P2)

**Goal**: `read_report` reads the newest completed, not cancelled bot run (FR-007; contracts/tracker-read-report.md;
data-model.md "Rule for the reader").

**Independent Test**: with the fake `gh`, relay and cancelled runs newer than a `schedule` run with a report:
`report` reads the `schedule` run; none qualifying → unknown with the new reason.

- [ ] T008 [P] [US3] Tests first in `scripts/tests/test_tracker_read.py`: the fake `gh` honours `--limit` and `--status completed` instead of answering one run; a test with a `push` run, a `pull_request` run and a cancelled `issues` run newer than a `schedule` run reads the `schedule` run's report; a failed `workflow_dispatch` run with an alarm is read; only relay or cancelled runs → alarms unknown, reason names "of the bot"; `test_unknown_is_never_none` keeps passing
- [ ] T009 [US3] Change `read_report` in `scripts/tracker_read.py`: list `--limit 20`, keep events `issues`, `schedule`, `workflow_dispatch` with conclusion not `cancelled` (constants `BOT_EVENTS`, `REPORT_RUNS`), the new reason; docstrings name #619; run T008's tests green

## Phase 6: Polish & Cross-Cutting

- [ ] T010 [P] Update `docs/tech.md` "Bot `tracker-sync`" (heading cites ADR-0110 and spec 619; the **Workflow** bullet: push → job `Relay` on the pushed branch, `Profile` and `Jira` not on `push` or `pull_request`, retries; the reader's run rule) and the line on `tracker_read.py report` if it names the latest run
- [ ] T011 [P] Update `docs/architecture.md` (Jira overlay: a push reaches the bot through job `Relay` too; ADR-0110) and `docs/runbooks/jira-overlay.md` ("After bootstrap": the push relays; the retries; the `gh run list` lines that pick the dispatched run add `--event workflow_dispatch`)
- [ ] T012 Run the checks of `AGENTS.md`: full `scripts/tests`, `generator/tests`, `factory_sync --check`, `check_doc_ids.py --base origin/develop`, `check_sources.py`, `check_spec_artifacts.py`, `check_must_coverage.py --list`, `check_consistency.py` (roadmap), and the React init smoke (common layer); FR-008: `git diff origin/develop -- scripts/merge-pr.sh` is empty, and `bash scripts/tests/test_checks_state.sh` and `NoJiraInCiOrTheMergeTrain` pass unchanged
- [ ] T013 Review with `af-code-review` and record the round in `specs/619-tracker-sync-push-relay/review.md`; the execution record; the PR body and the handoff in the shared notes folder

## Dependencies & Execution Order

- T001 → T002 → US1 (T003 → T004 → T005) → US2 (T006 → T007) → polish (T010, T011 → T012 → T013).
- US3 (T008 → T009) touches only `scripts/tracker_read.py` and its test: it can run beside US1 and US2.
- US1 and US2 share the workflow file and its test file, so they are sequential.

## Parallel Example

```text
T008 [US3] (tracker_read tests)  ‖  T003 [US1] (workflow tests)
T010 (docs/tech.md)  ‖  T011 (architecture, runbook)
```

## Implementation Strategy

MVP is US1 (the train's stop is gone). US2 makes the projection robust and keeps the one writer; US3 keeps the
router's Jira state readable. All three land in one pull request (one Bug).
