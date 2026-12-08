# Review record: 338-router-review-findings

## Round 1 – 2026-12-08 – `9b4184f`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P2 | standards | scripts/ci/check_roadmap.py:67 | – | `requirement_rows` is called "the one parser of the register's rows" (its docstring, `docs/tech.md:1006`), but `scripts/ci/check_doc_ids.py:170` `register_rows` still parses the same Status column with its own `REQ_ROW` and last-cell split; the patterns already differ (`(?:FR\|NFR)-\d+` here, `-\d{2,}` there), so a row `FR-1` is read by the router and CI `Roadmap` but not by CI `Document IDs`. Share one parser and pattern with `check_doc_ids.py`, or narrow the wording and align the pattern. | fixed in `4ae51bd` |
| R1-2 | P3 | spec | specs/338-router-review-findings/evals-results.md:24 | AC US3/1 | One container run rewrote `work.spec.ts/failing-pull-requests-dark.png` (a 2 px shift, restored); three repeated runs did not reproduce it, and the record names the follow-up only "in the pull request", so no issue tracks the observation. | fixed in `4ae51bd` |

Verdict: pass with remarks

## Round 2 – 2026-12-08 – `4ae51bd`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
