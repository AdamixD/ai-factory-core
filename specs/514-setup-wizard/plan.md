# Implementation Plan: The setup wizard `af-setup`

**Branch**: `feat/514-setup-wizard` | **Date**: 2026-12-10 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/514-setup-wizard/spec.md`

## Summary

A new org skill `skills/af-setup/` (no `metadata.scope`, so core and every product get it) with two entries:
*new product* (core only: interview → `factory init --answers` → `gh repo create` → the bootstrap runbook →
hand-over) and *resume* (any repository: the setup list of `factory_status.py --json`, from its first `todo`
step). Its three references hold the interview with GR-SET-001, the human-only step with GR-SET-002, and a
table of the seven setup steps (runbook section, one action, check). The skill is prose for the agent; the
facts come from the state script (US-48) and `factory init` (US-47), which this change does not touch. Evals
run in fixtures built on the af-factory fixture, with a `gh` wrapper that answers the setup reads per state.
The router gets one path row; `docs/tech.md` and `docs/GLOSSARY.md` name the skill; the generator writes the
copies under `.claude/skills/` and `.github/skills/`.

## Technical Context

**Language/Version**: Markdown (the skill, its references); Python 3.11+ standard library (the eval fixture)

**Primary Dependencies**: `scripts/factory_status.py` (schema 3, `setup`), `generator/factory_init.py`
(`--answers`), `gh`; the generator `uv run generator/factory_sync.py` (skills-ref 0.1.1 validates the skill)

**Storage**: files only; the answers file is temporary, outside both repositories

**Testing**: `factory_sync.py --check`; the generator tests; the fixture built once per state and the state
script run in it (setup list as the eval expects); the skill's evals are graded by a reader (as for
af-factory, af-orchestrate)

**Target Platform**: Claude Code and GitHub Copilot (one source, two targets; constitution V)

**Project Type**: process skill of the factory (core repository)

**Performance Goals**: none beyond the state script's (at most 13 `gh` calls for the setup list)

**Constraints**: no runbook text copied (ADR-0101 driver "one source of truth"); no secret value in the chat
(GR-CHAT-006); every outward-facing action after a yes in the human's session (ADR-0100); tool-neutral wording
(no Claude-only tool names in the skill)

**Scale/Scope**: one skill (`SKILL.md` + 3 references), one fixture with 3 states, 3+ evals, one router row,
two doc lines, one glossary row, roadmap row, possibly FR-61's status

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Check | Result |
|---|---|---|
| I. Spec-driven | full path: spec, clarify, plan, tasks, analyze, implement; branch `feat/514-setup-wizard` | pass |
| II. `docs/` is the living state | `docs/tech.md` (skills table, setup section), `docs/GLOSSARY.md`, `docs/roadmap.md` US-49, FR-61 status if met – in this pull request | pass |
| III. Stable IDs | GR-SET-001 and GR-SET-002 in a new domain `setup` (review R1-1; the draft IDs GR-CHAT-005 and GR-CHAT-007 stay unused); no new FR/ADR | pass |
| IV. No fork of Spec Kit | nothing under `.specify/` changes | pass |
| V. One source, two agents | the skill is authored in `skills/af-setup/`; `.claude/skills/af-setup/` and `.github/skills/af-setup/` are generated | pass |
| VI. Guardrails are checks | GR-SET-001 and GR-SET-002 are `SHOULD`, in the skill-scoped policy `policies/setup` (review R1-1): no `MUST` without a check | pass |
| VII. Decisions recorded | ADR-0101 (accepted) covers the design; no new decision | pass |
| VIII. English | the skill and docs in English; the eval prompts are Polish data (as af-factory's) | pass |

## Project Structure

### Documentation (this feature)

```text
specs/514-setup-wizard/
├── plan.md              # this file
├── research.md          # Phase 0
├── data-model.md        # Phase 1: setup list (read), answers file, profile additions, fixture states
├── quickstart.md        # Phase 1: how to validate
├── contracts/
│   ├── skill.md         # the skill's entries, steps, references and what each reply must hold
│   └── fixture.md       # the eval fixture's CLI and the gh wrapper's answers per state
├── checklists/requirements.md
└── tasks.md             # /speckit-tasks
```

### Source Code (repository root)

```text
skills/af-setup/
├── SKILL.md                     # entries (new product, resume), steps, gotchas, "Approval and workers"
├── references/
│   ├── interview.md             # parameters, offered values, validation, rounds, table; GR-SET-001
│   ├── human-step.md            # one link, one action, the check, skip for now, secrets; GR-SET-002
│   └── steps.md                 # per setup step id and per bootstrap step: runbook section, action, check
└── evals/
    ├── evals.json               # resumed run, Jira token, new product in core (+ skip, green base)
    └── fixture.py               # states resume, jira, core-new; gh wrapper over the af-factory fixture
policies/setup/POLICY.md                # GR-SET-001, GR-SET-002 (skill-scoped; review R1-1)
skills/af-factory/references/paths.md   # one row: "set up a new product" (core) → af-setup
.claude/skills/af-setup/, .github/skills/af-setup/   # generated by factory_sync.py
docs/tech.md, docs/GLOSSARY.md, docs/roadmap.md, docs/requirements/requirements.md (FR-61 if met)
```

**Structure Decision**: the layout of the other org skills with evals (`af-factory`, `af-orchestrate`): a
`SKILL.md`, `references/` loaded on demand, `evals/` with `evals.json` and a `fixture.py` (the generator does not
copy `evals/`).

## Phase 0 and Phase 1

- [research.md](research.md): R1–R8 (how the state is read, the runbook anchors, the bootstrap of a product
  in step `bootstrap`, the App link, the fixture approach, approvals, tool neutrality, FR-61's criterion).
- [data-model.md](data-model.md), [contracts/skill.md](contracts/skill.md),
  [contracts/fixture.md](contracts/fixture.md), [quickstart.md](quickstart.md).

### Constitution re-check after design

Unchanged: all pass. The fixture is eval support (like af-orchestrate's), not shipped (the generator skips
`evals/`).

## Complexity Tracking

None.
