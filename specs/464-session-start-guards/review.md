# Review record: 464-session-start-guards

## Round 1 – 2026-12-10 – `c808b9e0`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | specs/464-session-start-guards/spec.md:78 | AC US1/1, AC US1/3, AC US5/1 | No test or init-smoke assertion checks that core's `AGENTS.md` and `stacks/common/agents-block.md` (and so a product's `AGENTS.md`) hold the start rule, `/af-factory`, "menu" and the POSIX and PowerShell forms of the `SPECKIT_PYTHON_EXECUTABLE` rule; only the "menu" eval exists. | fixed in `334d5d0d` |
| R1-2 | P1 | spec | docs/tech.md:7 | II | The "Agents" row still says `factory sync` generates `.github/instructions`, `.github/skills` and `.github/agents` for Copilot: no ADR-0103 condition and no `.github/hooks/af-*`. | fixed in `334d5d0d` |
| R1-3 | P2 | standards | scripts/hooks/agent_guard.py:265 | ADR-0088 | `config_hooks_path` keeps the values of `git config` options and ignores its subcommands, so `git config --file .git/config core.hooksPath /tmp`, `git config --type path core.hooksPath /tmp` and `git config set core.hooksPath /tmp` pass the `hooks-path` rule; the contract table test has no row for them. | fixed in `334d5d0d` |
| R1-4 | P3 | standards | generator/tests/test_copilot.py:107 | – | In `test_domain_without_globs_gets_no_file` the call `self.claude_rule("logging")` is dead: the next lines set the profile and sync again. | fixed in `334d5d0d` |
| R1-5 | P3 | standards | scripts/factory_status.py:1606 | – | `hook_main` repeats `main`'s sequence (chdir, the repository and profile guard, `sync`, `collect`); a shared helper would keep the two paths from drifting. | fixed in `334d5d0d` |
| R1-6 | P3 | spec | generator/factory_sync.py:18 | plan.md (Source Code) | The module docstring lists the Copilot outputs without the ADR-0103 condition and without `.github/hooks/af-*`. | fixed in `334d5d0d` |
| R1-7 | P3 | spec | scripts/hooks/agent_guard.py:315 | data-model.md (GuardDecision) | The data model gives the deny reason as `"<rule id>: <reason> (command: …)"`, the guard prints `"agent guard, rule <id>: <reason> (command: …)"`. | fixed in `334d5d0d` |
| R1-8 | P3 | spec | scripts/hooks/agent_guard.py:144 | FR-008, SC-002 | git accepts unique abbreviations of long options (`--forc`, `--no-verif`, `--force-with-l`); the guard matches only exact long options. | fixed in `334d5d0d` |
| R1-9 | P3 | spec | generator/tests/test_product_sync.py:1034 | plan.md, tasks.md | The changed test serves FR-007 and FR-013, but plan.md and tasks.md do not name it. | fixed in `334d5d0d` |
| R1-10 | P3 | spec | docs/tech.md:791 | FR-011 | The `.claude/settings.json` row says `permissions.deny` denies "`core.hooksPath` overrides"; its globs cover `-c`/`--config-env` and `--unset`, not `git config core.hooksPath <other value>`. | carried: R2-2 |

Verdict: blocked

## Round 2 – 2026-12-10 – `334d5d0d`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P1 | spec | scripts/factory_status.py:1626 | ADR-0056 (user-visible defect) | Moving `os.chdir` into `read_state()` broke the "cannot enter" path: a missing root raises `FileNotFoundError` (filename `<root>`), which the earlier `except FileNotFoundError` re-raises, so `--root /missing` ends in a traceback instead of `cannot enter …` and exit 2; and the new `except OSError` labels any other `OSError` of sync or collect as "cannot enter <root>". No test covers the path. | fixed in `137acc93` |
| R2-2 | P3 | spec | docs/tech.md:789 | FR-011 | The `.claude/settings.json` row says `core.hooksPath` is denied when "unset", but the deny rules cover only `git config --unset core.hooksPath…`, not `--unset-all` or `git config unset core.hooksPath`. | fixed in `137acc93` |
| R2-3 | P3 | standards | scripts/hooks/agent_guard.py:304 | – | `config_hooks_path` reads a value pattern of the read-only forms (`git config --get core.hooksPath <pattern>`, `--get-all`, `--get-regexp`) as a value being set and denies them. | fixed in `137acc93` |

Verdict: blocked

## Round 3 – 2026-12-10 – `137acc93`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P3 | standards | scripts/hooks/agent_guard.py:51 | – | `CONFIG_READ` is described as the read-only option forms of `git config`, but also holds `--show-origin`, `--show-scope` and `--name-only`, display modifiers that its only use subtracts again: dead members that make the name and comment misleading. | deferred: #560 |

Verdict: pass with remarks

## Round 4 – 2026-12-10 – `e651877b`

Kind: technical – base merge: merging develop `5704789b` (#558 US-49, #559 T-83) conflicted in `docs/GLOSSARY.md`, where both sides appended rows; both kept.

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R4-1 | P1 | spec | skills/af-setup/references/steps.md:22 | FR-61, GR-GIT-004, ADR-0042, ADR-0088 | The merged `af-setup` (US-49) has the agent run the bootstrap's first push, `git push -u origin develop main`, which `pre-push` allows only as the creation of both branches (GR-GIT-004); the guard's `push-protected` rule has no creation exception, so it denies the push in both formats with a reason ("only through a pull request and the merge train") that contradicts that exception, and `.github/hooks/af-guard.json` extends the block to Copilot. | fixed in `43503b32` |

Verdict: blocked

## Round 5 – 2026-12-10 – `d7a15055`

Escalated: Napraw tu (zalecane)

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R5-1 | P2 | spec | scripts/hooks/agent_guard.py:148 | FR-008, ADR-0088 | `Context.creates` takes a missing remote-tracking ref for a creation, so where the local refs do not mirror the remote (a `--single-branch` clone of a work branch, a remote never fetched, a narrow fetch refspec) a push to an existing `develop` or `main` passes the guard, and it checks `origin` when the push goes to a `pushRemote`/`pushDefault`; `docs/tech.md:791` says "as in `pre-push`", which overstates it (`pre-push` stays the backstop). | deferred: #560 |
| R5-2 | P3 | standards | scripts/hooks/agent_guard.py:149 | – | The docstring of `Context.creates` says "Unknown → False", but a failing `rev-parse` (an error, a timeout) also makes it return True – the fail-open case the docstring does not describe. | deferred: #560 |

Verdict: pass with remarks

## Round 6 – 2026-12-10 – `ca5be865`

Kind: technical – base merge: merging develop `8da21de7` (#563 US-51) conflicted in `docs/tech.md`, where the section "Session start and the agent guard" precedes develop's renamed heading "Dashboard contract (…, ADR-0106)"; both kept, develop's heading wins.

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass

