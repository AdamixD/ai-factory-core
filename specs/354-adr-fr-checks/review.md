# Review record: 354-adr-fr-checks

## Round 1 – 2026-12-08 – `68dbcb9`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | specs/354-adr-fr-checks/evals-results.md:17 | AC US3/2 | Acceptance scenario US3/2 (a row accepted while its implementation is on `develop` becomes `implemented` in the same pull request, citing the evidence) has no eval or recorded run; the only new af-requirements eval tests the opposite guard. | fixed in `b796d21` |
| R1-2 | P2 | standards | scripts/ci/check_doc_ids.py:256 | – | The "Refined by" cell is sorted before the comparison, so any order and separator pass (`ADR-0003 ADR-0002`), while the docstring, af-adr step 7 and spec FR-004 say ascending and comma-separated; no test covers an unsorted cell. | fixed in `b796d21` |
| R1-3 | P3 | standards | scripts/ci/check_doc_ids.py:331 | – | The `vault:` entry of `PREFIXED` never applies: the lookbehind of `SOURCE_ID` already drops an ID after `:`. | fixed in `b796d21` |
| R1-4 | P3 | standards | scripts/ci/check_doc_ids.py:315 | – | `check_specs` collects the ADR numbers a second time with the same `ADR_NAME` match as `check_adrs`; a shared helper like `requirement_ids` would keep them together. | fixed in `b796d21` |
| R1-5 | P3 | spec | specs/354-adr-fr-checks/tasks.md:28 | tasks.md | T011 names the eval `en-accept-implemented`, but the delivered eval is `en-accept-implemented-no-evidence` with a different outcome. | fixed in `b796d21` |

Verdict: blocked

## Round 2 – 2026-12-08 – `b796d21`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P3 | standards | scripts/ci/check_doc_ids.py:162 | – | The docstring says a "Refined by" cell is exactly the list or `–`, but `-` and an empty cell still pass as `–`. | open |

Verdict: pass with remarks

## Round 3 – 2026-12-08 – `814f4ca`

Kind: technical – base merge: docs/roadmap.md conflicted with develop 86aaf1d (#356, #357) on the T-24 and T-25 rows; kept develop's T-25 row and this branch's T-24 and T-37 rows

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass

## Round 4 – 2026-12-08 – `f4e3087`

Kind: technical – ci: Shell scripts failed in test_update_branch.sh because its fixture appended three-column rows to the four-column ADR index

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
