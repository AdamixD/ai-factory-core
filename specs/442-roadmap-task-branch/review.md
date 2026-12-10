# Review record: 442-roadmap-task-branch

## Round 1 – 2026-12-10 – `fbdb5fb`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | skills/af-roadmap/evals/evals.json:277 | AC US1/3 | Scenario 3 and the Clarification on the eval say the reply says why the branch does not take the epic's issue; the eval no longer checks the reason (narrowed after run 1) and the spec was not updated, so "says why" has no test or recorded check. | open |
| R1-2 | P1 | spec | specs/442-roadmap-task-branch/spec.md:67 | AC US1/2 | Scenario 2 (an open Task already carries the change: the branch takes its number, no new issue) has no test and no recorded check; the only new eval creates a planning Task. | open |
| R1-3 | P1 | spec | specs/442-roadmap-task-branch/spec.md:71 | AC US1/4 | Scenario 4 (no yes or no `gh`: the Task is proposed and the branch named, neither created) has no test or recorded check, and the skill does not say which branch to name or whether to commit while the planning Task does not exist. | open |
| R1-4 | P3 | spec | specs/442-roadmap-task-branch/spec.md:79 | ADR-0072 | The edge case says CI `Issue type` passes an untyped issue when the owner has no Task type; it passes only where the repository offers no issue types at all. | open |
| R1-5 | P3 | standards | skills/af-roadmap/SKILL.md:142 | – | The planning-Task entry makes step 4's proposal sentence about ten lines long and repeats "type Task" and "the issue layout", which the next sentence states for every new issue. | open |

Verdict: blocked
