# Implementation Plan: af-worker in the VS Code Agents window (#582)

**Branch**: `fix/582-agents-window-worker` | **Date**: 2026-12-11 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/582-agents-window-worker/spec.md`

## Summary

The reported defect came from a stale test bed: the T-64 throwaway product predates
`agents/af-worker.md`, so it had no `.github/agents/af-worker.agent.md`. The probe of 2026-12-11
showed that with the current generated file the VS Code Agents window offers and runs `af-worker`
like the Editor chat, and that no `tools` value hides an agent. The fix is a record in
`docs/runbooks/copilot-harness-test.md`: a section on the Agents window with the probe's evidence,
a note in the setup of 2026-12-10 that its product predates `af-worker`, and a repeat rule that
regenerates the product from the core commit under test and checks its `.github/agents`. No code,
generated file, agent source or skill changes.

## Technical Context

**Language/Version**: Markdown only (a runbook)

**Primary Dependencies**: none; the generator (`generator/factory/targets/copilot.py`) is read, not
changed

**Storage**: N/A

**Testing**: `uv run generator/factory_sync.py --check` (no generated file changes),
`python3 scripts/ci/check_doc_ids.py --base origin/develop`, `python3 scripts/ci/check_sources.py`,
`python3 scripts/ci/check_spec_artifacts.py`, the review record check

**Target Platform**: VS Code 1.150.0 with the Copilot harness (Editor chat and Agents window), the
maintainer's Windows machine

**Project Type**: documentation of a manual harness test

**Performance Goals**: N/A

**Constraints**: T-73 (#495) may change the "Copilot session record" section of the same runbook in
parallel, so this change adds one new section before "What this changes for E6", one bullet in that section,
and edits only the setup row and the "To repeat" paragraph; `docs/runbooks/vscode-copilot.md` belongs to T-66 (#466)

**Scale/Scope**: one runbook, about 40 lines

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Check | Result |
|---|---|---|
| I. Spec-driven | Full path: grilling, specify, clarify, plan, tasks, analyze, implement on `fix/582-…` | pass |
| II. `docs/` is the living state | The runbook carries the new fact in the same pull request | pass |
| III. Stable identifiers | Cites FR-58, FR-59, ADR-0087, ADR-0091, ADR-0100, ADR-0104; no new ID | pass |
| IV. No fork of Spec Kit | No Spec Kit file touched | pass |
| V. One source, two agents | No generated file or agent source edited; `factory sync --check` stays clean | pass |
| VI. Guardrails are checks | No rule added or changed | pass |
| VII. Decisions are recorded | No decision changes (grilling Q4/Q7: no ADR needed under outcome A) | pass |
| VIII. English, attributed | Runbook in English; commits `fix: #582 …` with `Co-Authored-By` | pass |

Post-design re-check: unchanged, all pass.

## Project Structure

### Documentation (this feature)

```text
specs/582-agents-window-worker/
├── spec.md
├── plan.md              # this file
├── research.md          # Phase 0: the cause and the rejected fixes
├── quickstart.md        # Phase 1: how to verify the record and the repeat rule
├── checklists/requirements.md
├── review.md            # af-code-review rounds
└── tasks.md             # /speckit-tasks
```

No `data-model.md` (no data) and no `contracts/` (no interface changes).

### Source Code (repository root)

```text
docs/runbooks/copilot-harness-test.md   # the only changed file outside the spec directory
```

**Structure Decision**: one runbook edit in four places – the setup table's repository row (the
product predates `af-worker`), the "To repeat" paragraph (regenerate from the core commit under test
and check `.github/agents`; an existing product gets `af-worker` by product sync from a core release),
a new section "Agents window (Bug #582)" before "What this changes for E6", and one bullet in
"What this changes for E6" (the Agents window is a verified surface for workers).

## Complexity Tracking

None.
