# Implementation Plan: Copilot's model ids priced in the agent cost

**Branch**: `feat/590-copilot-model-prices` | **Date**: 2026-12-11 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/590-copilot-model-prices/spec.md`

## Summary

The verified Copilot session record names models with dots (`claude-opus-5.5`, `gpt-6-luna`); the managed price
table prices only exact ids, so every Copilot cost is unknown. The table gains a dotted twin for each Claude base
entry with a minor version (12 entries, copies of their dashed twins) and a `gpt-6-luna` entry at OpenAI's
Standard list price with its long-prompt tier. The reader and the schema stay as they are (ADR-0106's exact-id
rule holds). A new test module guards the twins and proves a Copilot record is priced; `docs/tech.md` describes
the entries, the twin rule and GPT-6 Luna's source and column mapping (research R1–R5).

## Technical Context

**Language/Version**: Python 3 (standard library only), JSON

**Primary Dependencies**: none new; the tests import `scripts/factory_dashboard.py` (`read_prices`,
`price_problems`, `tool_cost`) and `scripts/session_sources` (the Copilot adapter) without changing them

**Storage**: the managed file `scripts/model_prices.json` (schema `af-model-prices`, version 1)

**Testing**: `unittest`, new module `scripts/tests/test_model_prices.py`; fixture
`scripts/tests/fixtures/session_sources/copilot/` (spec 495)

**Target Platform**: core and every product (the table is managed into products, `stacks/common/stack.yaml`)

**Project Type**: CLI scripts and a managed data file

**Performance Goals**: n/a (13 more entries of lookup data)

**Constraints**: no change to `scripts/factory_dashboard.py` or `scripts/tests/test_factory_dashboard.py`
(parallel work T-99, T-95); no new key or version of the table; a list price only from a cited public page

**Scale/Scope**: 13 new entries, one test module, one paragraph of `docs/tech.md`, one roadmap row

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Check | Result |
|---|---|---|
| I. Spec-driven | full path: specify, clarify, plan, tasks, analyze, implement as skills | pass |
| II. `docs/` is the living state | `docs/tech.md` (Agent cost) and `docs/roadmap.md` (T-92) in this pull request | pass |
| III. Stable identifiers | cites FR-37, CR-025, ADR-0106, ADR-0097; no new ID | pass |
| IV. No fork of Spec Kit | no Spec Kit file touched | pass |
| V. One source, two agents | no skill, agent or instruction changed | pass |
| VI. Guardrails are checks | no rule added; the twin rule is guarded by a test | pass |
| VII. Decisions are recorded | no new architectural decision: ADR-0106 holds word for word (research R1); grilling answers in the spec | pass |
| VIII. English, attributed | English; commits carry `Co-Authored-By` | pass |

Post-design re-check: unchanged, pass.

## Project Structure

### Documentation (this feature)

```text
specs/590-copilot-model-prices/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/model-prices.md
├── checklists/requirements.md
└── tasks.md             # /speckit-tasks
```

### Source Code (repository root)

```text
scripts/
├── model_prices.json           # + 12 dotted Claude twins, + gpt-6-luna
└── tests/
    └── test_model_prices.py    # new: twins, Copilot fixture priced, unknown id
docs/
├── tech.md                     # Agent cost paragraph
└── roadmap.md                  # T-92 done
```

**Structure Decision**: data and tests only; the reader in `scripts/factory_dashboard.py` and the Copilot
adapter in `scripts/session_sources/copilot.py` are used as they are.

## Complexity Tracking

No violations.
