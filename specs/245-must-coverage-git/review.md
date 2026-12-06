# Review record: 245-must-coverage-git

## Round 1 – 2026-12-06 – `9fb72eb`

Axes: spec, standards

Reviewers: sequential, claude-sonnet-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P3 | standards | scripts/tests/test_check_must_coverage.py:176 | – | The missing-git and no-`.git` tests assert only exit 0 after `--list`, not that the fallback found the evidence file; they still fail on develop. | open |

Verdict: pass with remarks
