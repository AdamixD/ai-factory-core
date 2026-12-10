# Review record: 442-roadmap-task-branch

## Round 1 – 2026-12-10 – `fbdb5fb`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | skills/af-roadmap/evals/evals.json:277 | AC US1/3 | Scenario 3 and the Clarification on the eval say the reply says why the branch does not take the epic's issue; the eval no longer checks the reason (narrowed after run 1) and the spec was not updated, so "says why" has no test or recorded check. | fixed in `4b18a81` |
| R1-2 | P1 | spec | specs/442-roadmap-task-branch/spec.md:67 | AC US1/2 | Scenario 2 (an open Task already carries the change: the branch takes its number, no new issue) has no test and no recorded check; the only new eval creates a planning Task. | fixed in `4b18a81` |
| R1-3 | P1 | spec | specs/442-roadmap-task-branch/spec.md:71 | AC US1/4 | Scenario 4 (no yes or no `gh`: the Task is proposed and the branch named, neither created) has no test or recorded check, and the skill does not say which branch to name or whether to commit while the planning Task does not exist. | fixed in `4b18a81` |
| R1-4 | P3 | spec | specs/442-roadmap-task-branch/spec.md:79 | ADR-0072 | The edge case says CI `Issue type` passes an untyped issue when the owner has no Task type; it passes only where the repository offers no issue types at all. | fixed in `4b18a81` |
| R1-5 | P3 | standards | skills/af-roadmap/SKILL.md:142 | – | The planning-Task entry makes step 4's proposal sentence about ten lines long and repeats "type Task" and "the issue layout", which the next sentence states for every new issue. | fixed in `4b18a81` |

Verdict: blocked

## Round 2 – 2026-12-10 – `4b18a81`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P3 | standards | skills/af-roadmap/SKILL.md:192 | – | The sentence for a planning Task that does not exist yet is hard to read: "it" in "the branch … it will give" is unclear, and "commit the change on no other issue's branch" says only where not to commit, not that the change stays uncommitted. | fixed in `4cfbfff` |

Verdict: pass with remarks

## Round 3 – 2026-12-10 – `1e98a04`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P3 | standards | skills/af-roadmap/SKILL.md:194 | – | The new lines of step 6 wrap unevenly (71 and 105 characters, where the step wraps at about 85–93); the generated copy inherits it. | deferred: #477 |

Verdict: pass with remarks

## Round 4 – 2026-12-10 – `1eafdc7`

Kind: technical – ci: `scripts/tests/test_core_citations.py` failed because a line break in step 6 of `skills/af-roadmap/SKILL.md` separated `core` from `ADR-0040`

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R4-1 | P3 | standards | skills/af-roadmap/SKILL.md:190 | – | The rewrap that keeps `core ADR-0040` on one line leaves lines 190–191 at 79 and 95 characters, a second uneven pair next to R3-1; the generated copy has the same wrap. | deferred: #477 |

Verdict: pass with remarks
