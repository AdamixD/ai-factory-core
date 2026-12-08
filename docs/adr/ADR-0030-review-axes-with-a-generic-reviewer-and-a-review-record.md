---
status: accepted
date: 2026-11-30
decision-date: 2026-12-01
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0010, ADR-0015, ADR-0017, ADR-0019, ADR-0029
---
# ADR-0030 Review axes with a generic reviewer and a review record

## Context and Problem Statement
ADR-0010 puts an AI review (layer L4) beside the CI checks: it judges what a
deterministic check cannot, such as whether a change does what its spec says.
F1.4 PR 3 brings the first review skill and the first agent (`af-reviewer`,
ADR-0029). F1.6 PR 5 adds a UI review that needs Impeccable `critique` in its own
subagent (ADR-0015).

How is a change reviewed – by whom, along which lines, chosen how – and how does
the result become an audit trail that a merge cannot skip?

## Decision Drivers
- A reviewer that has not seen the author's reasoning (independence).
- One mechanism to decide what applies to a changed file (ADR-0017 file classes).
- A gate enforced by CI, since a MUST is guaranteed by a check (ADR-0010,
  constitution VI), while the review itself stays advisory.
- The record of a lean change (ADR-0019) survives outside GitHub.
- Works in a tool that cannot start subagents (ADR-0008, F2.5).

## Considered Options
1. Review axes, one generic reviewer agent per axis, axes selected by file
   classes, a review record per feature checked by CI
2. One reviewer for the whole change in one context
3. A specialised agent per axis

## Decision Outcome
Chosen option: "1", because a fresh context per axis keeps each review focused
and independent with one agent file, and the record makes the gate checkable.

- **Axes.** `spec` (does the change do what was decided) and `standards` (rules,
  constitution, tests, docs) always; `contract` when a changed file is of class
  `contract`; `data` when one is of class `data`; `ui` arrives with F1.6 PR 5.
  Each axis has a checklist in `skills/af-code-review/references/axis-<axis>.md`.
- **Agents.** One generic agent `af-reviewer` (`Read, Grep, Glob, Bash`,
  preloaded `af-code-review`) for every axis that only reads files; an axis that
  needs a heavy skill or other tools gets its own agent (the UI axis,
  ADR-0015). A tool without subagents runs the axes in sequence.
- **Independence.** A reviewer receives only the commit range, the feature's
  `spec.md`, `plan.md` and `tasks.md` (or the pull request description) and the
  axis checklist – never the author's reasoning.
- **Selection by file classes.** The common layer declares the class `data`
  (`docs/data-model.md`, `docs/domain-model.md`); stacks add their globs.
  `factory sync` publishes the profile's resolved globs in
  `.factory/file-classes.json`, because products do not contain `stacks/`.
- **Severity.** P0 violates a MUST rule, the constitution, an accepted ADR or an
  acceptance criterion, or breaks the contract; P1 deviates from the spec, lacks
  a test or a `docs/` update; P2 is a SHOULD rule or maintainability; P3 a nit.
  Open P0 and P1 findings block the pull request unless the maintainer overrides
  one with a recorded reason.
- **Record.** Full path: `specs/<feature>/review.md`, one round per reviewed
  HEAD (SHA, axes, findings with status `open`, `fixed in <sha>` or
  `overridden: <reason>`). CI `Review record` fails a pull request that adds a
  spec directory without a record, with an open P0 or P1 in the last round, with
  an override without a reason, or with a non-merge commit after the last
  round's SHA that changes anything but `review.md`. Lean path: the review
  summary in the pull request description, which the merge train writes into
  the squash commit body without HTML comments, followed by the branch commits'
  `Co-Authored-By` trailers (the attribution ADR-0018 relies on).
- **Pull requests.** `af-pr` runs the review when HEAD has none, drafts the
  title and description, and pushes and opens the pull request only on the
  maintainer's explicit yes; merging stays with `af-merge` (ADR-0002).

### Consequences
- Good: new axes are a checklist and a selection rule; a heavy axis adds one
  agent.
- Good: every full-path merge carries a review of its final code in git
  history; lean changes carry theirs in the squash body.
- Bad: one review round per axis costs one subagent each; small changes still
  get at least two.
- Bad: the check proves that a review was recorded, not that it was good; the
  AI review remains advisory (ADR-0010 L4).
- Bad: a commit after the review needs a new round even for a trivial fix.

### Confirmation
- `scripts/tests/test_check_review_record.py`, `scripts/tests/test_squash_body.py` and
  `scripts/tests/test_merge_pr_body.sh` (squash body; release merges unchanged).
- `generator/tests/test_sync.py` (`FileClasses`): class `data` and
  `.factory/file-classes.json`.
- Evals of `af-code-review` and `af-pr` (`skills/*/evals/`), results in
  `specs/057-pr-code-review/evals-results.md`.
- The pull request of issue #57 is reviewed with `af-code-review` and passes
  `Review record`.

## Pros and Cons of the Options

### 1. Axes, generic reviewer, file classes, record
- Good: focused, independent contexts; one agent file; a CI-checkable gate.
- Bad: more subagent runs than one review.

### 2. One reviewer for the whole change
- Good: cheapest.
- Bad: one context mixes spec conformance, rules and contract compatibility;
  findings of one kind crowd out the others.

### 3. A specialised agent per axis
- Good: tailored prompts and tools.
- Bad: N agent files to keep in sync for axes that differ only in a checklist.

## More Information
- Accepted by the maintainer on 2026-12-01 after the implementation merged in #60
  (issue #57) and served the review of #64; the `ui` axis is settled in issue #61.
- Issue #57, spec `specs/057-pr-code-review/`; decisions by the maintainer in
  feature grilling on 2026-11-30.
- Refines ADR-0010 (L4), ADR-0015, ADR-0017, ADR-0019 and ADR-0029; does not
  supersede them.
- Two-axis review pattern (standards and spec) from
  https://github.com/mattpocock/skills at `bbadaa631c37af594e5a05c9cefacd9956136b18`
  (idea only).
