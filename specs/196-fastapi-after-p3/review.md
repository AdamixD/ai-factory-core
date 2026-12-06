# Review record: 196-fastapi-after-p3

## Round 1 – 2026-12-06 – `46b20a9`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | docs/roadmap.md:23 | I | T019 is checked, but the roadmap row US-05 is still `in-progress`, not `done` as the spec's roadmap decision and plan decision 11 require; T019 was also checked while T015 (CI green) is open. | open |
| R1-2 | P3 | standards | .github/workflows/ci.yml:94 | – | The vitest step hard-codes a third copy of the Percent3 regex and rewrites `src/domain/invariants.ts` by matching exact source lines with `grep -vx`; nothing ties the CI copy to `PERCENT3_PATTERN`. | open |
| R1-3 | P3 | standards | stacks/fastapi/template/tests/vectors.py | – | The `match result` in `case_failure` has no `case _`; a check returning anything but `Valid`/`Invalid` leaves `actual` unbound and errors with an obscure `UnboundLocalError` instead of failing its case. | open |

Verdict: blocked
