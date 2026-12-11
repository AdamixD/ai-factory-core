# Implementation Plan: Agent cost in USD on the execution card and on Delivery (#524)

**Branch**: `feat/524-agent-cost` | **Date**: 2026-12-10 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/524-agent-cost/spec.md`

## Summary

A versioned, managed price table `scripts/model_prices.json` holds the list rates per exact model id. The
Claude Code adapter of the session sources records the 5-minute / 1-hour split of each call's cache writes as
two additive usage fields and keys fast-mode calls `<id>:fast`; the execution record keeps version 1. When
`scripts/factory_dashboard.py` reads a record, it prices each measured tool's attributed per-model usage as a
range `{low, high}` in USD (exact when the split is known and the model has no long-prompt tier), sums the
pull request's total (unknown when any measured tool is unknown), and computes each window's total and
low/high medians with n and the number without a cost – additive fields of `dashboard.json` schema 2. The
application shows the token split and the cost on the execution card and a cost section and column on
Delivery, labelled as an estimate at list prices, and reads durations below a minute as "< 1 min" and
commit-measured step starts as "end of step, approximate".

## Technical Context

**Language/Version**: Python 3.12 (standard library) for `scripts/factory_dashboard.py`,
`scripts/session_sources/` and `scripts/execution_record.py`; TypeScript 6 / React 19 for `dashboard/`
(Node 26).

**Primary Dependencies**: none new. The application uses the catalogue blocks (`data-table`, `i18n`,
`page`) and `Intl.NumberFormat` for money.

**Storage**: files – `scripts/model_prices.json` (new), `specs/<feature>/usage.json` (unchanged version),
`dashboard.json` (generated).

**Testing**: `unittest` – `scripts/tests/test_session_sources.py` (split, fast key),
`scripts/tests/test_execution_record.py` (old and new records stay valid), `scripts/tests/test_factory_dashboard.py`
(price table, cost rules, windows, schema validation); Vitest (`values`, `Delivery.test.tsx`,
`domain/delivery.test.ts`, text parity); Playwright end-to-end with axe and visual baselines (`delivery.spec.ts`).

**Target Platform**: developers' machines (local dashboard), GitHub Actions (snapshot, CI), products (sync).

**Project Type**: CLI scripts and a static web application of a process framework.

**Performance Goals**: no measurable change; the cost is a few arithmetic operations per model per pull request.

**Constraints**: standard library only in `scripts/`; offline-capable (FR-33): no price fetch at build time;
a missing value is never 0 (ADR-0097); `dashboard/playwright.config.*`, `docs/runbooks/visual-baselines.md`
and `dashboard/scripts/baselines.mjs` belong to T-83 and are not edited.

**Scale/Scope**: ~300 pull requests in a document; ~20 price entries.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- I (spec-driven, built with itself): full path, spec 524, issue #524, roadmap US-51; every Spec Kit step
  invoked as its skill – pass.
- II (`docs/` living state): `docs/tech.md` (dashboard, execution record, session sources),
  `docs/structure.md` (the managed price table), the requirements and changes registers (CR-025), the ADR
  index (ADR-0106) and roadmap row US-51 change in the same pull request – pass.
- III (stable IDs): ADR-0106 and CR-025 allocated by the coordinator; no new FR – pass.
- IV (no fork of Spec Kit): nothing under `.specify/` except the ignored `feature.json` – pass.
- V (one source, two agents): no policy, skill or agent source changes; the managed file list lives in
  `stacks/common/stack.yaml`; `factory sync --check` stays green – pass.
- VI (guardrails are checks): the price table's completeness is a unit test; the contract additions are in
  the JSON schema checked by CI `Dashboard snapshot` and the Python tests – pass.
- VII (decisions recorded): ADR-0106 (proposed) records the price table, the cost at read time, the ranges and
  the `:fast` key; the spec's Clarifications hold the grilling and the clarify answer – pass.
- VIII (English, attributed, reviewable): artefacts in English; the Polish dictionary of the application keeps
  its language; commits with `Co-Authored-By` – pass.

Post-design re-check: unchanged (research R1–R8; no violation).

## Project Structure

### Documentation (this feature)

```text
specs/524-agent-cost/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── model-prices.md
│   └── dashboard-cost.md
├── checklists/requirements.md
└── tasks.md             # /speckit-tasks
```

### Source Code (repository root)

```text
scripts/
├── model_prices.json                 # new, managed in products
├── factory_dashboard.py              # read_prices, price_problems, cost rules, window cost; --prices FILE
├── execution_record.py               # unchanged logic (fields arrive through tools)
├── session_sources/
│   ├── model.py                      # Usage: cache_write_5m_tokens, cache_write_1h_tokens
│   ├── aggregate.py                  # masks the split with the tokens
│   ├── claude_code.py                # reads cache_creation, keys fast calls <id>:fast
│   └── copilot.py                    # split null
└── tests/
    ├── fixtures/model_prices.json    # fixed rates for the tests (review round 1: a rate update changes no test)
    ├── test_session_sources.py
    ├── test_execution_record.py
    └── test_factory_dashboard.py

stacks/common/stack.yaml              # managed: scripts/model_prices.json

dashboard/
├── dashboard.schema.json             # $defs/cost, additive required fields
├── src/domain/dashboard.ts           # types
├── src/domain/delivery.ts            # money helpers if shared
├── src/features/delivery/values.tsx  # useMoney / useCost
├── src/features/delivery/ExecutionPage.tsx
├── src/features/delivery/DeliveryPage.tsx
├── src/lib/text/en.ts, pl.ts         # cost texts, "< 1 min", commits label
├── src/test/dashboard.fixture.json   # new fields
└── e2e/ (delivery.spec.ts, scenario/state) and __screenshots__/

docs/adr/ADR-0106-*.md, docs/adr/README.md, docs/requirements/changes.md (CR-025),
docs/tech.md, docs/structure.md, docs/roadmap.md (US-51 done)
```

**Structure Decision**: the existing layout; one new data file beside the script that reads it.

## Complexity Tracking

No violations.
