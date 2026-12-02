# Review record: 111-data-axis-eval

## Round 1 – 2026-12-02 – `86249ad`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P2 | standards | skills/af-code-review/evals/fixture.py:610 | FR-001 | The register is fixed up with a plain `str.replace` that silently does nothing when its anchor is missing, and CR-001 is appended to `changes.md` without an anchor, although FR-001 and the plan say every edit of a base file fails loudly on a missing anchor (also spec). | open |
| R1-2 | P3 | standards | skills/af-code-review/evals/fixture.py:613 | – | `next(...)` for the US-06 row raises `StopIteration`, not `FixtureError`, so a missing row ends in a traceback instead of `fixture: …` and exit 1. | open |

Verdict: pass with remarks
