# Feature Specification: The bootstrap runbook expects delayed workflows (#394)

**Feature Branch**: `fix/394-bootstrap-delayed-workflows`

**Created**: 2026-12-09

**Status**: Draft

**Input**: Bug #394 from the pilots. In the new product repository of report-service run2 no
`push`, `pull_request` or `pull_request_target` workflow started for 2 h 09 min after creation
(created 05:29:02Z on 2026-12-09, first event-triggered run 07:38:06Z on a sync pull request);
only `workflow_dispatch` ran. formula-maker behaved the same (first runs about 8.5 h after
creation). The Actions events policy, webhooks, rulesets, Actions settings and workflow
registration were ruled out. The repository took over the name of a repository renamed away the
same morning (run1), which may also play a part. The runbook lives in the template
(`stacks/common/template/docs/runbooks/bootstrap.md`), so it cannot take the lean path (as spec
327, which wrote its step 7 for #320). Defect of FR-01 (`factory init` creates a product
repository that the maintainer bootstraps with the runbook) and of spec 327 (the bootstrap of a
new product works without coordinator knowledge).

## Clarifications

### Session 2026-12-09 (triage; the coordinating session asked for a documentation check as the test)

- Q: Is this a defect or a requirements change? → A: Defect of the runbook: a maintainer
  following it chases the Actions policy for hours, which spec 327 was meant to prevent. The
  delay itself is GitHub's and cannot be fixed in core.
- Q: What does the runbook say? → A: Step 7: event-triggered workflows may start only hours
  after creation, with both observations. The dispatched runs of step 7 cover `develop`
  meanwhile. A pull request opened meanwhile may get no checks, so the train stops at "no
  checks" (exit 4) and is run again once runs appear. The ruled-out causes are named, so nobody
  changes them. Two `gh run list` commands show whether runs start. Step 2: do not reuse the name
  of a repository renamed away the same day; choose another name or wait a day.
- Q: Why "wait a day" and not "remove the redirect first"? → A: GitHub offers no command that
  removes a rename redirect on its own (creating a repository with the old name is what replaces
  it), so the runbook gives the only reliable step.
- Q: The test? → A: a documentation check (`scripts/tests/test_bootstrap_runbook.py`): steps 7 and
  2 must say the above.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The maintainer expects the delay (Priority: P2)

A maintainer bootstraps a new product. The first pull request has no checks for an hour. The
runbook tells them this is expected, what covers `develop` meanwhile, how to see when runs start
and what to do then, so they do not change the Actions policy or settings.

**Why this priority**: it costs hours of investigation per product, but blocks nothing for
good.

**Independent Test**: `python3 -m unittest scripts/tests/test_bootstrap_runbook.py`.

**Acceptance Scenarios**:

1. **Given** step 7 of the runbook, **When** a maintainer reads it, **Then** it names the
   events, says they may start only hours after creation with the two observations, says what
   covers `develop` and what to do with a pull request without checks, names the ruled-out
   causes and gives the commands that show whether runs start.
2. **Given** step 2, **When** a maintainer picks the name, **Then** the runbook advises against
   the name of a repository renamed away the same day, because of the redirect.

### Edge Cases

- Runs start right away (as in core's own repository after its first events): the paragraph
  costs nothing.
- Products already made: the runbook is a template file; they have bootstrapped already.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Step 7 of `stacks/common/template/docs/runbooks/bootstrap.md` MUST say that
  `push`, `pull_request` and `pull_request_target` workflows may start only hours after the
  repository was created, citing the observed delays, what covers `develop` meanwhile, what to do
  with a pull request without checks, that the Actions events policy and the settings are not the
  cause, and how to check with `gh run list`.
- **FR-002**: Step 2 MUST advise against the name of a repository renamed away the same day.
- **FR-003**: `scripts/tests/test_bootstrap_runbook.py` MUST check FR-001 and FR-002, and
  `docs/tech.md` MUST record the observation next to the first-push note of the merge train.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The documentation check fails on `develop` (`852ba64`) and passes with the change.
- **SC-002**: Every core check of `AGENTS.md` passes, the init smoke included (the runbook is a
  template file).

## Assumptions

- Not breaking (ADR-0074): documentation of a template file only.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #394 | Bug, 2026-12-09 | the report, the times, the ruled-out causes |
| #320 | Bug, closed by spec 327 | the first push starts no workflow; step 7's dispatch |
| `specs/327-sync-train-pilot-fixes/spec.md` | the bootstrap part (#320) | the runbook step this extends |
| FR-01 | `docs/requirements/requirements.md` | `factory init` and the product's bootstrap |
| ADR-0042 | accepted | the bootstrap push |
| ADR-0074 | accepted | the breaking-change self-assessment |
| https://docs.github.com/en/repositories/creating-and-managing-repositories/renaming-a-repository | "Renaming a repository", read 2026-12-09 | the redirect from the old name, replaced when a repository takes that name |
