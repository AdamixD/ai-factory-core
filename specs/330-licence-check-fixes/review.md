# Review record: 330-licence-check-fixes

## Round 1 – 2026-12-08 – `436c3ea`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | standards | stacks/fastapi/managed/api/tests/test_check_licenses.py:80 | FR-003 | No test covers a duplicate entry, an invalid TOML file, a non-array `exception`, or the edge case of a package without licence metadata that has an exception. | fixed in `de27984` |
| R1-2 | P2 | spec | docs/runbooks/product-sync.md:82 | FR-005, II | The v0.2.x check carried the certifi exception. After the takeover, a product without `api/licence-exceptions.toml` fails the gate; the runbook must say that every v0.2.x product adds the file with core's certifi entry in the same sync pull request. | fixed in `de27984` |
| R1-3 | P3 | standards | stacks/fastapi/managed/api/tests/test_check_licenses.py:117 | – | `test_the_template_exceptions_file_is_valid` reads the product's own file in a product, and its `https://` assertion repeats what `load_exceptions` enforces. | fixed in `de27984` |

Verdict: blocked

## Round 2 – 2026-12-08 – `de27984`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P3 | standards | stacks/fastapi/managed/api/tests/test_check_licenses.py:107 | – | No assertion covers an array entry that is not a table (`exception = ["x"]`, "exception N is not a table"). | open |

Verdict: pass with remarks
