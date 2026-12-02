# Review record: 102-cite-fr-25

## Round 1 – 2026-12-02 – `be41882`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | specs/102-cite-fr-25/spec.md:50 | SC-001 | SC-001 says the test names every location of #102 before the fix, but the guard reaches 11 of the 15 FR-19 lines: the bare FR-19 in `stacks/common/managed/review.yml:5`, `skills/af-factory/evals/evals.json:40`, `scripts/tests/test_check_review_record.py:1` and `scripts/tests/test_merge_pr_body.sh:2` is not checked. | fixed in `022b839` |
| R1-2 | P2 | standards | scripts/tests/test_deprecated_citations.py:47 | FR-001 | `qualified_only()` puts every `tests/` and `evals/` directory and all of `stacks/` in core-prefix-only mode, so a bare deprecated ID in a core-only test docstring or a managed workflow comment is not caught; undoing four of the fixes fails no test. | fixed in `022b839` |
| R1-3 | P2 | spec | docs/requirements/requirements.md:6 | II | The new CI rule (a deprecation moves every citation outside `docs/` and `specs/`) is not in the register's deprecation convention or `docs/tech.md`; an agent learns it from a red CI run. | fixed in `022b839` |
| R1-4 | P3 | standards | scripts/tests/test_deprecated_citations.py:37 | – | The parameter `qualified_only` of `violations()` shadows the module function `qualified_only(path)`. | carried: R2-2 |
| R1-5 | P3 | spec | stacks/common/managed/review.yml:5 | – | The line also adds `core` to ADR-0030 and ADR-0041, beyond the plan, and the managed and core `review.yml` now differ in that comment. | fixed in `022b839` |

Verdict: blocked

## Round 2 – 2026-12-02 – `022b839`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P2 | standards | stacks/common/managed/review.yml:5 | – | The delta turns `core FR-25, core ADR-0030, core ADR-0041` back into bare IDs in a file products receive, where a bare ID names the product's record; the `core` form needs no core-voice exception. | fixed in `9138db7` |
| R2-2 | P3 | standards | scripts/tests/test_deprecated_citations.py:42 | – | The parameter `bare_lines` of `violations()` shadows the module function `bare_lines(path, text)`. | fixed in `9138db7` |
| R2-3 | P3 | standards | scripts/tests/test_deprecated_citations.py:69 | – | `core_voice_lines` treats every line starting with `#` as a comment, also a Markdown heading inside a fixture string of a Python test. | fixed in `9138db7` |
| R2-4 | P3 | spec | specs/102-cite-fr-25/spec.md:51 | – | The new requirement takes FR-002 and renumbers the old FR-002 to FR-003; appending it as FR-003 would keep the existing ID and its citation in T002. | fixed in `9138db7` |

Verdict: pass with remarks

## Round 3 – 2026-12-02 – `9138db7`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P3 | standards | scripts/tests/test_deprecated_citations.py:79 | – | A line with code and a trailing comment is checked bare as a whole, so an ID in a string before a trailing comment in a `scripts/tests/*.py` file would be reported. | open |
| R3-2 | P3 | standards | scripts/tests/test_deprecated_citations.py:81 | – | A Python file that does not parse returns no bare lines, where it fell back to `#` lines before; no test covers the fallback. | open |

Verdict: pass with remarks
