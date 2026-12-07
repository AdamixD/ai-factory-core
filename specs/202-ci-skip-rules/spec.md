# Feature Specification: CI that skips only what a change cannot affect

**Feature Branch**: `chore/202-ci-skip-rules`

**Created**: 2026-12-06

**Status**: Draft

**Input**: Issue #202 (type Task, T-08 of core's roadmap, epic E3 #183), with #164 (T-09).
Implements the skip rules of ADR-0061, accepted by the maintainer on 2026-12-06 ("Akceptuję
wszystko", #221, PR #222; the six rules: "Tak, wszystkie sześć").

## Clarifications

### Session 2026-12-06 (maintainer, grilling of #135 and acceptance of ADR-0061)

- Q: Which CI work may a change skip? → A: The six rules of ADR-0061, all of them.
- Q: Runner? → A: GitHub-hosted runners while the repositories are public; a self-hosted runner
  only when a repository turns private (not in this change).
- Q: `CHANGELOG.md` in rule 1? → A: Only once ADR-0060 adds it and is accepted (US-12); the list
  takes it as one line. ADR-0060 was amended and accepted with it in #225 (2026-12-06), so rule 1
  lists the root `CHANGELOG.md`.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A documentation pull request in core merges without the smokes (Priority: P1)

The maintainer or an agent opens a pull request into `develop` that changes only `docs/`,
`specs/` or the root `README.md` (an ADR acceptance, a roadmap move).

**Why this priority**: most of the pull requests of the measurement; each waited 10–35 minutes
for jobs it cannot affect (ADR-0061).

**Independent Test**: `scripts/tests/test_ci_scope.py`; the next documentation-only pull request.

**Acceptance Scenarios**:

1. **Given** a pull request into `develop` touching only rule-1 paths (`docs/`, `specs/`, root `README.md`, root `CHANGELOG.md`), **When** CI runs, **Then**
   `Init smoke` and `Template smoke` pass in under a minute with a notice naming rule 1, and the
   light checks run as before.
2. **Given** a pull request limited to `skills/`, `policies/`, `speckit/` or `agents/`, **When**
   CI runs, **Then** `Init smoke` runs and `Template smoke` passes with a notice naming rule 2.
3. **Given** a change under `stacks/react/`, `stacks/common/`, `generator/`, `design/`, a
   workflow, a managed source or any path in no list, **When** CI runs, **Then** both run in full.

### User Story 2 - The push after the train and the nightly run (Priority: P1)

**Why this priority**: every merge ran the heavy jobs a second time on the same tree.

**Independent Test**: `scripts/tests/test_ci_scope.py`.

**Acceptance Scenarios**:

1. **Given** a push to `develop`, **When** CI runs, **Then** the smokes pass with a notice naming
   rule 4.
2. **Given** the nightly schedule, a release pull request into `main`, a push to `main` or
   `workflow_dispatch`, **When** CI runs, **Then** everything runs in full.

### User Story 3 - A product's documentation pull request skips the work of Web (Priority: P1)

**Why this priority**: #164: `Web` ran about 18 minutes on each documentation pull request of a
pilot product.

**Independent Test**: `scripts/tests/test_ci_scope.py`; `Init smoke` checks the react product's
workflow and its copy of the script.

**Acceptance Scenarios**:

1. **Given** a product pull request into `develop` touching only `docs/roadmap.md`, **When** the
   managed `react` workflow runs, **Then** `Web` passes in under a minute with a notice naming
   rule 3.
2. **Given** one touching `contracts/openapi.yaml`, `docs/data-model.md`, `docs/generated/`,
   `web/` or `.factory/`, **When** it runs, **Then** `Web` runs in full.
3. **Given** the push to a product's `develop` after the merge train, **When** the workflow runs,
   **Then** `Web` passes with a notice naming rule 4; it runs in full nightly, on the release pull
   request, on `main` and on `workflow_dispatch`.

### User Story 4 - An edited description re-runs the review only when its review lines change (Priority: P2)

In core and, through the managed `review.yml`, in products.

**Acceptance Scenarios**:

1. **Given** an edit that leaves the review lines as the last passed `Review record` of the head
   checked them, **When** `review.yml` runs, **Then** `Review record` passes with a notice naming
   rule 6 and `Review summary` is skipped.
2. **Given** an edit that changes them, or no passed run with the same lines, **When** it runs,
   **Then** both run as before (FR-30).

### Edge Cases

- A pull request that changes `scripts/ci/ci_scope.py`: the merge base's copy decides; the script
  is in no list, so the full CI runs.
- `CI scope` fails: the heavy jobs do not start and the failed check stops the merge train.
- Rule 6 cannot read the earlier runs (API error, fork token): the check runs.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `scripts/ci/ci_scope.py` MUST hold the path lists of rules 1–3 in one place and
  decide rules 1–4 and 6; a path in no list MUST mean the full CI.
- **FR-002**: core `ci.yml` MUST skip `Init smoke` and `Template smoke` only by rules 1, 2 and 4,
  inside the jobs, each reporting its check with a notice naming the rule; no `paths:` under `on:`.
- **FR-003**: core `ci.yml` MUST run in full nightly on `develop`, on pull requests into `main`, on
  pushes to `main` and on `workflow_dispatch`.
- **FR-004**: the managed `stacks/react/managed/ci.yml` MUST skip the work of `Web` by rules 3
  and 4 in the same way, run in full nightly, and the script MUST be managed into products.
- **FR-005**: core `review.yml` and the managed `stacks/common/managed/review.yml` MUST skip
  `Review record`'s check and `Review summary` for an edit only by rule 6.
- **FR-006**: a test MUST cover the decisions and keep the lists from drifting from what the
  generator reads.
- **FR-007**: `docs/tech.md` and `docs/structure.md` MUST describe the rules, and the product's
  `docs/tech.md` (common template, react section) the product rules.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: the script tests, generator tests and the other checks pass; this pull request
  (workflow changes) runs the full CI.
- **SC-002**: the next documentation-only pull request shows `Init smoke` and `Template smoke`
  passed with the rule-1 notice in under a minute (ADR-0061 Confirmation).

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| Maintainer | session 2026-12-06, grilling of #135, "Tak, wszystkie sześć", "Akceptuję wszystko" | the rules |
| ADR-0061, ADR-0041, ADR-0002 | `docs/adr/` | skip rules, review workflow, merge train |
| #164, #202 | issues | the product rule and the task |
| actions/runner `PipelineTemplateConverter.cs` (main, read 2026-12-06) | https://github.com/actions/runner/blob/main/src/Sdk/DTPipelines/Pipelines/ObjectTemplating/PipelineTemplateConverter.cs | an empty container image runs the job without a container |
