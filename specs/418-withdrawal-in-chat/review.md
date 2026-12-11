# Review record: 418-withdrawal-in-chat

## Round 1 – 2026-12-09 – `62d3bf1`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | skills/af-factory/references/withdrawal.md:31 | FR-009, AC US2/2 | The rows of a withdrawn story, task or epic reach `develop` through a `docs/` roadmap pull request, but nothing says which issue it uses; the withdrawn issue (and an epic's issue) is closed as not planned with the record, so the gate `withdrawn` and the merge train would stop a `docs/<N>-…` branch, and the flow cannot finish. | fixed in `3fb7c7e` |
| R1-2 | P1 | standards | scripts/factory_status.py:383 | FR-51, ADR-0082 | `read_withdrawn` falls back to the issue's own signals when the intake issue cannot be read, without a test, and the docstring says the unknown is named while nothing names it (`github.reason` stays silent). | fixed in `3fb7c7e` |
| R1-3 | P2 | spec | scripts/withdraw.py:119 | FR-006, SC-003 | "Merged into develop" is read from the 200 newest pull requests (core has more than 400): an older merged pull request of the work is missed silently and the withdrawal goes ahead; issues use another limit (500). | fixed in `3fb7c7e` |
| R1-4 | P2 | spec | scripts/withdraw.py:239 | FR-001, AC US3/5 | A handed-over intake gets the record even when one derived issue was refused for merged work; that issue still starts with `From #N`, so the rule then reads it as withdrawn and blocks its further branches, against "merged code wins". | fixed in `3fb7c7e` |
| R1-5 | P2 | spec | scripts/factory_status.py:333 | spec Edge Cases | `github.withdrawn` is read for a `sync/` branch too, so the router can raise `withdrawn` on a sync branch the merge train merges. | fixed in `3fb7c7e` |
| R1-6 | P2 | spec | specs/418-withdrawal-in-chat/tasks.md:52 | – | T022 (sync, the checks of `AGENTS.md`, the template smoke) is unchecked. | carried: R2-1 |
| R1-7 | P2 | standards | scripts/withdraw.py:107 | – | `GitHub.run` repeats the gh call of `withdrawal_rules.gh_json` without its guards: a timeout or a missing gh during `--yes` escapes with a traceback (exit 1, "refused") instead of exit 3 with what was done. | fixed in `3fb7c7e` |
| R1-8 | P2 | standards | scripts/withdraw.py:320 | – | `main` reports `KeyError`, `TypeError` and `AttributeError` as "cannot read" (exit 2), so a programming error looks like a GitHub read failure. | fixed in `3fb7c7e` |
| R1-9 | P3 | spec | scripts/factory_status.py:537 | plan "The router's state" | The step `withdrawn` is not named in the plan or in T004. | fixed in `3fb7c7e` |
| R1-10 | P3 | standards | scripts/tests/test_withdrawal_rules.py:170 | – | `test_reopened` sets `os.environ["PATH"]` by hand; `mock.patch.dict` is safer. | fixed in `3fb7c7e` |
| R1-11 | P3 | standards | scripts/tests/test_withdraw.py:147 | – | `test_done_and_ended_are_refused` runs the same command twice for the exit code and stderr. | fixed in `3fb7c7e` |

Verdict: blocked

## Round 2 – 2026-12-09 – `3fb7c7e`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P2 | spec | specs/418-withdrawal-in-chat/tasks.md:52 | – | T022 (sync, the checks of `AGENTS.md`, the template smoke) is still unchecked. | fixed in `7a20fe9` |
| R2-2 | P2 | spec | skills/af-intake/SKILL.md:90 | FR-010, AC US3/5, II | FR-010 and AC US3/5 now give a handed-over intake issue no record when a derived issue is refused; `af-intake` still says without a condition that the intake issue only gets the record. | fixed in `7a20fe9` |
| R2-3 | P2 | spec | skills/af-factory/SKILL.md:49 | spec Clarifications 2026-12-09 | The router sends every open issue that no roadmap item names (other than a Bug or a deferred-findings issue) to `af-roadmap`, so it would ask to plan the Task `Record the withdrawal of …` as a row, which the clarification exempts. | fixed in `7a20fe9` |
| R2-4 | P2 | standards | scripts/withdraw.py:276 | – | `record_task` never looks for an open Task of the same title: running `--yes` again before the roadmap pull request merges (a recovery or a repeat) opens a second Task, which `no-row` does not report; no test covers a repeated run. | fixed in `7a20fe9` |
| R2-5 | P3 | standards | scripts/withdraw.py:374 | – | The Task's number is parsed from the URL with the same expression twice, and when it is not a number `main` drops the whole "Next: af-roadmap …" hint; untested. | fixed in `7a20fe9` |
| R2-6 | P3 | standards | scripts/ci/check_consistency.py:52 | – | `WITHDRAWAL_PREFIX` repeats `withdraw.RECORD_TASK` as a second literal; nothing fails if they drift apart. | fixed in `7a20fe9` |

Verdict: pass with remarks

## Round 3 – 2026-12-09 – `7a20fe9`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass

## Round 4 – 2026-12-09 – `808ff0f`

Kind: technical – ci: CI Init smoke compared the router's offline `github` block with the old exact dict, without the keys `reopened` and `withdrawn`

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
