# Feature Specification: The merge train counts only the newest run of each check

**Feature Branch**: `fix/227-newest-check-run`

**Created**: 2026-12-07

**Status**: Draft

**Input**: Bug #227 and its comment of 2026-12-07 (core ADR-0002, ADR-0041, ADR-0064).

## Clarifications

### Session 2026-12-07

- Q: Which run of a check counts? → A: of the check runs of one commit with the same app,
  workflow file, event and name, only the newest (highest id). A job rerun (same check suite)
  or a newer event of the same kind (an edited description re-runs `review.yml`) supersedes an
  older failed or cancelled run. A check of the same name from another workflow, event or app
  is another check and still counts (finding R8-1 of spec 091's review, out of scope in spec 203); the workflow file and
  event come from the commit's workflow runs (`actions/runs?head_sha=`, one call), keyed by
  check suite. The event is in the key so that a newer `push` run whose jobs skip cannot hide a
  `pull_request` failure of the same workflow.
- Q: Which runs count at all? → A: GitHub Actions check runs of `push`, `pull_request` and
  `pull_request_target` workflow runs, on the base tip and on the head alike. A manual
  `workflow_dispatch`, a `schedule` or a `release` run on the same commit does not count.
  Branch protection is not enforced (ADR-0002), so the repository has no required-check list
  to read instead. Fail-safe: a GitHub Actions check run whose suite has no workflow run in the
  listing, and another app's check run, still count (by app and name).
- Q: The `Core sync` source rule (ADR-0064, PR #271)? → A: unchanged: `core_sync_source` still
  reads every `Core sync` check run of the head, superseded or not.
- Q: A job stuck `in_progress` inside a completed workflow run (2026-12-07)? → A: no code: the
  newest run of that check is pending, so the train waits and times out (exit 4); the runbook
  says to rerun the job.
- Q: The process module of T-11 (`scripts/ci/process_rules.py`)? → A: it holds branch and
  pull request rules, no check-run rules; the filter stays a jq expression in `merge-pr.sh`
  (bash), with its test. `jq` becomes a stated dependency of the train.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A check that failed once and later passed does not block the merge (Priority: P1)

**Why this priority**: the bug blocked merges twice (#265, #272) and needed manual workarounds
(an empty commit, deleting a workflow run).

**Independent Test**: `bash scripts/tests/test_checks_state.sh` passes; with the filter, the
real check runs of #225's head f23e71b show no failure.

**Acceptance Scenarios**:

1. **Given** a head whose `Review record` failed and a newer run of the same workflow and event passed, **When** the train reads the head, **Then** the head is green.
2. **Given** a failed job that was rerun and passed, **When** the train reads the commit, **Then** the check is green.
3. **Given** a failed check run of a manual `workflow_dispatch` run on the base tip, **When** the train reads the base, **Then** the base is green if its `push` checks are.
4. **Given** a failed check from another workflow or app with the same name as a green one, **When** the train reads the commit, **Then** the failure counts.
5. **Given** a newer run of a check that failed after an older one passed, **When** the train reads the commit, **Then** the failure counts.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: of the check runs of one commit with the same app, workflow file, event and name, the merge train counts only the newest (highest id).
- **FR-002**: the merge train counts a GitHub Actions check run only when its workflow run came from a `push`, `pull_request` or `pull_request_target` event; a GitHub Actions check run with no listed workflow run and another app's check run count by app and name.
- **FR-003**: the `Core sync` source rule (ADR-0064) is unchanged.
- **FR-004**: the runbook names what counts as green and how to clear a job stuck `in_progress`.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: `scripts/tests/test_checks_state.sh` passes all cases, including a superseded failure, a rerun job, a dispatch, schedule and release run, and same-name checks of another workflow, event or app.
- **SC-002**: `scripts/tests/test_merge_pr_body.sh`, `test_merge_pr_core_sync.sh` and `test_merge_pr_hotfix.sh` pass.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| Issue #227 | body (#225, run 47622188314 then 47622526824) and comment of 2026-12-07 (run 47766125624 on develop 4e250c0) | the two cases and the expected rule |
| GitHub REST API | [check runs for a Git reference](https://docs.github.com/en/rest/checks/runs#list-check-runs-for-a-git-reference), [workflow runs](https://docs.github.com/en/rest/actions/workflow-runs#list-workflow-runs-for-a-repository) (`head_sha`, `check_suite_id`, `event`, `path`), checked 2026-12-07 | the join of check runs to workflow runs |
| Review of spec 091 | `specs/091-review-gate-and-comment/review.md`, R8-1 (spec 203 lists it as out of scope) | same-name checks of another workflow |
