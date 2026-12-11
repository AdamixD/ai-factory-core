---
status: proposed
date: 2026-12-10
decision-date:
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0096
---
# ADR-0107 Spec Kit steps must be invoked: CI `Review record` gates them from the execution record, version 2

## Context and Problem Statement
The execution record (FR-38, ADR-0096) times each Spec Kit step from the earliest invocation that the agent's
session records show, or from the branch's commits (ADR-0096 point 2). US-19's record
(`specs/237-delivery-metrics/usage.json`) shows what that gives when the steps are written by hand. Only
clarify comes from a session. Specify, plan, tasks and implement come from commits a few seconds apart, and
analyze is unknown. A commit-measured step takes as its start the commit that ends it. Implement absorbs the
review rounds and their fixes. On 2026-12-10 the maintainer required that the Spec Kit steps are really
invoked as skills, not read and imitated, so that the metrics can be collected (#525, FR-64). ADR-0096
point 3 says that no CI check requires or validates the record.

How is an invoked step proven? Where is a step done by hand stopped, and how can the maintainer let one pass?
How does the timeline start steps that only the commits show, and how does it separate the review from
implement?

## Decision Drivers
- The rule must be checked by CI, not only by convention (constitution VI). CI has no session records, so it
  can read only what the branch commits.
- One definition of the record's rules for the writer, the check and the dashboard. CI runs
  `check_review_record.py` from a copy (`review.yml`).
- A limit of the measurement (Copilot's records show no Spec Kit invocation yet, T-73) must not block work
  done right.
- The maintainer can let a step pass in their own words (ADR-0037, ADR-0100), and recording that costs no
  review round.
- Records written before stay readable on the dashboard.

## Considered Options
1. The record's tool objects are the evidence. CI `Review record` requires `usage.json` on the full path and
   fails every Spec Kit step that no measured tool shows. An override line goes in `review.md`. The record
   goes to version 2 with a `review` step and starts from the previous commit.
2. The same gate as a warning only in the first release.
3. The gate in `af-pr` only (no CI check).
4. An `invoked` flag per step written by the writer, which CI trusts.

## Decision Outcome
Chosen option: "1", because it is the only one that blocks the merge from evidence the branch carries. It does
so without a second definition of the record, and it leaves the maintainer one explicit way out. Decided on
2026-12-10 in the grilling of T-82 (#525), answered by the coordinating session as the maintainer's proxy;
awaiting the maintainer's acceptance.

1. **Evidence** (spec 525 `data-model.md`). A Spec Kit step (specify, clarify, plan, tasks, analyze,
   implement) is *invoked* when it is a key of the `steps` object of a tool whose `status` is `measured`. That
   is its own skill or command, in any part of a session that has events on the branch, the part before the
   branch existed included. It is *unverified* when it is not invoked and some measured tool has
   `steps: null`. Otherwise it is *not invoked*. The feature hook (`ai-factory-feature`) and `review` never
   count as a Spec Kit step. The timeline's `source` is not evidence.
2. **Gate** (refines ADR-0096 point 3). CI `Review record` requires, for every spec directory that a pull
   request into `develop` adds, a `usage.json` that passes the record's validation (versions 1 and 2). It
   fails every step that is not invoked unless `review.md` has a section `## Spec Kit steps` with
   `- <step>: overridden: <the maintainer's words>`. An unverified step is a warning annotation. A malformed,
   unknown, empty or duplicate override line fails. The maintainer gives the override in the lead's session,
   and it is copied verbatim. A commit that changes only `review.md` keeps the round (ADR-0096 point 5).
   `execution_record.py write` names the steps that are not invoked, and `af-pr` stops on them. The lean path
   has no Spec Kit steps and is not gated.
3. **One definition.** The record's schema, versions, validation and evidence live in
   `scripts/ci/record_rules.py`, a managed file (`stacks/common/stack.yaml`). `review.yml` copies it beside
   the check (ADR-0098), and `execution_record.py` and the dashboard import it.
4. **Version 2** (refines ADR-0096 points 1–2). `steps` lists the six Spec Kit steps, then `review`. A step
   that only the commits show starts at the author time of the branch commit before its artefact commit. The
   start is raised to the latest start of an earlier step and capped at the artefact commit. Specify without
   its own invocation starts at the earliest feature-hook invocation (`source: "hook"`). Review starts at the
   earliest `af-code-review` invocation that is not before implement's start (the Claude Code adapter maps
   that skill to `review`). Otherwise it starts at the author time of the commit that round 1 of `review.md`
   names (`source: "review.md"`). Otherwise it is null with a gap. `summary_version` stays 1. Readers accept
   versions 1 and 2. Baseline rendering is not measured apart, because no record holds a signal of it.

### Consequences
- Good: a step done by hand cannot reach `develop` unnoticed. The metrics of every merged full-path pull
  request come from real invocations, or an override says why not.
- Good: implement and review are timed apart, and the card shows a start for a commit-measured step that
  covers its work.
- Bad: work done on another machine than the one that runs `af-pr` shows no invocation and needs the override
  (the record measures one machine, ADR-0095).
- Bad: as before, nothing but convention stops an agent from editing `usage.json` by hand (ADR-0096). The
  gate trusts the committed evidence.
- Bad: a product's full-path pull request now needs the record and invoked steps. This is a breaking change
  for products (ADR-0074), announced in the pull request.
- Neutral: since T-73 (#495, spec 495) the Copilot adapter reads step invocations (`skill.invoked`, by slash
  command and by the model), so a Copilot session's steps count like Claude Code's: one not invoked fails, and
  only a tool whose records cannot show steps warns.

### Confirmation
- `scripts/tests/test_record_rules.py`: the evidence on US-19's record (clarify invoked, the other five not),
  unverified and unmeasured tools, and versions 1 and 2.
- `scripts/tests/test_check_review_record.py` (`StepGate`): the gate, the overrides, the warnings, a record-only
  override commit, and the check run from a copy as `review.yml` runs it.
- `scripts/tests/test_execution_record.py`: the starts, the hook, the review step and the printed steps.
- CI `Review record` on every full-path pull request, this one included.

## Pros and Cons of the Options

### 1. Gate in CI from the record's tool objects, override in `review.md`, version 2
- Good: enforced where the merge is decided, from data the branch carries, and one definition.
- Bad: one more rule in the review gate, and a workflow change in products.

### 2. Warning only in the first release
- Good: no product is blocked by surprise.
- Bad: contradicts the maintainer's intent ("not allowed"). Warnings are ignored, and the metrics stay
  guesses.

### 3. Only in `af-pr`
- Good: no CI change.
- Bad: a skill instruction is not a check. A pull request opened without `af-pr` passes.

### 4. A writer-made `invoked` flag
- Good: simple for readers.
- Bad: duplicates the evidence, and it is wrong for the hook fallback unless kept in step with `source`. A
  second fact can disagree with the first.

## More Information
- Refines ADR-0096 (points 1–3: the envelope's version and steps, the step timeline, CI validation).
- Related: FR-64, FR-38, FR-37, FR-48, ADR-0095, ADR-0097, ADR-0098, ADR-0037, ADR-0074, ADR-0100; roadmap
  T-82 (#525), T-73 (#495); spec 525.
