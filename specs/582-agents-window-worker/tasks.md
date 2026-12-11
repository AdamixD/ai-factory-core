---

description: "Task list for #582: af-worker in the VS Code Agents window"
---

# Tasks: af-worker in the VS Code Agents window (#582)

**Input**: Design documents from `specs/582-agents-window-worker/`

**Prerequisites**: plan.md, spec.md, research.md, quickstart.md

**Tests**: No test tasks: the change is a runbook record; the checks of Phase 4 verify it (spec SC-003).

**Organization**: Tasks are grouped by user story. Every task edits the same file,
`docs/runbooks/copilot-harness-test.md`, so none runs in parallel.

## Format: `[ID] [P?] [Story] Description`

## Phase 1: Setup

None: the branch and the spec directory exist.

## Phase 2: Foundational

- [ ] T001 Confirm the cause before writing it down: `.github/agents/af-worker.agent.md` is generated today (`uv run generator/factory_sync.py --check` passes) and `git merge-base --is-ancestor c2e8af04 50d139e` fails (the T-64 product predates `af-worker`); no file changes (research R1)

## Phase 3: User Story 1 – The Agents window is a verified surface (Priority: P1) 🎯 MVP

**Goal**: A reader of the harness runbook learns that the Agents window offers and runs `af-worker`, with the evidence.

**Independent Test**: The runbook has a section "Agents window (Bug #582)" with the date, VS Code version, probe agents and their `tools`, both surfaces' lists, the subagent that ran and the cause (spec FR-001, FR-002).

- [ ] T002 [US1] Add the section "## The Agents window (Bug #582)" before "## What this changes for E6" in docs/runbooks/copilot-harness-test.md: setup (2026-12-11, VS Code 1.150.0 `c1c08d4b`, the same machine and policy), the probe (the current `af-worker.agent.md` plus eight `p582-*` agents and their `tools`), the results (both surfaces list the same agents, `af-worker` and every probe included; `p582-full` ran; Customizations → Agents without a warning; a session in the parent folder sees only the built-ins; the `vscode-agent-<hash>` entries as an observation), and the reading (the product lacked the file; no `tools` value hid an agent; ADR-0091 holds unchanged in the Agents window) (spec FR-001, FR-002)
- [ ] T003 [US1] Add one bullet to "## What this changes for E6" in docs/runbooks/copilot-harness-test.md: the Agents window is a verified surface for workers, as the Editor chat (FR-58, ADR-0091, ADR-0100)

## Phase 4: User Story 2 – A repeated harness test cannot run on a stale product (Priority: P2)

**Goal**: The next harness test runs on a product generated from the core commit under test.

**Independent Test**: The "To repeat" paragraph names the core commit, the `.github/agents` check and the product-sync route for an existing product; the setup row says the 2026-12-10 product predates `af-worker` (spec FR-003, FR-004, FR-006).

- [ ] T004 [US2] In the setup table of docs/runbooks/copilot-harness-test.md, extend the Repository row: the product predates `af-worker` (`c2e8af04`), so the T-64 results do not cover it (spec FR-006)
- [ ] T005 [US2] Extend the "To repeat" paragraph of docs/runbooks/copilot-harness-test.md: generate the throwaway product from the core commit under test; before testing, check that `.github/agents` holds one `af-<name>.agent.md` per agent the profile selects; an existing product gets new agents (such as `af-worker`) through product sync from a core release that contains them (`docs/runbooks/product-sync.md`) (spec FR-003, FR-004)

## Phase 5: Polish & Cross-Cutting Concerns

- [ ] T006 Run the checks of quickstart.md: `uv run generator/factory_sync.py --check`, `python3 scripts/ci/check_doc_ids.py --base origin/develop`, `python3 scripts/ci/check_sources.py`, `python3 scripts/ci/check_spec_artifacts.py --base origin/develop --head-branch "$(git branch --show-current)"`, and `git diff --stat origin/develop...HEAD` shows only docs/runbooks/copilot-harness-test.md and specs/582-agents-window-worker/ (spec FR-005, SC-003)

## Dependencies & Execution Order

- T001 first (it confirms the record's facts).
- T002 → T003 (T003 points at the section T002 adds); T004 and T005 after T001; all edit the same file, so they run one after another.
- T006 last.

### Parallel Opportunities

None: one file.

## Implementation Strategy

MVP is User Story 1 (T001–T003): it closes the defect's question. User Story 2 (T004–T005) prevents the
false alarm next time. Commit once after T005 with `fix: #582 record the Agents-window check of af-worker`.
