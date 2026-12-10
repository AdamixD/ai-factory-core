# Review record: 526-visual-baselines-emulation

## Round 1 – 2026-12-10 – `1f389185`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | docs/runbooks/visual-baselines.md:9 | FR-005, SC-004, II | The runbook's introduction still says the baselines are rendered in the pinned container "so CI and every machine produce the same pixels", a claim of identity on every host that SC-004 rules out and that contradicts the rewritten local section. | fixed in `12b1835c` |
| R1-2 | P3 | spec | scripts/tests/test_dashboard_tooling.py:58 | tasks.md T007 | `test_ci_never_marks_emulation` (no workflow sets `AF_E2E_EMULATED`, SC-002) is named neither in T007 nor in plan.md. | fixed in `12b1835c` |
| R1-3 | P3 | spec | specs/526-visual-baselines-emulation/tasks.md:83 | tasks.md T016 | T016 (the core checks of AGENTS.md) is still unchecked. | fixed in `12b1835c` |

Verdict: blocked

## Round 2 – 2026-12-10 – `12b1835c`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
