# Implementation Plan: Plan shows the live state of each item, with the tracker's rule

**Branch**: `feat/622-live-plan-state` | **Date**: 2026-12-11 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/622-live-plan-state/spec.md`

## Summary

The bot's state rule (`tracker_sync.compute`) moves into one standard-library module, `scripts/item_state.py`,
without a change of behaviour. The bot and the dashboard collector both use it. The collector gives every roadmap
item its computed `state` beside its `row_state`, and every issue of spec 620's list its own state and signals:
claim, branch, open pull requests, stale claim and local session. It reads nothing new from GitHub, only more
fields of the reads it already makes. A TypeScript port of the rule lets the published dashboard's live layer
recompute the states after one extra request for the open issues. Plan gets a column In review, a status badge and a
count pill in each header, a status line per card, cards for open Bugs and Tasks without a row, and every in-progress epic.
Shared fixtures prove that the bot, the collector and the port agree. Records: ADR-0117 (proposed) and CR-031
(proposed, on FR-33 and FR-54).

## Technical Context

**Language/Version**: Python 3.12 (standard library) for `scripts/`; TypeScript 5 / React 19 for `dashboard/`

**Primary Dependencies**: `gh` and git (already used); the dashboard's catalogue components (Card, Badge), TanStack
Router; no new dependency

**Storage**: N/A. Reads git, `gh`, and the worktrees' git directories.

**Testing**: unittest (`scripts/tests`), vitest (`dashboard/src`), Playwright with axe and visual baselines
(`dashboard/e2e`)

**Target Platform**: The local dashboard server (`factory dashboard`), the CI snapshot on Pages, and the
tracker-sync workflow

**Project Type**: CLI scripts and a single-page app, in core, managed into products

**Performance Goals**: No new `gh` call per local rebuild. The live refresh costs one more anonymous request.

**Constraints**:
- the bot's tests pass unchanged;
- `dashboard.json` stays schema 2 (additive);
- the colour budget of ADR-0113;
- reduced motion (ADR-0036);
- files owned by T-95, T-96, T-100 and T-90 are left alone (see Structure).

**Scale/Scope**: A roadmap of about 150 rows, up to 200 open issues (`ISSUE_LIMIT`) and 1000 issues in all

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Check | Result |
|---|---|---|
| I Spec-driven | Spec Kit steps for #622 on `feat/622-live-plan-state`; Sources filled | pass |
| II `docs/` is the living state | `docs/tech.md` (dashboard contract, tracker rule), `docs/architecture.md`, roadmap row, ADR and CR in this pull request | pass |
| III Stable identifiers | ADR-0117 and CR-031 allocated by the coordinator (ADR-0069) | pass |
| IV No fork of Spec Kit | nothing under `.specify/` changes | pass |
| V One source, two agents | no generated file edited; the managed list changes in `stacks/common/stack.yaml` | pass |
| VI Guardrails are checks | the agreement of the bot and the dashboard is a test over shared fixtures | pass |
| VII Decisions recorded | ADR-0117 (proposed) refines ADR-0062, ADR-0097, ADR-0109; CR-031 (proposed) | pass |
| VIII English, attributed | artefacts in English; the PO proxy is named in the Clarifications | pass |

Re-check after design: pass. No violation, so Complexity Tracking stays empty.

## Project Structure

### Documentation (this feature)

```text
specs/622-live-plan-state/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/dashboard-states.md
├── checklists/requirements.md
└── tasks.md             # /speckit-tasks, after PR #659 (T-95) merges
```

### Source Code (repository root)

```text
scripts/
├── item_state.py                      # NEW: the one state rule (R1)
├── tracker_sync.py                    # uses item_state; re-exports the mirrors (R2)
├── factory_dashboard.py               # computed states, signals, sessions, `closes` (R4, R5)
└── tests/
    ├── test_item_state.py             # NEW: shared fixtures, Jira and board agreement (R7)
    └── test_factory_dashboard.py      # contract tests of the new fields
stacks/common/stack.yaml               # managed: scripts/item_state.py
dashboard/
├── dashboard.schema.json              # row_state, issue state and signals, closes
├── src/domain/state.ts (+ .test.ts)   # NEW: the port (R6)
├── src/domain/dashboard.ts            # types; BOARD and boardColumn gain in-review; currentEpics
├── src/api/live.ts (+ .test.ts)       # the open-issue read, budget, applyOverlay recomputation
├── src/api/dashboard.ts               # PARTS gains "issues"
├── src/features/plan/PlanPage.tsx     # columns, header badge and pill, status line, rowless cards, epics
├── src/lib/text/en.ts, pl.ts          # texts
├── src/test/item-state.cases.json     # NEW: shared fixtures
├── src/test/dashboard.fixture.json    # new fields
├── src/lib/view.tsx                   # the board's loading skeleton: five columns
├── e2e/plan.spec.ts, live.spec.ts     # scenarios and baselines
├── e2e/scenario.ts                    # the stub answers the open issues
└── e2e/__screenshots__/delivery.spec.ts/execution-card-…  # retaken once by mistake, restored (review round 1)
docs/
├── adr/ADR-0117-….md, adr/README.md   # proposed
├── requirements/changes.md            # CR-031 proposed
├── tech.md, architecture.md           # the rule module, the contract fields, the live read
├── structure.md                       # the new module
└── roadmap.md                         # US-55 done
```

Not touched, because other items own them:
- T-96: the `tickets` map and the ticket key display;
- T-100: Overview, the registers, Graph, `delivery_window`/`build_delivery`;
- T-90: Delivery's window list and selector;
- `scripts/merge-pr.sh` and `scripts/release.py`.

**Structure Decision**: The rule lives next to the scripts that use it. The app's port lives in its domain layer,
beside spec 620's `owner.ts`.

## Phases

- **Phase 0**: [research.md](research.md). R1–R8 resolve the module's shape, the bot's mirrors, the board words,
  the reads, the stale claim and the session, the live port, the fixtures and the look.
- **Phase 1**: [data-model.md](data-model.md), [contracts/dashboard-states.md](contracts/dashboard-states.md),
  [quickstart.md](quickstart.md).
- **Phase 2**: `/speckit-tasks`. It waits for PR #659 (T-95) to merge, because `issues[]` and `owner.ts` come from
  it. Then the branch is rebased onto the fresh `develop`.

## Risks

- `items[].state` changes meaning for Overview's stage progress and Graph's item statuses (T-100's files). Their
  code is unchanged, but their figures follow the live rule. The pull request says so plainly (coordinator's
  note).
- Plan's baselines change, and so does every e2e scenario whose fixture item moves column. Baselines that time out
  under emulation come from CI (`e2e:accept`).
- Spec 620 also edits `dashboard.fixture.json` and `PlanPage.tsx`. The work rebases after #659 merges, before
  `tasks`.

## Complexity Tracking

None.
