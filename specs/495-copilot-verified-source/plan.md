# Implementation Plan: The Copilot session source verified on a real Copilot-harness session

**Branch**: `feat/495-copilot-verified-source` | **Date**: 2026-12-11 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/495-copilot-verified-source/spec.md` and the metadata-only skeleton
of one real VS Code Copilot-harness session (kit v3, outside the repository; [research.md](research.md)).

## Summary

The real record confirms the layout, the per-call usage fields and the cache accounting the assumed format
guessed, and shows what it lacked: `skill.invoked` marks both a slash command (`trigger: user-invoked`) and a
skill the model invokes (`agent-invoked`), and a subagent's lines carry `agentId`. So the Copilot adapter
(`scripts/session_sources/copilot.py`) is corrected to the verified shape and now **measures steps and the
subagent share** instead of reporting them unknown (grilling Q2–Q4), counts each call once by its `usageId`,
drops the two assumed variants that do not occur, and keeps shutdown totals only as a fallback. The synthetic
fixture is rebuilt to the verified shape, the tests follow, and the documentation names the checked versions.
Because Copilot steps become measured, CI `Review record` treats a Copilot session's unseen Spec Kit steps like
Claude Code's (failures, not warnings); the proposed ADR-0108, refining ADR-0107, says so (Q11).

## Technical Context

**Language/Version**: Python 3 (standard library only; the session sources are managed into products)

**Primary Dependencies**: none

**Storage**: reads files only (`events.jsonl`, `workspace.yaml`)

**Testing**: `unittest` (`scripts/tests/test_session_sources.py`, `test_execution_record.py`,
`test_record_rules.py`, `test_check_review_record.py`)

**Target Platform**: macOS, Linux and Windows (the maintainer's Copilot machine), where `af-pr` runs

**Project Type**: CLI scripts of core, managed into products

**Performance Goals**: a store of a few hundred sessions is read in seconds (unchanged)

**Constraints**: no session text in any output (FR-008); unknown, never zero or guessed (FR-38)

**Scale/Scope**: one adapter module, its fixture and tests, comments of two managed checks, one skill source,
four documents

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Check |
|---|---|
| I. Spec-driven | full path; every step invoked as its skill |
| II. `docs/` living state | `docs/tech.md`, `docs/structure.md`, the runbook updated in this pull request |
| III. Stable identifiers | cites FR-38, FR-64, ADR-0095, ADR-0106, ADR-0107; adds ADR-0108 (ID from the coordinator) |
| IV. No fork of Spec Kit | no Spec Kit file touched |
| V. One source, two agents | the `af-pr` change is made in `skills/af-pr/SKILL.md` and generated with `factory sync` |
| VI. Guardrails are checks | no rule changes; the step gate's check (FR-64) now sees Copilot steps |
| VII. Decisions recorded | ADR-0095's decision holds (Q1): More Information gets one factual line; ADR-0107 (accepted 2026-12-11) keeps its text, and the proposed ADR-0108 refines it for Copilot steps (coordinator update) |
| VIII. English, attributed | yes; the Polish kit stays outside the repository |

Result: pass (re-checked after Phase 1: pass).

## Project Structure

### Documentation (this feature)

```text
specs/495-copilot-verified-source/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/copilot-session-record.md
├── checklists/requirements.md
└── tasks.md            # /speckit-tasks
```

### Source Code (repository root)

```text
scripts/session_sources/copilot.py                     # the adapter (managed into products)
scripts/tests/fixtures/session_sources/copilot/        # synthetic sessions of the verified shape
scripts/tests/fixtures/session_sources/README.md
scripts/tests/test_session_sources.py                  # Copilot tests
scripts/ci/record_rules.py, scripts/ci/check_review_record.py   # comments: "Copilot today"
skills/af-pr/SKILL.md (+ generated copies via factory sync)       # "Copilot today"
docs/tech.md, docs/structure.md, docs/runbooks/copilot-harness-test.md
docs/adr/ADR-0095-…md (More Information), docs/adr/ADR-0108-…md (new, refines ADR-0107, via af-adr)
```

**Structure Decision**: the existing layout of spec 468; no new module.

## Design

1. **Adapter** (`copilot.py`, [data-model.md](data-model.md)):
   - `PER_CALL = ("session.usage_record",)`; `_call_usage` reads `data.usage` only (model, counts), returns the
     call's `usageId`.
   - a run-wide `seen` set of `usageId`s: a repeated id is not counted again (research R3).
   - `skill.invoked` → `Event(step=…)` with the step rule shared with the Claude Code adapter
     (`speckit-<s>` → `<s>`, `af-code-review` → `review`); the name pattern and `_step_name` move to `model.py`
     (or are imported from `claude_code.py`) so both adapters use one rule.
   - `agentId` on a line → kind `subagent`; `user.message` without it → `human`; activity types per R7.
   - remove `STEPS_REASON`, `SUBAGENTS_REASON` and every "(assumed format)" in reasons; reasons name the record
     facts.
   - docstring: the verified format and versions.
2. **Fixture** (synthetic, SENTINEL strings, field names, types and model names from the skeleton):
   - `c1` (worktree `w1`, `feat/9-demo`): `session.start` with context; prompts; per-call usage of two models
     (one main, one subagent with `agentId`); `skill.invoked` `speckit-plan` (user-invoked), `speckit-tasks`
     and `af-code-review` (agent-invoked), `af-factory` (no step); a `tool.execution_start` of a `view` (no
     step); a duplicate usage event (same `usageId`); a `session.shutdown` with totals (ignored).
   - `c2` (`w1`): only totals at shutdown (fallback).
   - `c3` (main checkout, no branch): prompts and agent events, no usage.
   - `c4` (outside the repository) and `c5` (`feat/10-other`, a usage event without cache counts).
   - READMEs: no "ASSUMED" label; say the shape is verified (versions).
3. **Tests**: rewrite `CopilotAdapter` for the new expectations: per-model main and subagent usage, requests,
   active and waiting time, steps (plan, tasks, review; none from `af-factory` or a file read), no `steps` or
   `subagents` gap, the shutdown fallback, the duplicate `usageId`, untimed and unreadable cases in the new
   shape, other branch and other repository, no `SENTINEL` in any output. The step-gate tests that use a
   Copilot tool with `steps: null` stay (they test the rule, not the adapter).
4. **Docs**: per research R11.

## Gate impact (FR-64, ADR-0107, ADR-0108)

A measured Copilot tool now has `steps` (an object, possibly empty) instead of `null`. Consequences:
- a Spec Kit step invoked in Copilot (slash or model) counts as invoked: Copilot features need no override;
- a Spec Kit step done by hand in a measured Copilot session fails CI `Review record`, like Claude Code's
  (before: a warning);
- `unverified` remains only for a tool whose records cannot show steps (none today).
The pull request says so; it is a stricter gate for products whose Copilot features relied on the warning
(ADR-0074 signal check: no managed path, policy, skill or capability goes; decided in the pull request with
`check_breaking.py`).

## Complexity Tracking

None.
