# Review record: 507-managed-copies

## Round 1 – 2026-12-10 – `2521b7e8`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | generator/factory/copies.py:36 | I, FR-001, FR-003 | Two sync errors – an entry that is its own source (`from` = `to`) and a path another output already generates – are in the code and docs/tech.md but not in FR-003, data-model.md or ADR-0098 point 3; the first narrows FR-001. | open |
| R1-2 | P1 | spec | generator/factory/copies.py:29 | FR-001 | "Exactly one" common `managed:` entry per listed path is not enforced: a duplicate `to` silently keeps the last source, and no test covers it. | open |
| R1-3 | P1 | spec | docs/runbooks/jira-overlay.md:115 | II | The runbook still calls core's workflow a byte copy kept equal by `test_tracker_sync_workflow.py`; after this change `factory sync` generates it and the test is gone. | open |
| R1-4 | P1 | standards | generator/factory/__init__.py:154 | II | No test covers the error for a listed copy whose path another output already generates, although docs/tech.md documents it. | open |
| R1-5 | P3 | spec | generator/tests/test_managed_copies.py:111 | AC US2/1 | The invalid-key tests call `sync()` only; neither the CLI's "invalid sources" line nor the path in the error is asserted. | open |
| R1-6 | P3 | standards | generator/factory/profile.py:347 | – | `copies.KEY` exists, yet `profile.py` and `__init__.py` spell "managed-copies" out again; one constant, defined in `profile.py`. | open |
| R1-7 | P3 | standards | scripts/tests/test_tracker_sync_workflow.py:139 | – | The regex needs a space after `managed-copies:`, so it fails if the profile's trailing comment goes. | open |
| R1-8 | P3 | standards | docs/adr/README.md:64 | – | The "Refined by" cell of ADR-0014 reads `|ADR-0098 |` without a space after the pipe. | open |

Verdict: blocked
