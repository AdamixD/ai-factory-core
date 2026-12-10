# Review record: 509-greeting-from-analysis

## Round 1 – 2026-12-10 – `54571881`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | skills/af-factory/SKILL.md:67 | AC US1/2, FR-59, ADR-0099 | Step 4 puts "a red `develop`" and "a P0 or P1 bug" first, but the state has no `develop` CI result and no bug priority, and no test or eval covers the failing-`develop` half of AC US1/2. | fixed in `b44c74b8` |
| R1-2 | P1 | spec | scripts/tests/test_factory_status.py:1473 | tasks.md T003, spec Edge Cases | T003 is done but the `Sync` class has no test for a missing `origin/develop` (fast-forward `skipped` with that reason). | fixed in `45f53fc8` |
| R1-3 | P1 | standards | scripts/tests/test_factory_status.py:1737 | FR-007 (spec 509), AC US1/2, ADR-0099 | No test asserts the `Alarm:` lines of `--brief`, their place after `Sync:` or their absence from `Next:`; `test_work_pull_requests_and_alarms` asserts none. | fixed in `45f53fc8` |
| R1-4 | P2 | standards | scripts/factory_status.py:1041 | ADR-0099 | `is_alarm()` recognises alarms by the wording of `next[].why` written in other functions; a rewording silently moves an alarm into `Next:`. | fixed in `45f53fc8` |
| R1-5 | P2 | standards | scripts/factory_status.py:611 | ADR-0099 | A failed `git for-each-ref` becomes `local = {}`: `work.branches` reads as no work branches with no reason, unlike `read_cleanup`. | fixed in `45f53fc8` |
| R1-6 | P2 | standards | scripts/factory_status.py:1062 | FR-007 (spec 509) | The `--brief` lines `Clean up:`, a detached worktree and a prunable worktree have no test of the text. | fixed in `45f53fc8` |
| R1-7 | P2 | spec | skills/af-factory/references/status.md:31 | FR-006 | The new `sync` and `work` rows follow a blank line that ends the Keys table, so they render as paragraphs, not rows. | fixed in `b44c74b8` |
| R1-8 | P2 | spec | policies/interaction/POLICY.md:39 | ADR-0099, FR-010 | GR-CHAT-002 opens a finished step's reply with "the path from `factory_status.py`", which the command does not print; ADR-0099's turn contract does not ask for it. | fixed in `b44c74b8` |
| R1-9 | P2 | spec | specs/509-greeting-from-analysis/ | SC-001, ADR-0099 Confirmation | No run of the evals `pl-session-start-greeting` and `en-concrete-first-request` is recorded in the spec directory. | fixed in `8cc778a5` |
| R1-10 | P3 | standards | scripts/factory_status.py:76 | – | `STAGE_GATES` is plural but holds one `blocks` value; `STAGE_BLOCK` says what it is. | fixed in `45f53fc8` |
| R1-11 | P3 | standards | scripts/factory_status.py:607 | – | `read_work` sorts the open pull requests twice with the same key. | fixed in `45f53fc8` |
| R1-12 | P3 | standards | scripts/tests/test_factory_status.py:1716 | – | `assertNotIn("P1", out.replace("US-", ""))` is hard to follow; the `Stage:` assertion already covers it. | fixed in `45f53fc8` |
| R1-13 | P3 | spec | stacks/common/template/AGENTS.md:18 | ADR-0099, US-44 | The product template still says the router names the stage; US-44 plans the start rule in `AGENTS.md`. | fixed in `b44c74b8` |
| R1-14 | P3 | spec | scripts/factory_status.py:618 | FR-005 | Branches are counted against their type's base (`origin/main` for `hotfix/`, else the local base without `origin/…`); the spec says `origin/develop`. | fixed in `b44c74b8` |

Verdict: blocked

## Round 2 – 2026-12-10 – `8cc778a5`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P1 | standards | scripts/factory_status.py:648 | axis-standards (tests) | The new path where `read_work` cannot read the local branches (`branches`, `pull_requests` and `cleanup` `None` with a reason) has no test of the document or of `--brief`. | fixed in `9fe8a2d1` |
| R2-2 | P2 | standards | scripts/factory_status.py:649 | – | When the local branches cannot be read, the open pull requests read from GitHub are dropped too, `--brief` prints "Work on GitHub: not read" for a local git failure, and `status.md` does not say `branches` can be `null`. | fixed in `9fe8a2d1` |
| R2-3 | P2 | standards | skills/af-factory/evals/fixture.py:211 | – | `no_runs` reuses the stub's `tracker_runs` for `develop`'s runs, so "no tracker-sync workflow" becomes "no finished run" and an eval that sets tracker runs feeds them to `develop`'s checks too. | fixed in `9fe8a2d1` |
| R2-4 | P3 | standards | scripts/factory_status.py:1061 | – | `collect` lists the alarm steps of `next` itself instead of sharing `alarm_steps`, so the two can drift apart. | fixed in `9fe8a2d1` |
| R2-5 | P3 | spec | specs/509-greeting-from-analysis/plan.md:23 | plan.md (Primary Dependencies) | The plan names one more `gh pr list` call but not the `gh run list --branch develop` call of FR-012. | fixed in `9fe8a2d1` |

Verdict: blocked

## Round 3 – 2026-12-10 – `acc8f68c`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P2 | standards | dashboard/src/test/dashboard.fixture.json:1907 | GR-ERR-001 | The dashboard test's `gh` stub answers `run list` only with `--status`, so the develop `run list` crashes and the regenerated fixture holds `"reason": "gh run list: Traceback …"` as `develop`'s state; the stub should answer that call and the fixture be regenerated. | deferred: #529 |
| R3-2 | P3 | standards | scripts/tests/test_factory_status.py:724 | – | The edited expected-dict literals of `test_pr_offline` and `test_pr_list_error_makes_github_unavailable` put `"open_bugs": None,` on its own line at another indentation. | deferred: #529 |

Verdict: pass with remarks

## Round 4 – 2026-12-10 – `03ed8d74`

Kind: technical – ci: CI "Init smoke" asserted state schema 1 and the schema-1 `github` keys in the fresh product's state.

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R4-1 | P3 | spec | .github/workflows/ci.yml:457 | plan.md, tasks.md | The init smoke's state assertions had to follow schema 2, `github.develop`, the offline sync and the offline `work`, but neither `plan.md` nor `tasks.md` named `.github/workflows/ci.yml` or an init-smoke task. | deferred: #529 |

Verdict: pass with remarks
