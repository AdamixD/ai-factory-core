# Feature Specification: Tool-neutral skills and agents

**Feature Branch**: `chore/465-neutral-skills`

**Created**: 2026-12-10

**Status**: Draft

**Input**: User description: "Issue #465, type chore (Task). T-65, epic E6 #459, track C4: the `af-*` skills and the `af-reviewer` agent read the same in Claude Code and in the VS Code Copilot harness (ADR-0086, ADR-0091, FR-58). Decisions are accepted; no grilling."

## Clarifications

### Session 2026-12-10 (coordinator of E6)

- Q: Who changes the generator's validation so that agent sources accept `Agent` in `tools`? → A: This item, in `generator/factory/agents.py` and its tests only (the rest of the generator belongs to US-42). `af-reviewer` keeps `Read, Grep, Glob, Bash`; it does not delegate.
- Q: Do the Spec Kit command names change? → A: No. Spec Kit installs `/speckit-*` in Copilot too; the first mention in a skill says "as your agent invokes it", as `af-factory` already does.
- Q: Does `docs/tech.md` change? → A: Only the sentence about `af-reviewer`'s preloaded skill, which this item removes, and the list of allowed agent tools.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Review runs in either tool (Priority: P1)

A maintainer runs `af-code-review` in Claude Code or in the VS Code Copilot harness and gets the same record, whether the tool runs reviewers in parallel, one at a time, or not at all.

**Independent Test**: eval `en-one-at-a-time` and the existing `en-sequential` of `af-code-review`. Every scenario's check is listed in plan.md "Validation".

**Acceptance Scenarios**:

1. **Given** a tool that runs agents in parallel, **When** the review runs, **Then** one `af-reviewer` per axis starts in parallel, each given the path of its checklist `references/axis-<axis>.md`.
2. **Given** a tool that runs one agent at a time, **When** the review runs, **Then** the reviewers start one after another and the record has `Reviewers: subagent, <model>`.
3. **Given** a tool without agents, **When** the review runs, **Then** the lead reviews the axes in sequence and the record has `Reviewers: sequential, <model>`.

### User Story 2 - The reviewer needs no preloaded skill (Priority: P1)

**Acceptance Scenarios**:

1. **Given** `agents/af-reviewer.md`, **When** it is read, **Then** it has no `skills:` field, its body tells it to read the checklist file the task names, and it states the severity scale itself.

### User Story 3 - No tool-specific paths or delegation names (Priority: P2)

**Acceptance Scenarios**:

1. **Given** `skills/`, `agents/` and `policies/`, **When** searched, **Then** no instruction names a path inside `.claude/skills`, `.claude/agents`, `.claude/rules`, `.github/skills`, `.github/agents`, `.github/instructions` or `.github/hooks`, nor `Agent(`, a `task` tool or `runSubagent`; delegation and background runs are described by intent.
2. **Given** GR-GIT-002's example, **When** a Copilot user reads it, **Then** the trailer names the agent generically.

### User Story 4 - A worker may delegate (Priority: P2)

**Acceptance Scenarios**:

1. **Given** an agent source with `tools: Read, Agent`, **When** `factory sync` runs, **Then** it is accepted and copied unchanged (`generator/tests/test_agents.py`).

### Edge Cases

- A product without generated rules: the standards axis falls back to `.factory/policies.md` (unchanged).
- Eval fixtures and `policies/README.md` describe the generated files; they are not instructions and stay.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `af-code-review` MUST describe starting `af-reviewer` by intent, with a sequential fallback for tools that run one agent at a time or none (ADR-0091).
- **FR-002**: `af-reviewer` MUST NOT rely on preloaded skills; its body names the checklist file and the severity scale (ADR-0091).
- **FR-003**: Skills MUST name their own files relative to the skill and other files from the repository root, never a tool's install directory (ADR-0091).
- **FR-004**: `af-grilling` and `af-merge` MUST describe helper agents and long-running commands by intent.
- **FR-005**: GR-GIT-002's example MUST name the agent generically.
- **FR-006**: The generated files MUST be regenerated (`factory_sync.py --check` passes).
- **FR-007**: The generator MUST accept `Agent` in an agent source's `tools` (ADR-0091), without adding it to `af-reviewer`.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The search of User Story 3 finds no instruction in `skills/`, `agents/` or `policies/`.
- **SC-002**: The evals of `af-code-review` include `en-one-at-a-time`; the local checks pass.

## Assumptions

- Whether VS Code honours `include-custom-instructions` and nesting is tested by T-64; this item works without either (flat first).

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #465 | issue body, 2026-12-10 | the scope and the acceptance |
| FR-58 | accepted 2026-12-10 | Copilot parity, the requirement this item serves |
| ADR-0086 | accepted 2026-12-10 | the Copilot harness, no Local-only features |
| ADR-0091 | accepted 2026-12-10 | portable workers, delegation by intent, flat first, explicit checklist |
| ADR-0029 | accepted | agent sources and their fields |
| ADR-0030 | accepted | review by axes, one reviewer per axis |
| ADR-0017 | accepted | generated rules with path patterns |
| GR-GIT-002 | `policies/git/POLICY.md` | the trailer example |
