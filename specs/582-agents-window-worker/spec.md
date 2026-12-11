# Feature Specification: af-worker in the VS Code Agents window (#582)

**Feature Branch**: `fix/582-agents-window-worker`

**Created**: 2026-12-11

**Status**: Draft

**Input**: Bug #582 (E6, v0.4.0 by the maintainer's decision of 2026-12-11). In the VS Code Agents
window (the agent host) `af-worker` was not offered as a subagent; only `af-reviewer` was listed, and
the model fell back to the built-in `explore` subagent, so `af-orchestrate`'s workers seemed not to
run there. Observed during the T-73 (#495) run in the T-64 throwaway product.

## Clarifications

### Session 2026-12-11 (af-grilling; the coordinator as the maintainer's proxy for E6)

Facts found while grounding and probing: the T-64 throwaway product was generated at core `50d139e`
(2026-12-10 14:49), before `agents/af-worker.md` existed (`c2e8af04`, 19:21); nothing regenerated it,
so its `.github/agents` held `af-reviewer.agent.md` and the T-64 probes but no `af-worker.agent.md`.
A probe on the maintainer's Windows machine (VS Code 1.150.0) copied in the current generated
`af-worker.agent.md` and eight probe agents that differ only in `tools` (none, `[todo]`, `[agent]`,
read-only, without `todo` / `agent` / `edit`, and af-worker's full set). After a window reload the
Agents window and the Editor chat listed the same agents: `af-worker` and every probe, whatever its
`tools`; the probe with af-worker's tools ran as a subagent and answered exactly. The Customizations
view listed all of them without a warning. Public documentation agrees: unrecognized tool names are
ignored, and the agent host applies no tools filter to workspace agents. The generator and the
Copilot tool mapping are correct; the defect was the test bed.

- Q: What does the fix change, given the stale product? → A: No generator, agent source or tool
  mapping change. The harness runbook records the Agents-window check (versions, what was listed,
  what ran), a repeat rule (regenerate the throwaway product from the core commit under test and
  check that `.github/agents` lists every agent the profile selects) and that an existing product
  gets `af-worker` through product sync from a core release.
- Q: Tool-name fixes, an ADR refining ADR-0091, a limit and sequential fallback in `af-orchestrate`?
  → A: Not needed: they applied only if a tool name had hidden the agent, which the probe refuted.
- Q: ADR-0104? → A: Unchanged; it decides `SPECKIT_PYTHON_EXECUTABLE`, not agents.
- Q: A requirement change? → A: None; the Agents window is part of the VS Code Copilot harness that
  FR-58 already covers.
- Q: `docs/runbooks/vscode-copilot.md`, which names the Agents window as not verified (#582)? → A:
  Owned by T-66 (#466) and not edited here; the coordinator relays one replacement line to T-66.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The Agents window is a verified surface (Priority: P1)

The maintainer wants to run the process, workers included, in the VS Code Agents window. Before
relying on it, he reads the harness runbook and finds that the Agents window offers the same custom
agents as subagents as the Editor chat, `af-worker` included, with the date, versions and evidence.

**Why this priority**: It closes the defect: the report rested on a stale product, and the record
lets the maintainer work in the Agents window with the same confidence as in the Editor chat.

**Independent Test**: Read the harness runbook: it has a section on the Agents window with the
versions, the agents each surface listed, which agent ran as a subagent, and the reading that the
earlier miss came from the product lacking the file.

**Acceptance Scenarios**:

1. **Given** the harness runbook, **When** the maintainer looks for the Agents window, **Then** he
   finds a section for Bug #582 with the VS Code version, the probe agents and their `tools`, the
   result for both surfaces and the cause.
2. **Given** the same section, **When** he asks whether a `tools` value can hide an agent there,
   **Then** it states that every tested set (none, `[todo]`, `[agent]`, the full worker set) was
   offered.

---

### User Story 2 - A repeated harness test cannot run on a stale product (Priority: P2)

Whoever repeats the harness test after a VS Code, policy or core change regenerates the throwaway
product from the core commit under test and checks that `.github/agents` holds every agent the
profile selects before drawing a conclusion about a missing agent.

**Why this priority**: It stops the same false alarm; without it the next test on an old product
reports another missing agent.

**Independent Test**: Read the repeat instructions of the runbook: they name the core commit under
test, the check of `.github/agents` against the agents the profile selects, and what to do with an
existing product.

**Acceptance Scenarios**:

1. **Given** a throwaway product generated before an agent existed, **When** the tester follows the
   repeat instructions, **Then** they regenerate it from the core commit under test before testing.
2. **Given** an existing product without `af-worker`, **When** its owner reads the runbook, **Then**
   it says the product gets `af-worker` through product sync from a core release that contains it.

### Edge Cases

- A session opened outside the repository folder (the probe's first, mistaken run in the parent
  folder) lists only the built-in agents; the runbook says that a session sees the custom agents of
  the folder it was opened in.
- Both surfaces also list entries named `vscode-agent-<hash>` that the Customizations view does not
  show; they are VS Code's own, recorded as an observation without action.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The harness runbook MUST record the Agents-window check of Bug #582: the date, the VS
  Code version, the probe agents and their `tools`, what the Agents window and the Editor chat
  listed, which agent ran as a subagent, and the cause (the product lacked the file).
- **FR-002**: The harness runbook MUST state that a `tools` value did not hide a custom agent in
  either surface for the sets tested, that the generated `af-worker` is offered in the Agents window,
  and that an agent with `af-worker`'s `tools` runs there as a subagent.
- **FR-003**: The runbook's repeat instructions MUST require a throwaway product generated from the
  core commit under test and a check that its `.github/agents` holds every agent the profile
  selects.
- **FR-004**: The runbook MUST say that an existing product gets `af-worker` through product sync
  from a core release that contains it.
- **FR-005**: The change MUST NOT alter the generator, the agent sources, the Copilot tool mapping,
  `af-orchestrate`, ADR-0104 or `docs/runbooks/vscode-copilot.md`.
- **FR-006**: The runbook's setup of 2026-12-10 MUST say that its product predates `af-worker`, so a
  reader of the T-64 results knows `af-worker` was not part of them.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A reader finds whether the Agents window offers `af-worker` and runs an agent with its
  `tools` as a subagent, with the evidence, in one section of the harness runbook.
- **SC-002**: The repeat instructions contain one check that would have caught the stale product
  before the T-73 run.
- **SC-003**: No generated file changes: `factory sync --check` passes with no diff outside `docs/`
  and the spec directory.

## Assumptions

- The probe's result holds for the Copilot Business policy of the maintainer's organisation; a
  policy that disables subagents is out of scope.
- The maintainer's Windows session relayed only agent names, the `tools` lines and versions; no
  prompt or session record left his machine.
- The T-73 (#495) section of the same runbook may change in parallel; this change adds its own
  section and touches only the setup and repeat lines of T-64.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #582 | issue body, 2026-12-11 | the defect and the expected result |
| FR-58 | accepted | the VS Code Copilot harness covers every process step |
| FR-59 | accepted | workers run items in the background |
| ADR-0091 | accepted | portable workers, `Agent` → `agent`, flat first |
| ADR-0087 | accepted | the Copilot target writes `.github/agents` |
| ADR-0100 | accepted | the lead starts background workers |
| ADR-0104 | accepted | not changed (checked) |
| #461 (T-64) | `docs/runbooks/copilot-harness-test.md`, run of 2026-12-10 | the harness facts and the stale product's commit `50d139e` |
| https://docs.github.com/en/copilot/reference/custom-agents-configuration | read 2026-12-11 | tool aliases; unrecognized tool names are ignored |
