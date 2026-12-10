# Review record: 507-managed-copies

## Round 1 – 2026-12-10 – `2521b7e8`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | generator/factory/copies.py:36 | I, FR-001, FR-003 | Two sync errors – an entry that is its own source (`from` = `to`) and a path another output already generates – are in the code and docs/tech.md but not in FR-003, data-model.md or ADR-0098 point 3; the first narrows FR-001. | fixed in `4cf70e48` |
| R1-2 | P1 | spec | generator/factory/copies.py:29 | FR-001 | "Exactly one" common `managed:` entry per listed path is not enforced: a duplicate `to` silently keeps the last source, and no test covers it. | fixed in `4cf70e48` |
| R1-3 | P1 | spec | docs/runbooks/jira-overlay.md:115 | II | The runbook still calls core's workflow a byte copy kept equal by `test_tracker_sync_workflow.py`; after this change `factory sync` generates it and the test is gone. | fixed in `941b16d8` |
| R1-4 | P1 | standards | generator/factory/__init__.py:154 | II | No test covers the error for a listed copy whose path another output already generates, although docs/tech.md documents it. | fixed in `4cf70e48` |
| R1-5 | P3 | spec | generator/tests/test_managed_copies.py:111 | AC US2/1 | The invalid-key tests call `sync()` only; neither the CLI's "invalid sources" line nor the path in the error is asserted. | fixed in `4cf70e48` |
| R1-6 | P3 | standards | generator/factory/profile.py:347 | – | `copies.KEY` exists, yet `profile.py` and `__init__.py` spell "managed-copies" out again; one constant, defined in `profile.py`. | fixed in `4cf70e48` |
| R1-7 | P3 | standards | scripts/tests/test_tracker_sync_workflow.py:139 | – | The regex needs a space after `managed-copies:`, so it fails if the profile's trailing comment goes. | fixed in `4cf70e48` |
| R1-8 | P3 | standards | docs/adr/README.md:64 | – | The "Refined by" cell of ADR-0014 has no space between the column separator and `ADR-0098`. | fixed in `4cf70e48` |

Verdict: blocked

## Round 2 – 2026-12-10 – `941b16d8`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass

## Round 3 – 2026-12-10 – `fdc91a9b`

Kind: technical – ci: CI Shell scripts failed in test_update_branch.sh, whose own roadmap rows T-80 to T-82 collided with this branch's real T-80

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P3 | spec | scripts/tests/test_update_branch.sh:31 | – | plan.md and tasks.md do not name the changed test; T014's `git diff --stat origin/develop -- stacks/ scripts/` now shows three test files, not two (FR-009 still holds). | deferred: #519 |
| R3-2 | P3 | standards | scripts/tests/test_update_branch.sh:31 | – | The comment says the test's rows "never collide with real items", but the fixed IDs T-980 to T-982, T-990 and T-991 only make a collision unlikely. | deferred: #519 |

Verdict: pass with remarks
