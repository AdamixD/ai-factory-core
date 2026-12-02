# Review record: 111-data-axis-eval

## Round 1 – 2026-12-02 – `86249ad`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P2 | standards | skills/af-code-review/evals/fixture.py:610 | FR-001 | The register is fixed up with a plain `str.replace` that silently does nothing when its anchor is missing, and CR-001 is appended to `changes.md` without an anchor, although FR-001 and the plan say every edit of a base file fails loudly on a missing anchor (also spec). | fixed in `85eaa44` |
| R1-2 | P3 | standards | skills/af-code-review/evals/fixture.py:613 | – | `next(...)` for the US-06 row raises `StopIteration`, not `FixtureError`, so a missing row ends in a traceback instead of `fixture: …` and exit 1. | fixed in `85eaa44` |

Verdict: pass with remarks

## Round 2 – 2026-12-02 – `85eaa44`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P3 | spec | skills/af-code-review/evals/fixture.py:609 | FR-001 | The CR-001 append to `changes.md` fails loudly through its own check, not `patch_file`, while the plan says every edit of a base file goes through `patch_file`. | open |

Verdict: pass with remarks
