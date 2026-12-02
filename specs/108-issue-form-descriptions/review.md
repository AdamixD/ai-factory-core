# Review record: 108-issue-form-descriptions

## Round 1 – 2026-12-02 – `1cfec73`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P2 | spec | scripts/tests/test_issue_forms.py:44 | AC US1/2 | No test feeds `problems()` a bad form, so its `path:line` report is unchecked; the last test repeats the rule on literals instead (also standards). | fixed in `d87fc58` |
| R1-2 | P2 | standards | scripts/tests/test_issue_forms.py:19 | FR-001 | A field description written as a block scalar (`description: \|` or `>`) is not checked (also spec). | fixed in `d87fc58` |
| R1-3 | P3 | spec | specs/108-issue-form-descriptions/tasks.md:5 | – | The red run of T001 is recorded only in a commit title; no output names the failing lines. | fixed in `d87fc58` |

Verdict: pass with remarks

## Round 2 – 2026-12-02 – `d87fc58`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P3 | standards | scripts/tests/test_issue_forms.py:21 | FR-001 | A block header with an indentation indicator or a comment (`\|2`, `>-2`, `\| # note`) or a plain scalar continued on deeper lines is checked on its first line only. | open |

Verdict: pass with remarks
