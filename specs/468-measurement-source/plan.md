# Implementation Plan: A pluggable measurement source for the execution record

**Branch**: `feat/468-measurement-source` | **Date**: 2026-12-10 | **Spec**: [spec.md](spec.md)

## Summary

A standard-library package `scripts/session_sources/` reads the local session records of each agent tool
through one adapter per tool (Claude Code, Copilot) into normalised sessions, and one aggregation turns the
sessions of a branch into a tool-neutral branch summary (models, tokens and requests, active and waiting
time, Spec Kit step starts, unattributed work, gaps). A command prints the summary as JSON. ADR-0095 records
the measurement source; US-20 builds the execution record on the summary.

## Technical Context

**Language/Version**: Python 3.11+ (`python3`, as the other scripts), standard library only (FR-009).

**Primary Dependencies**: none; `git` for the worktrees and the fork point.

**Storage**: reads `~/.claude/projects/` (or `$CLAUDE_CONFIG_DIR/projects/`) and `~/.copilot/session-state/`
(or `$COPILOT_HOME/session-state/`); writes nothing.

**Testing**: `unittest` (`python3 -m unittest discover -s scripts/tests -p 'test_*.py'`) on synthetic fixtures
under `scripts/tests/fixtures/session_sources/`.

**Target Platform**: macOS, Linux, Windows (Git Bash): paths through `pathlib`, no symlinks.

**Project Type**: a command-line tool and a library for US-20's script.

**Performance Goals**: a branch of a repository with a few hundred MB of Claude Code records is measured in
under a minute; records are streamed line by line and only the directories of the repository and its
worktrees are read.

**Constraints**: no content of a session leaves an adapter (FR-008); unknown is `null`, never `0` (FR-006).

**Scale/Scope**: two adapters, one aggregation, one command; about 600 lines of code and 400 of tests.

## Constitution Check

- I (spec-driven): full path, spec 468 with `spec.md`, `plan.md`, `tasks.md`.
- II (`docs/` living state): `docs/tech.md` gets a section, `docs/structure.md` the package,
  `docs/roadmap.md` T-68 done, the follow-up Task and US-20's note, `docs/adr/` ADR-0095 and its index row.
- III (IDs): ADR-0095 allocated by the coordinator; the follow-up's T- number likewise.
- IV (no fork of Spec Kit): no Spec Kit file touched.
- V (one source, two agents): the measurement covers both agent tools; no generated file is edited.
- VI (guardrails): no new `GR-` rule; GR-SEC-004 is honoured – the package reads no secret and prints no
  content.
- VII (decisions recorded): ADR-0095 `proposed`.
- VIII (English, attributed): yes; the fixtures are synthetic English data.

No violations. Re-checked after the design: unchanged.

## Design

| File | Change |
|---|---|
| `scripts/session_sources/model.py` | `Usage`, `Event`, `Session`, `Gap`, `Repo`, the `SessionSource` protocol and the registry of adapters ([data-model.md](data-model.md)) |
| `scripts/session_sources/claude_code.py` | the Claude Code adapter ([research.md](research.md) R1) |
| `scripts/session_sources/copilot.py` | the Copilot adapter in the assumed format ([research.md](research.md) R2) |
| `scripts/session_sources/aggregate.py` | attribution, time model, usage sums, step starts, unknowns → the branch summary |
| `scripts/session_sources/repo.py` | the repository's worktrees and the fork point from `git` |
| `scripts/session_sources/cli.py`, `__main__.py`, `__init__.py` | the command `python3 scripts/session_sources` and the package's public names |
| `scripts/tests/test_session_sources.py` | the scenarios of the spec on the fixtures, a third adapter (SC-003), the sentinel check (SC-004) |
| `scripts/tests/fixtures/session_sources/` | synthetic Claude Code records (two worktrees, a subagent, a session moving from `develop`) and synthetic Copilot records (assumed format) |
| `docs/adr/ADR-0095-…md`, `docs/adr/README.md` | the decision and its index row |
| `docs/tech.md`, `docs/structure.md` | a section "Session sources" and the package line |
| `docs/roadmap.md` | T-68 `done`; the follow-up Task row (E6); US-20's note names ADR-0095 |

Not touched: `skills/af-pr/`, `stacks/common/stack.yaml` (`managed:`), `specs/<feature>/usage.json` – US-20.

## Validation

| Scenario | Check | Result |
|---|---|---|
| US1/1–5 | `test_session_sources.py` `ClaudeCodeAdapter`, `Model` | pass (2026-12-10) |
| US2/1–3 | `test_session_sources.py` `CopilotAdapter`, `Attribution` | pass |
| US3/1 | `test_session_sources.py` `ThirdAdapter` | pass |
| SC-004 | `test_session_sources.py` `Command` (no `SENTINEL` in the output or the sessions) | pass |
| Acceptance of #468 | quickstart steps 1–3 (step 3 on this branch's own records: Claude Code `measured`, Copilot `unavailable`); script tests 1320 (27 skipped); `check_doc_ids`, `check_roadmap`, `check_sources`, `check_env_files`, `factory_sync --check`, `check_spec_artifacts`, `check_commits` | pass |

## Project Structure

### Documentation (this feature)

`specs/468-measurement-source/`: `spec.md`, `plan.md`, `research.md`, `data-model.md`, `quickstart.md`,
`tasks.md`, `review.md`, `checklists/requirements.md`. The command's output is specified in
`data-model.md` (no separate `contracts/`: the summary is not a file format; US-20 defines `usage.json`).

### Source Code

```text
scripts/session_sources/
├── __init__.py      public names
├── __main__.py      python3 scripts/session_sources
├── cli.py
├── model.py
├── repo.py
├── aggregate.py
├── claude_code.py
└── copilot.py
scripts/tests/
├── test_session_sources.py
└── fixtures/session_sources/{claude,copilot}/
```

## Complexity Tracking

None.
