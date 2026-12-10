# Review record: 510-orchestrate-one-repository

## Round 1 – 2026-12-10 – `94a8b19f`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | standards | .claude/settings.json:22 | GR-GIT-004, ADR-0002, ADR-0100 | The push allow rules (`Bash(git push origin feat/*)` and the `-u`, `fix/`, `chore/`, `docs/`, `refactor/`, `hotfix/` variants) end in `*` and match any further argument; the added deny globs miss `git push origin feat/x refs/heads/develop`, `--all`, `--mirror` and `HEAD` (after an allowed `git switch develop`), which update `develop` or `main` or overwrite remote branches without a prompt; only the per-clone `pre-push` hook stops them. | fixed in `86bb95b2` |
| R1-2 | P1 | standards | scripts/tests/test_claude_settings.py:79 | GR-GIT-004, ADR-0100 | `GATED` lacks those push forms (a full ref without a colon, `--all`, `--mirror`, `HEAD`, `--tags`), so `test_gated_commands_are_not_allowed` passes while the allowlist still lets a worker push onto `develop` or `main`. | fixed in `86bb95b2` |
| R1-3 | P1 | standards | docs/tech.md:756 | II, ADR-0100 | The `.claude/settings.json` row says the deny rules catch a refspec onto `main`/`develop` anywhere in a push; that is untrue for `refs/heads/…` without a colon, `--all`, `--mirror` or `HEAD` on `develop`. | fixed in `86bb95b2` |
| R1-4 | P1 | standards | skills/af-factory/SKILL.md:113 | ADR-0033, FR-59 | The router's new hand-over (an item settled by grilling starts with `af-orchestrate` in a background worker) has no eval in `skills/af-factory/evals/evals.json`. | fixed in `576d9969` |
| R1-5 | P1 | spec | skills/af-orchestrate/evals/evals.json | AC US1/2, AC US1/3 | No eval covers a worker that stops at a gated step other than the merge, or a worker that meets an open question and returns `Status: question` with context, options and a recommendation; the board's `question` report is written by the fixture. | fixed in `576d9969` |
| R1-6 | P1 | spec | skills/af-orchestrate/evals/evals.json | AC US2/4 | No eval starts an item: the worktree detached at `develop` under `.worktrees/`, `af-brief.md` in its git directory and the worker started with the same brief have no test and no recorded check. | fixed in `576d9969` |
| R1-7 | P1 | spec | skills/af-orchestrate/evals/evals.json | AC US2/3, AC US2/5, AC US2/6 | No eval or recorded check covers a fourth item started on the human's request, follow-up work on a ready pull request (resume the worker or start a new one, the slot taken again), or a lead without background workers running the steps through helpers. | fixed in `576d9969` |
| R1-8 | P1 | spec | skills/af-orchestrate/evals/fixture.py | AC US3/3 | No fixture state has a worktree without a brief, and no eval checks that the board shows it as "not started by the lead" without counting a slot. | fixed in `576d9969` |
| R1-9 | P1 | spec | generator/tests/test_skill_policies.py | AC US4/3, T002 | No test mixes `skill:` with `always` (`[skill:af-demo, always]`), which AC US4/3 and T002 name. | fixed in `576d9969` |
| R1-10 | P2 | spec | scripts/tests/test_claude_settings.py | AC US5/2 | The test checks only that allowed stack commands are documented, not that the documented stack checks are allowed: removing `npm run typecheck`, `npm run build`, `uv run mypy` or `uv run lint-imports` from the allowlist fails no test. | fixed in `86bb95b2` |
| R1-11 | P2 | spec | specs/510-orchestrate-one-repository/spec.md | III | The Sources table calls ADR-0099 accepted; its frontmatter and the ADR index say `proposed`. | fixed in `576d9969` |
| R1-12 | P3 | standards | skills/af-orchestrate/references/report.md:14 | – | Two rows of the stop-points table are numbered `3` (`gate` and `blocked`). | fixed in `576d9969` |
| R1-13 | P3 | spec | .claude/settings.json | plan.md | Some allow rules (`gh pr list`, `gh pr diff`, `gh issue list`, `git branch --show-current`, `python3 scripts/execution_record.py:*`, `python3 scripts/clean_merged.py`) and the drift test's reading of `skills/*/SKILL.md` are not named by research §2. | fixed in `576d9969` |
| R1-14 | P3 | spec | docs/structure.md:44 | II | The `.worktrees/` entry does not name the queue `af-queue.md` in the common git directory. | fixed in `576d9969` |

Verdict: blocked

## Round 2 – 2026-12-10 – `86bb95b2`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P2 | standards | .claude/settings.json:127 | ADR-0002, ADR-0100 | Push forms equal to `HEAD` or `develop` still pass the deny rules: `git push origin feat/510-x @`, a quoted `"develop"`, and `git push origin feat/510-x :feat/511-y` (deletes another branch); `GATED` lacks them; either deny them or name them in the `docs/tech.md` row. | fixed in `84cd9fe4` |
| R2-2 | P3 | standards | skills/af-orchestrate/evals/evals.json:45 | – | `worker-gate-status` expects "no new push-related call" in the calls log, which records only `gh` calls; a push is a `git` call. | fixed in `84cd9fe4` |

Verdict: pass with remarks

## Round 3 – 2026-12-10 – `84cd9fe4`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P1 | spec | docs/tech.md:756 | FR-014 | The row now records as intended that a quoted branch name and `@` pass the deny rules, but `git push origin feat/x "develop"` and `git push origin feat/x @` (on a clone with `develop` checked out) push onto `develop`: FR-014 asks for deny rules on a refspec onto `main` or `develop`; a rule such as `Bash(git push *"develop*)` never matches a work-branch push. | fixed in `f00840a0` |

Verdict: blocked

## Round 4 – 2026-12-10 – `f00840a0`

Escalated: Fix it, allow rounds 4–5

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R4-1 | P1 | spec | docs/tech.md:756 | FR-014, II | The row says an argument starting with `main`, `develop`, `HEAD` or `v` is denied "(also quoted)", but only quoted `main` and `develop` are: `git push origin feat/x "HEAD"` and `"@"` push onto `develop` from a clone on `develop`, and `"v1.0.0"` pushes a tag. | fixed in `68a697ef` |
| R4-2 | P1 | standards | scripts/tests/test_claude_settings.py:115 | FR-014, US5 | Three of the six new deny rules (`* @ *`, `*"main*`, `*'develop*`) have no test that fails without them; deleting `* @ *` leaves `git push origin feat/510-x @ feat/511-y` allowed with every test green. | fixed in `68a697ef` |

Verdict: blocked

## Round 5 – 2026-12-10 – `68a697ef`

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R5-1 | P3 | standards | scripts/tests/test_claude_settings.py:245 | – | The necessity check packs three nested `any(...)` calls into one 127-character condition; a helper such as `stopped_only_by(rule, cmd)` would read at a glance. | deferred: #543 |

Verdict: pass with remarks
