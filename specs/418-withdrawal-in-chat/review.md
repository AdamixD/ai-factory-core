# Review record: 418-withdrawal-in-chat

## Round 1 – 2026-12-09 – `62d3bf1`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | skills/af-factory/references/withdrawal.md:31 | FR-009, AC US2/2 | The rows of a withdrawn story, task or epic reach `develop` through a `docs/` roadmap pull request, but nothing says which issue it uses; the withdrawn issue (and an epic's issue) is closed as not planned with the record, so the gate `withdrawn` and the merge train would stop a `docs/<N>-…` branch, and the flow cannot finish. | open |
| R1-2 | P1 | standards | scripts/factory_status.py:383 | FR-51, ADR-0082 | `read_withdrawn` falls back to the issue's own signals when the intake issue cannot be read, without a test, and the docstring says the unknown is named while nothing names it (`github.reason` stays silent). | open |
| R1-3 | P2 | spec | scripts/withdraw.py:119 | FR-006, SC-003 | "Merged into develop" is read from the 200 newest pull requests (core has more than 400): an older merged pull request of the work is missed silently and the withdrawal goes ahead; issues use another limit (500). | open |
| R1-4 | P2 | spec | scripts/withdraw.py:239 | FR-001, AC US3/5 | A handed-over intake gets the record even when one derived issue was refused for merged work; that issue still starts with `From #N`, so the rule then reads it as withdrawn and blocks its further branches, against "merged code wins". | open |
| R1-5 | P2 | spec | scripts/factory_status.py:333 | spec Edge Cases | `github.withdrawn` is read for a `sync/` branch too, so the router can raise `withdrawn` on a sync branch the merge train merges. | open |
| R1-6 | P2 | spec | specs/418-withdrawal-in-chat/tasks.md:52 | – | T022 (sync, the checks of `AGENTS.md`, the template smoke) is unchecked. | open |
| R1-7 | P2 | standards | scripts/withdraw.py:107 | – | `GitHub.run` repeats the gh call of `withdrawal_rules.gh_json` without its guards: a timeout or a missing gh during `--yes` escapes with a traceback (exit 1, "refused") instead of exit 3 with what was done. | open |
| R1-8 | P2 | standards | scripts/withdraw.py:320 | – | `main` reports `KeyError`, `TypeError` and `AttributeError` as "cannot read" (exit 2), so a programming error looks like a GitHub read failure. | open |
| R1-9 | P3 | spec | scripts/factory_status.py:537 | plan "The router's state" | The step `withdrawn` is not named in the plan or in T004. | open |
| R1-10 | P3 | standards | scripts/tests/test_withdrawal_rules.py:170 | – | `test_reopened` sets `os.environ["PATH"]` by hand; `mock.patch.dict` is safer. | open |
| R1-11 | P3 | standards | scripts/tests/test_withdraw.py:147 | – | `test_done_and_ended_are_refused` runs the same command twice for the exit code and stderr. | open |

Verdict: blocked
