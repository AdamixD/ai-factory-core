# Review record: 538-accept-adr-cr022

## Round 1 – 2026-12-10 – `d10e05c8`

Axes: spec, standards

Reviewers: subagent, claude-sonnet-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P3 | spec | specs/538-accept-adr-cr022/spec.md:77 | spec 511 | The `**Jira**: –` line sits after the Sources table; spec 511 puts it right under `## Sources`. | fixed in `2d9e2808` |
| R1-2 | P3 | standards | specs/538-accept-adr-cr022/ | spec 420 | The directory has no `review.md`, which the precedent spec 420 keeps. | overridden: the record is this file, written after the round |
| R1-3 | P3 | spec | specs/538-accept-adr-cr022/tasks.md | spec 420 | Spec 420 records a `check_consistency.py` / `factory_status` check; this spec has no such acceptance scenario, so none is recorded. | open |

Verdict: pass with remarks

## Round 2 – 2026-12-10 – `2d9e2808`

Axes: spec, standards

Reviewers: subagent, claude-sonnet-5-5

No findings.

Verdict: pass

## Round 3 – 2026-12-10 – `e091c832`

Axes: spec, standards, ui

Reviewers: subagent, claude-sonnet-5-5

No findings.

Verdict: pass

## Round 4 – 2026-12-10 – `a4ad6f43`

Kind: technical – ci: CI "Sources" (`test_issue_forms`) requires the product template's issue forms to equal core's; the placeholder FR-04 stayed in the template.

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-sonnet-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R4-1 | P3 | spec | specs/538-accept-adr-cr022/plan.md:22 | plan decision 2 | Decision 2 names `.github/ISSUE_TEMPLATE/user-story.yml` but not its product-template twin, which the branch now also changes. | deferred: #545 |

Verdict: pass with remarks
