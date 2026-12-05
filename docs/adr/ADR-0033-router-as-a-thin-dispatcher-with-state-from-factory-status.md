---
status: accepted
date: 2026-12-01
decision-date: 2026-12-01
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0033 Router as a thin dispatcher with state from `factory status`

## Context and Problem Statement
FR-04 asks for a router that names the current stage and the next command. The
process now spans many skills (`af-intake`, `af-grilling`, `af-requirements`,
`af-roadmap`, `af-prototype`, `af-derive-model`, the Spec Kit commands,
`af-code-review`, `af-pr`, `af-merge`) and many sessions: the proof of concept
F1.11 runs a product from P0 to P3 across days, with the state kept in the
repository, not in the chat. The dashboard (F2.4) needs the same state.

A skill that ran every step would load thousands of lines into every session,
crowd out the other skills' descriptions and could not be evaluated. A router
that reads the state through the language model gives different answers to the
same repository.

What does the router do, and where does its state come from?

## Decision Drivers
- One answer for one repository state (testable, shared with the dashboard).
- Little context per session: the router is loaded at every session start.
- The work stays in the specialised skills (one skill, one job).
- One router for core and products (ADR-0026: selection by profile).
- Works in products, which do not contain the generator.

## Considered Options
1. A thin dispatcher skill with gates, state from a deterministic standard-library
   script managed into products
2. The same skill reading the state itself (files, `git`, `gh`) through the model
3. One skill that runs the whole process from idea to merge
4. A state command in `generator/` (`uv run generator/factory_status.py`)

## Decision Outcome
Chosen option: "1", because a script makes the state deterministic and testable,
reaches products as a managed file, and leaves the router only the judgement that
needs a model.

- **Command.** `scripts/factory_status.py [--json] [--offline]`, standard library
  only, copied into products through the common layer's `managed:` list. It
  reuses the rules of `check_roadmap.py`, `check_review_record.py` and
  `check_spec_artifacts.py` (the lean path, ADR-0019). It never
  writes; it exits 0 whenever it read the state.
- **Document.** Schema 1, defined in `skills/af-factory/references/status.md`:
  profile, stage, roadmap, sources, requirements, branch, feature artefacts and
  review, the current `step`, the `next` skills or commands, `gates`, GitHub.
  A change of meaning bumps the schema.
- **Division of labour.** The script computes the step, the next command and the
  gates that facts decide (unprocessed sources, an invalid roadmap, a due
  clarification, a feature outside the roadmap, a `docs/` branch that is not
  lean, spec directory changes that CI `Spec artefacts` rejects, a base branch
  missing locally, a pull request without a covering review round, failing
  checks). The skill `af-factory` classifies the
  request (feature, bug, requirements change, spike, …), judges the gates that
  need judgement (open grilling decisions) and hands over; it does no work of the
  skills it names.
- **GitHub is optional.** With `gh` the document carries the branch's pull
  request and its checks; without it, or with `--offline`, it says GitHub is
  unavailable and why.
- **Sessions start with the router**: core's `AGENTS.md` and the product
  template say so.

### Consequences
- Good: the same state for the router, the dashboard and a person in a terminal;
  the step rules have unit tests.
- Good: the router skill stays short; adding a stage or a skill changes a table.
- Bad: the step rules live in code and must follow process changes (a new Spec
  Kit step, a new gate) in the same pull request.
- Bad: clarify and analyze leave no file, so the state can name them but not
  prove they ran (ADR-0019 leaves that to review).
- Neutral: products get one more managed file; until product sync (F2.3) it
  changes in a product only through `factory init`.

### Confirmation
- `scripts/tests/test_factory_status.py`: every step, gate and GitHub case,
  determinism, no writes.
- CI `Init smoke` runs the command in a fresh product.
- Evals of `af-factory` (`skills/af-factory/evals/`), results in
  `specs/065-router-status-triage/evals-results.md`.
- F1.11: the product proof of concept is led by the router across sessions.

## Pros and Cons of the Options

### 1. Thin dispatcher, deterministic script
- Good: testable, shared with the dashboard, cheap in context.
- Bad: rules in code to maintain.

### 2. Model reads the state
- Good: no code.
- Bad: different answers for one state; nothing for the dashboard.

### 3. One skill for the whole process
- Bad: thousands of lines in every session; its description matches everything;
  not evaluable.

### 4. Command in `generator/`
- Good: next to `factory sync` and `factory init`.
- Bad: products do not contain the generator; it would need its own distribution.

## More Information
- Accepted by the maintainer on 2026-12-01 after the implementation merged in #68
  (issue #65) and served the router and status of #69 and #71.
- Issue #65, spec `specs/065-router-status-triage/`; decisions by the maintainer
  on 2026-11-30 (scenario review in the design vault) and in feature grilling on
  2026-12-01.
- Related: FR-04, FR-22; ADR-0012, ADR-0019, ADR-0021, ADR-0025, ADR-0026,
  ADR-0030, ADR-0034; roadmap F1.4, F1.11, F2.4.
