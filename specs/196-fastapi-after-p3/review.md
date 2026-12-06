# Review record: 196-fastapi-after-p3

## Round 1 – 2026-12-06 – `46b20a9`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | docs/roadmap.md:23 | I | T019 is checked, but the roadmap row US-05 is still `in-progress`, not `done` as the spec's roadmap decision and plan decision 11 require; T019 was also checked while T015 (CI green) is open. | fixed in `9fa95b8` |
| R1-2 | P3 | standards | .github/workflows/ci.yml:94 | – | The vitest step hard-codes a third copy of the Percent3 regex and rewrites `src/domain/invariants.ts` by matching exact source lines with `grep -vx`; nothing ties the CI copy to `PERCENT3_PATTERN`. | carried: R2-3 |
| R1-3 | P3 | standards | stacks/fastapi/template/tests/vectors.py | – | The `match result` in `case_failure` has no `case _`; a check returning anything but `Valid`/`Invalid` leaves `actual` unbound and errors with an obscure `UnboundLocalError` instead of failing its case. | fixed in `9fa95b8` |

Verdict: blocked

## Round 2 – 2026-12-06 – `9fa95b8`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P1 | spec | specs/196-fastapi-after-p3/tasks.md:41 | I | T015 is checked, but its part "CI `Template smoke (fastapi)` green on the pull request" cannot be true yet: the branch is not on origin and has no pull request or CI run; T019 still rests on it. | fixed in `7ba3c7d` |
| R2-2 | P1 | standards | stacks/fastapi/template/tests/vectors.py:124 | Quality Gates | A check that returns neither `Valid` nor `Invalid` now fails its case with "an unknown result (…)", and no self-test in `tests/test_vector_runner.py` covers that branch. | fixed in `a385f72` |
| R2-3 | P3 | standards | .github/workflows/ci.yml:94 | – | The vitest step hard-codes a third copy of the Percent3 regex and rewrites `src/domain/invariants.ts` by matching exact source lines with `grep -vx`; nothing ties the CI copy to `PERCENT3_PATTERN`. | carried: R3-1 |

Verdict: blocked

## Round 3 – 2026-12-06 – `8cd9f7c`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P3 | standards | .github/workflows/ci.yml:94 | – | The vitest step hard-codes a third copy of the Percent3 regex and rewrites `src/domain/invariants.ts` by matching exact source lines with `grep -vx`; nothing ties the CI copy to `PERCENT3_PATTERN`. | open |

Verdict: pass with remarks
