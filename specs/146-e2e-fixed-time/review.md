# Review record: 146-e2e-fixed-time

## Round 1 – 2026-12-04 – `b3f15bd`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | specs/146-e2e-fixed-time/tasks.md:55 | AC US1/4 | Acceptance scenario US1/4 (lint does not forbid a test to move its page clock itself) has no test and no recorded check. | fixed in `9edea1e` |
| R1-2 | P3 | standards | stacks/react/template/e2e/state.ts:20 | – | `fixedTime(value)` is exported but used only inside `state.ts`; either keep it private or test it directly. | fixed in `9edea1e` |
| R1-3 | P3 | standards | docs/runbooks/visual-baselines.md:62 | – | The edited line is much longer than the wrapped lines around it. | carried: R2-2 |

Verdict: blocked

## Round 2 – 2026-12-04 – `9edea1e`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P2 | spec | specs/146-e2e-fixed-time/plan.md:44 | plan decision 2 | The plan still says `state.ts` exports `fixedTime(value)`; the delta made it private. | fixed in `e32e36a` |
| R2-2 | P3 | standards | docs/runbooks/visual-baselines.md:64 | – | The re-wrap moved the long line to line 64 (127 characters against 87–96 around it). | fixed in `e32e36a` |

Verdict: pass with remarks

## Round 3 – 2026-12-04 – `e32e36a`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P3 | standards | specs/146-e2e-fixed-time/plan.md:44 | – | The edited plan line was not re-wrapped (116 characters against 85–95 around it). | open |

Verdict: pass with remarks
