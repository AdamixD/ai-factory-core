# Implementation Plan: The setup list in the repository state (#513)

**Branch**: `feat/513-setup-list` | **Date**: 2026-12-10 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/513-setup-list/spec.md`

## Summary

`scripts/factory_status.py` gains a `setup` section: seven setup steps in walking order, each with its state,
actor, check, runbook section and reason, decided from the profile, the working tree and GitHub. GitHub's facts
are read inside `read_github` and carried on `GitHubFacts` (like `pulls`), so the dashboard's cached reader
covers them. A gate `setup-incomplete` (blocks `new-work`) closes while a step is `todo`; on `develop` or `main`
the first `next` entry after the alarms resumes the setup (`af-setup` when installed, else the runbook). The
document moves to schema 3; `--brief` gets one setup line; the dashboard contract, its TypeScript type and the
CI init smoke follow. `skills/af-factory/references/status.md` (and its generated copies), `docs/tech.md` and the
roadmap row follow in the same change.

## Technical Context

**Language/Version**: Python 3.11+ standard library (the state command, a managed copy in products);
TypeScript and JSON Schema for the dashboard contract.

**Primary Dependencies**: `gh` (`repo view`, `api graphql`, `api` for policies, rulesets, environments and
contents, `variable list`, `secret list`, `run list`, `run view`); the profile `.factory/factory.yaml` and the
lock `.factory/factory.lock`; `.github/workflows/*.yml`.

**Storage**: N/A (the document is printed).

**Testing**: `unittest` in `scripts/tests/test_factory_status.py` with the existing `gh` stub extended by the
setup calls; dashboard `npm test`, `typecheck` and the contract check; the CI init smoke step.

**Target Platform**: macOS and Linux developer machines, CI (Ubuntu), products through the managed copy.

**Project Type**: CLI tool of a developer process.

**Performance Goals**: at most 13 extra `gh` calls per online run plus one per active Actions policy and active
branch ruleset (SC-003, research R3); none offline; none for a step decided by the profile or the repository.

**Constraints**: deterministic output for the same repository and GitHub answers; unknown never closes a gate;
no write; secret and variable values are never read (names only, GR-SEC-004).

**Scale/Scope**: seven steps; at most 10 `Product sync` runs scanned and 5 of their job lists read.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Check | Result |
|---|---|---|
| I Spec-driven | full path: spec, plan, tasks in `specs/513-setup-list/` | pass |
| II `docs/` living state | `skills/af-factory/references/status.md` (+ generated copies), `docs/tech.md` (factory status section, profile key), `docs/GLOSSARY.md` (append if "setup list" is missing), roadmap US-48 `done` in this change | pass (tasks) |
| III Stable IDs | cites FR-60, FR-61, ADR-0101 and the accepted ADRs; no new FR, ADR or CR | pass |
| IV No fork of Spec Kit | nothing under `.specify/` changes | pass |
| V One source, two agents | `status.md` is edited in `skills/af-factory/references/`; `factory sync` regenerates `.claude/` and `.github/` copies | pass |
| VI Guardrails are checks | no policy or rule changes | pass |
| VII Decisions recorded | ADR-0101 (proposed) covers the decision; no status change | pass |
| VIII English, attributed | all artefacts in English | pass |

Post-design re-check: unchanged (no new dependency, no new policy, no generated file edited by hand).

## Project Structure

### Documentation (this feature)

```text
specs/513-setup-list/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── setup-section.md
├── checklists/requirements.md
└── tasks.md              # /speckit-tasks
```

### Source Code (repository root)

```text
scripts/
├── factory_status.py               # setup facts (read_github), compute_setup, gate, next, brief, schema 3
├── tests/test_factory_status.py    # gh stub: setup calls; tests per step and state, gate, next, brief
└── tests/test_factory_dashboard.py # its gh stub and graphql count meet the setup reads (fixture without the gate)
skills/af-factory/references/status.md   # schema 3, `setup`, gate, next, brief (source)
.claude/skills/af-factory/references/status.md, .github/skills/af-factory/references/status.md   # generated
dashboard/
├── dashboard.schema.json           # status.schema const 3, `setup` required
└── src/domain/dashboard.ts         # Status.schema 3, optional setup type
.github/workflows/ci.yml            # Init smoke state step: schema 3, setup offline shape
docs/tech.md, docs/roadmap.md (US-48 row), docs/GLOSSARY.md (append only)
```

**Structure Decision**: one script and its tests carry the behaviour; the rest are the contract's readers and
its documentation. `skills/af-factory/SKILL.md` is not touched (file ownership: US-46).

## Complexity Tracking

None.
