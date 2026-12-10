# Review record: 509-greeting-from-analysis

## Round 1 – 2026-12-10 – `54571881`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | skills/af-factory/SKILL.md:67 | AC US1/2, FR-59, ADR-0099 | Step 4 puts "a red `develop`" and "a P0 or P1 bug" first, but the state has no `develop` CI result and no bug priority, and no test or eval covers the failing-`develop` half of AC US1/2. | open |
| R1-2 | P1 | spec | scripts/tests/test_factory_status.py:1473 | tasks.md T003, spec Edge Cases | T003 is done but the `Sync` class has no test for a missing `origin/develop` (fast-forward `skipped` with that reason). | open |
| R1-3 | P1 | standards | scripts/tests/test_factory_status.py:1737 | FR-007 (spec 509), AC US1/2, ADR-0099 | No test asserts the `Alarm:` lines of `--brief`, their place after `Sync:` or their absence from `Next:`; `test_work_pull_requests_and_alarms` asserts none. | open |
| R1-4 | P2 | standards | scripts/factory_status.py:1041 | ADR-0099 | `is_alarm()` recognises alarms by the wording of `next[].why` written in other functions; a rewording silently moves an alarm into `Next:`. | open |
| R1-5 | P2 | standards | scripts/factory_status.py:611 | ADR-0099 | A failed `git for-each-ref` becomes `local = {}`: `work.branches` reads as no work branches with no reason, unlike `read_cleanup`. | open |
| R1-6 | P2 | standards | scripts/factory_status.py:1062 | FR-007 (spec 509) | The `--brief` lines `Clean up:`, a detached worktree and a prunable worktree have no test of the text. | open |
| R1-7 | P2 | spec | skills/af-factory/references/status.md:31 | FR-006 | The new `sync` and `work` rows follow a blank line that ends the Keys table, so they render as paragraphs, not rows. | open |
| R1-8 | P2 | spec | policies/interaction/POLICY.md:39 | ADR-0099, FR-010 | GR-CHAT-002 opens a finished step's reply with "the path from `factory_status.py`", which the command does not print; ADR-0099's turn contract does not ask for it. | open |
| R1-9 | P2 | spec | specs/509-greeting-from-analysis/ | SC-001, ADR-0099 Confirmation | No run of the evals `pl-session-start-greeting` and `en-concrete-first-request` is recorded in the spec directory. | open |
| R1-10 | P3 | standards | scripts/factory_status.py:76 | – | `STAGE_GATES` is plural but holds one `blocks` value; `STAGE_BLOCK` says what it is. | open |
| R1-11 | P3 | standards | scripts/factory_status.py:607 | – | `read_work` sorts the open pull requests twice with the same key. | open |
| R1-12 | P3 | standards | scripts/tests/test_factory_status.py:1716 | – | `assertNotIn("P1", out.replace("US-", ""))` is hard to follow; the `Stage:` assertion already covers it. | open |
| R1-13 | P3 | spec | stacks/common/template/AGENTS.md:18 | ADR-0099, US-44 | The product template still says the router names the stage; US-44 plans the start rule in `AGENTS.md`. | open |
| R1-14 | P3 | spec | scripts/factory_status.py:618 | FR-005 | Branches are counted against their type's base (`origin/main` for `hotfix/`, else the local base without `origin/…`); the spec says `origin/develop`. | open |

Verdict: blocked
