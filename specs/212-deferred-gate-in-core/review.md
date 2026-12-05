# Review record: 212-deferred-gate-in-core

## Round 1 – 2026-12-05 – `f336960`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P3 | standards | scripts/factory_status.py:389 | – | The gate reason and the `next` entry (line 517) cite only `core ADR-0054`, which on its own exempted core; the comment, docstring, `status.md` and the skills cite ADR-0059 too. | open |

Verdict: pass with remarks
