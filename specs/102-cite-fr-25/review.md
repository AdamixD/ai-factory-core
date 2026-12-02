# Review record: 102-cite-fr-25

## Round 1 – 2026-12-02 – `be41882`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | specs/102-cite-fr-25/spec.md:50 | SC-001 | SC-001 says the test names every location of #102 before the fix, but the guard reaches 11 of the 15 FR-19 lines: the bare FR-19 in `stacks/common/managed/review.yml:5`, `skills/af-factory/evals/evals.json:40`, `scripts/tests/test_check_review_record.py:1` and `scripts/tests/test_merge_pr_body.sh:2` is not checked. | open |
| R1-2 | P2 | standards | scripts/tests/test_deprecated_citations.py:47 | FR-001 | `qualified_only()` puts every `tests/` and `evals/` directory and all of `stacks/` in core-prefix-only mode, so a bare deprecated ID in a core-only test docstring or a managed workflow comment is not caught; undoing four of the fixes fails no test. | open |
| R1-3 | P2 | spec | docs/requirements/requirements.md:6 | II | The new CI rule (a deprecation moves every citation outside `docs/` and `specs/`) is not in the register's deprecation convention or `docs/tech.md`; an agent learns it from a red CI run. | open |
| R1-4 | P3 | standards | scripts/tests/test_deprecated_citations.py:37 | – | The parameter `qualified_only` of `violations()` shadows the module function `qualified_only(path)`. | open |
| R1-5 | P3 | spec | stacks/common/managed/review.yml:5 | – | The line also adds `core` to ADR-0030 and ADR-0041, beyond the plan, and the managed and core `review.yml` now differ in that comment. | open |

Verdict: blocked
