# Implementation Plan: af-requirements catches up the requirements the consistency guard finds ended (#641)

**Branch**: `fix/641-requirements-catch-up` | **Date**: 2026-12-11 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/641-requirements-catch-up/spec.md`

## Summary

A wording fix of the process, in three places and one eval:

1. `skills/af-requirements/SKILL.md` step 6 gets a third case beside "set it yourself" and "accepted after
   implementation": **catch-up**. It applies to `accepted` rows that the guard of core ADR-0076 names (rule 13 of
   `check_roadmap.py`), whose `done` items were merged in earlier pull requests. Evidence per row: every item citing
   it with its state, and for each `done` item its merged pull request into `develop` (with the spec directory
   when it had one), checked with `gh` and on `develop`. A row with a gap stays `accepted` and is reported. After a
   sync, one documentation-only pull request sets them all and merges before the sync pull request; outside a
   sync, the pull request that ends the last item sets the row in place. No maintainer instruction is needed
   (`implemented` stays the agent's status; research D1, D2).
2. `docs/runbooks/product-sync.md`, "Required product changes": the sync pull request that brings the guard fails
   `Roadmap`; run the catch-up in a separate product pull request, check it with the release's `check_roadmap.py`
   from the sync branch, merge it, then merge the sync (research D3).
3. `docs/tech.md`, the consistency guard table: rule 13's row names its fix (the skill step, catch-up included).
4. `skills/af-requirements/evals/evals.json`: an eval `en-catch-up-after-sync` on a new fixture state
   `p1-done-catch-up` of `skills/af-roadmap/evals/fixture/fixture.py` (research D4).

The generated copies (`.claude/skills/af-requirements/`, `.github/skills/af-requirements/`) follow through
`uv run generator/factory_sync.py`.

## Technical Context

**Language/Version**: Markdown (skill, runbook, docs); JSON (evals); Python 3.12 standard library (the fixture)

**Primary Dependencies**: `factory_sync.py` (generated skill copies), `check_roadmap.py` (the guard, unchanged)

**Storage**: N/A

**Testing**: `factory_sync.py --check`, `check_doc_ids.py`, `check_spec_artifacts.py`, the unit tests of
`scripts/tests` and `generator/tests`; the fixture state built once and checked with `check_roadmap.py`
(fails on exactly the two `accepted` rows, quickstart); `agentskills validate` of the skill

**Target Platform**: core and every product (the skill and the runbook reach products through sync)

**Project Type**: process content of the factory (a skill, a runbook, an eval)

**Performance Goals**: N/A

**Constraints**: no new ID (no ADR, FR or CR; spec assumptions); `check_roadmap.py` unchanged; no file of the
other sessions (`dashboard/**`, `scripts/factory_dashboard.py`, `scripts/merge-pr.sh`, `scripts/release.py`)

**Scale/Scope**: 1 skill, 1 runbook section, 1 row of `docs/tech.md`, 1 eval, 1 fixture state

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Check | Result |
|---|---|---|
| I. Spec-driven | Bug #641, branch `fix/641-…`, full Spec Kit path (the skill is not `docs/`) | pass |
| II. `docs/` is the living state | runbook and `docs/tech.md` updated in this pull request | pass |
| III. Stable identifiers | no new ID; FR-47, FR-31 and ADR-0076 cited, not paraphrased into new rules | pass |
| IV. No fork of Spec Kit | only `.specify/feature.json` written by the specify step | pass |
| V. One source, two agents | `skills/af-requirements/` edited; copies regenerated with `factory_sync.py` | pass |
| VI. Guardrails are checks | the guard (rule 13) stays the check; the skill only says how to satisfy it | pass |
| VII. Decisions are recorded | the two choices are spec clarifications; no architectural decision, so no ADR | pass |
| VIII. English, attributed | English; commits with the issue and `Co-Authored-By` | pass |

Re-check after Phase 1: unchanged, pass.

## Project Structure

### Documentation (this feature)

```text
specs/641-requirements-catch-up/
├── plan.md              # this file
├── research.md          # decisions D1–D4
├── data-model.md        # the catch-up's inputs and outcome per row
├── quickstart.md        # how to validate
├── checklists/requirements.md
└── tasks.md             # /speckit-tasks
```

No `contracts/`: the change has no interface beyond the skill text and the runbook.

### Source Code (repository root)

```text
skills/af-requirements/SKILL.md           # step 6: the catch-up case
skills/af-requirements/evals/evals.json   # eval en-catch-up-after-sync
skills/af-roadmap/evals/fixture/fixture.py  # state p1-done-catch-up
docs/runbooks/product-sync.md             # Required product changes: the catch-up
docs/tech.md                              # consistency guard table, rule 13's fix
.claude/skills/af-requirements/, .github/skills/af-requirements/   # generated
```

**Structure Decision**: edit the sources above; regenerate the copies; no script changes.

## Complexity Tracking

None.
