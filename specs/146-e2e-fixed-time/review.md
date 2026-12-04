# Review record: 146-e2e-fixed-time

## Round 1 – 2026-12-04 – `b3f15bd`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | specs/146-e2e-fixed-time/tasks.md:55 | AC US1/4 | Acceptance scenario US1/4 (lint does not forbid a test to move its page clock itself) has no test and no recorded check. | open |
| R1-2 | P3 | standards | stacks/react/template/e2e/state.ts:20 | – | `fixedTime(value)` is exported but used only inside `state.ts`; either keep it private or test it directly. | open |
| R1-3 | P3 | standards | docs/runbooks/visual-baselines.md:62 | – | The edited line is much longer than the wrapped lines around it. | open |

Verdict: blocked
