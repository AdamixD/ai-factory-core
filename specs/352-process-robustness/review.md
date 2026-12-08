# Review record: 352-process-robustness

## Round 1 – 2026-12-08 – `ae7d038`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | standards | generator/factory_init.py:68 | AC US3/1, AC US3/2 | The warning `factory_init.py` prints for a dirty core has no test: the tests call `dirty_warning()` and `init()` directly, never the command, so nothing proves one line for a dirty core and none for a clean one; plan 4 says `init()` prints it, the code prints it in `main()`. | fixed in `56c5bd5` |
| R1-2 | P2 | standards | scripts/factory_dashboard.py:746 | – | `history()` can raise `QuotedPath`, but the dashboard's `main` does not catch it: a quoted name ends `--json` / `--output` with a traceback, not a one-line error and exit 2 as in every other caller. | fixed in `56c5bd5` |
| R1-3 | P2 | spec | generator/tests/test_init.py:179 | AC US3/2 | AC US3/2 names `core-commit` of `.factory/ui.lock.json` too; `records()` checks only the profile, the lock and the manifest. | fixed in `56c5bd5` |
| R1-4 | P3 | standards | scripts/factory_dashboard.py:289 | – | The dashboard reaches `process_rules` through `status_rules.process_rules` instead of importing it. | fixed in `56c5bd5` |
| R1-5 | P3 | standards | generator/factory_init.py:68 | – | `main` and `init()` each call `core_commit`, so git runs twice and the printed and the recorded value come from separate reads. | carried: R2-2 |
| R1-6 | P3 | standards | scripts/tests/test_process_rules.py:99 | – | `repository()` is annotated `-> callable`, the builtin, not a type. | fixed in `56c5bd5` |
| R1-7 | P3 | spec | scripts/tests/test_factory_status.py:829 | AC US1/2 | The router test checks the lean path, not that the path is listed as written. | fixed in `56c5bd5` |
| R1-8 | P3 | spec | scripts/tests/test_check_contract.py:279 | AC US1/3 | The non-ASCII contract test covers `contracts/`, not `specs/<feature>/contracts/`. | fixed in `56c5bd5` |
| R1-9 | P3 | spec | scripts/ci/process_rules.py:19 | ADR-0065 | The docstring still names three copies outside the module, without `ci_scope.py`; T003 still says "the two standalone copies". | fixed in `56c5bd5` |
| R1-10 | P3 | spec | scripts/ci/review_summary.py:233 | plan.md | `review_summary.py` gains a `QuotedPath` handler that the plan and tasks do not name. | fixed in `56c5bd5` |

Verdict: blocked

## Round 2 – 2026-12-08 – `e069f78`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P1 | standards | scripts/factory_dashboard.py:746 | AC US2/1 | The dashboard's exit 2 with a `factory dashboard:` line for a quoted name has no test; removing the new `except` would fail none. | fixed in `bcfa871` |
| R2-2 | P3 | standards | generator/factory_init.py:68 | – | `main` and `init()` each call `core_commit`, so git runs twice and the printed and the recorded value come from separate reads. | carried: R3-1 |
| R2-3 | P3 | spec | scripts/factory_status.py:105 | plan.md | No test shows that core's profile has no `core_commit` key; the tests cover only product profiles. | fixed in `bcfa871` |
| R2-4 | P3 | standards | generator/tests/test_init.py:205 | – | `run_cli` imports `contextlib`, `io` and `factory_init` inside the method instead of at the top of the module. | fixed in `bcfa871` |

Verdict: blocked

## Round 3 – 2026-12-08 – `bcfa871`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P3 | standards | generator/factory_init.py:68 | – | `main` and `init()` each call `core_commit`, so git runs twice and the printed and the recorded value come from separate reads. | carried: R4-1 |

Verdict: pass with remarks

## Round 4 – 2026-12-08 – `917c3a1`

Kind: technical – ci: test_c_locale_decodes_utf8 failed on Ubuntu, where the C locale decodes the child's argv as ASCII with surrogate escapes

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R4-1 | P3 | standards | generator/factory_init.py:68 | – | `main` and `init()` each call `core_commit`, so git runs twice and the printed and the recorded value come from separate reads. | open |

Verdict: pass with remarks
