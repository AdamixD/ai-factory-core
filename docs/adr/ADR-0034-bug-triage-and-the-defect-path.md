---
status: accepted
date: 2026-12-01
decision-date: 2026-12-01
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0006, ADR-0019
---
# ADR-0034 Bug triage and the defect path

## Context and Problem Statement
ADR-0006 lists as a consequence that the branch type tells the router to take the
lean path for `fix/`. ADR-0019 later decided the path by changed paths: every
change outside `docs/` takes the full Spec Kit path (NFR-08), whatever its branch.
The two statements contradict each other for bugs, and nothing says how a bug is
handled:
- a one-line fix through six Spec Kit commands invites people and agents to work
  around the process;
- many "bugs" are requests for behaviour no requirement asks for; fixed as
  defects, they change the product without a requirement or a change request.

How is a bug report handled, and which path does its fix take?

## Decision Drivers
- No escape hatch from NFR-08: the boundary stays mechanical.
- A defect is measured against a requirement, so the fix is checkable.
- A fix proves itself: the test that shows the bug fails before the fix.
- Requirement changes go through grilling and the register (FR-05, FR-18).
- Spec Kit is not forked: the spec template stays one (constitution IV).

## Considered Options
1. Triage first (a separate skill); a defect takes the full path with a short
   defect spec on the standard template and a regression test written first; a
   missing requirement takes the requirements path
2. A lean path for `fix/` branches, as ADR-0006 announced
3. A separate defect spec template through a preset
4. Triage as a part of the router

## Decision Outcome
Chosen option: "1", because it keeps NFR-08 intact, ties every fix to an FR and
keeps the router a dispatcher (ADR-0033).

- **Triage** (skill `af-triage`, every repository): reproduce the report (a
  command, a test, or the exact line of code) or ask for the missing information;
  classify:
  - **defect**: a requirement that is not deprecated asks for other behaviour;
  - **requirements change**: no requirement covers the behaviour, or the reporter
    rejects what a requirement says; it goes to `af-grilling`, `af-requirements`
    (a change request after the baseline) and, in a product, `af-roadmap`.
- **Defect path**: the full path (NFR-08 unchanged) on `fix/` from `develop`, or
  `hotfix/` from `main` with two pull requests (ADR-0006) when the maintainer wants
  it in production. The spec uses the standard template; triage hands over a
  grounded input that maps the reproduction to a user scenario, the violated FR to
  a requirement and the regression test to a success criterion, so the spec, plan
  and tasks stay short. The first task writes the regression test and sees it fail.
- **Replaces** in ADR-0006 the consequence "the branch type tells the router
  whether to take the full path or the lean one (`fix/`, `chore/`)". The rest of
  ADR-0006 stands.

### Consequences
- Good: every fix cites the FR it restores and carries a test that failed first.
- Good: behaviour requests stop entering as fixes; they reach the register.
- Bad: a one-line fix still runs every Spec Kit step; the cost falls (a short spec
  from the grounded input), it does not disappear.
- Bad: "red first" is checked by review (the `spec` axis), not by CI.

### Confirmation
- Evals of `af-triage` (`skills/af-triage/evals/`): a violated FR is a defect, an
  uncovered behaviour a requirements change, an unreproducible report a request
  for information; results in `specs/065-router-status-triage/evals-results.md`.
- Pilot (F1.11, F3): every `fix/` spec cites an FR and its first task is a
  failing regression test.

## Pros and Cons of the Options

### 1. Triage, full path with a short defect spec
- Good: no exception to NFR-08; fixes measured against requirements.
- Bad: still six commands for a small fix.

### 2. Lean `fix/`
- Good: fastest.
- Bad: an escape hatch for behaviour changes (the reason for ADR-0019); no record.

### 3. Defect template through a preset
- Good: an explicit format.
- Bad: Spec Kit 1.4.5 resolves one `spec-template`; a variant per branch type
  needs a new command; every spec would carry an empty defect section.

### 4. Triage inside the router
- Good: one skill fewer.
- Bad: the router starts doing work and grows; its evals mix two jobs.

## More Information
- Accepted by the maintainer on 2026-12-01 after the implementation merged in #68
  (issue #65); the catalogue state defects of #70 take this path.
- Issue #65, spec `specs/065-router-status-triage/`; decisions by the maintainer
  on 2026-11-30 (scenario review in the design vault) and in feature grilling on
  2026-12-01.
- Refines ADR-0006 (one consequence replaced) and ADR-0019 (applies its rule to
  bugs); does not supersede either.
- Related: FR-21, NFR-08; ADR-0012, ADR-0033; roadmap F1.4.
