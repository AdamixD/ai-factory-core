# Review record: 248-golden-cheap-checks

## Round 1 – 2026-12-06 – `676dd89`

Axes: spec, standards

Reviewers: sequential, claude-sonnet-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P3 | standards | stacks/fastapi/golden/golden.py:198 | – | `breaks=("ruff",)` duplicates the mutation's own `ruff check` command; a new lint-imports mutation without `breaks` fails with an indirect message. | open |

Verdict: pass with remarks
