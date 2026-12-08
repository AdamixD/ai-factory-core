# Review record: 352-process-robustness

## Round 1 – 2026-12-08 – `ae7d038`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | standards | generator/factory_init.py:68 | AC US3/1, AC US3/2 | The warning `factory_init.py` prints for a dirty core has no test: the tests call `dirty_warning()` and `init()` directly, never the command, so nothing proves one line for a dirty core and none for a clean one; plan 4 says `init()` prints it, the code prints it in `main()`. | open |
| R1-2 | P2 | standards | scripts/factory_dashboard.py:746 | – | `history()` can raise `QuotedPath`, but the dashboard's `main` does not catch it: a quoted name ends `--json` / `--output` with a traceback, not a one-line error and exit 2 as in every other caller. | open |
| R1-3 | P2 | spec | generator/tests/test_init.py:179 | AC US3/2 | AC US3/2 names `core-commit` of `.factory/ui.lock.json` too; `records()` checks only the profile, the lock and the manifest. | open |
| R1-4 | P3 | standards | scripts/factory_dashboard.py:289 | – | The dashboard reaches `process_rules` through `status_rules.process_rules` instead of importing it. | open |
| R1-5 | P3 | standards | generator/factory_init.py:68 | – | `main` and `init()` each call `core_commit`, so git runs twice and the printed and the recorded value come from separate reads. | open |
| R1-6 | P3 | standards | scripts/tests/test_process_rules.py:99 | – | `repository()` is annotated `-> callable`, the builtin, not a type. | open |
| R1-7 | P3 | spec | scripts/tests/test_factory_status.py:829 | AC US1/2 | The router test checks the lean path, not that the path is listed as written. | open |
| R1-8 | P3 | spec | scripts/tests/test_check_contract.py:279 | AC US1/3 | The non-ASCII contract test covers `contracts/`, not `specs/<feature>/contracts/`. | open |
| R1-9 | P3 | spec | scripts/ci/process_rules.py:19 | ADR-0065 | The docstring still names three copies outside the module, without `ci_scope.py`; T003 still says "the two standalone copies". | open |
| R1-10 | P3 | spec | scripts/ci/review_summary.py:233 | plan.md | `review_summary.py` gains a `QuotedPath` handler that the plan and tasks do not name. | open |

Verdict: blocked
