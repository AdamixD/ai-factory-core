# Feature Specification: Agent target of `factory sync`

**Feature Branch**: `feat/52-agent-target`

**Created**: 2026-11-30

**Status**: Draft

**Input**: Issue #52, roadmap F1.12: "`factory sync` gets an agent target. Neutral
agent sources `agents/<name>.md` (ADR-0008: one source for Claude Code and GitHub
Copilot) are generated into `.claude/agents/af-<name>.md`, with frontmatter
validation, `--check` (orphans removed like skills), tests in `generator/tests/`.
Agents are selected per profile with the same `scope` selectors as skills and
policies (ADR-0026)." Cites FR-03; ADR-0008, ADR-0017, ADR-0020, ADR-0026. Adds
ADR-0029. Unblocks F1.4 PR 3 (`af-reviewer`) and F1.6 PR 5 (`reviewer-ui`).

## Clarifications

### Session 2026-11-30 (maintainer, feature grilling before specify)

- Q: What does an agent source look like? → A: One file `agents/af-<name>.md`
  (YAML frontmatter and a Markdown body, the body is the agent's prompt). The
  `af-` prefix is part of the source name, as for skills; the output is
  `.claude/agents/af-<name>.md` with the same name.
- Q: Where does an agent declare the repositories that get it? → A: In
  `metadata.scope`, with the selector grammar of ADR-0026 (`org`,
  `kind:<core|product>`, `stack:<name>`, `type:<name>`); without it the agent is
  `org`. An agent dropped from a repository's selection is removed as an orphan.
- Q: Which frontmatter fields does a source allow, and what is written? → A: A
  closed tool-neutral set: `name`, `description`, `tools`, `skills`, `metadata`.
  Any other field, or frontmatter that is not valid YAML, fails sync and nothing
  is written. The output is a byte copy of the source (Claude Code ignores
  `metadata`). Tool-specific blocks (`claude:`, `copilot:`) come when the first
  agent needs one.
- Q: How are `tools` and `model` handled? → A: `tools` is a comma-separated string
  of Claude Code tool names that GitHub Copilot accepts as aliases: `Read`,
  `Edit`, `Write`, `Grep`, `Glob`, `Bash`, `WebFetch`, `WebSearch`, `TodoWrite`;
  without `tools` the agent gets every tool. `model` is not allowed: the agent
  inherits the session's model, because model names differ between the tools.
- Q: How is `skills` checked? → A: Every listed name is an `af-*` skill in
  `skills/` that the same profile selects; at most 32 names. Otherwise sync fails.
- Q: Does this change add a real agent? → A: No. Generator and test fixtures only;
  `af-reviewer` comes with F1.4 PR 3 and `reviewer-ui` with F1.6 PR 5.
- Q: Is the source contract recorded in an ADR? → A: Yes, a new core ADR
  (proposed), refining ADR-0008, ADR-0017, ADR-0020 and ADR-0026 without
  superseding them. Next free number on `develop`: ADR-0029.
- Defaults accepted with the grounded input: `name` equals the file name without
  `.md`, is kebab-case and starts with `af-`; `description` and the body are not
  empty; the body has at most 30,000 characters (the GitHub Copilot limit); the
  validator is part of the generator (no new dependency); files in
  `.claude/agents/` without the `af-` prefix are never touched.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A core maintainer ships an agent to the repositories that need it (Priority: P1)

A core maintainer writes `agents/af-<name>.md` with a description, a prompt and
optionally a scope, a tool list and skills to preload, and runs `factory sync`.
Every repository whose profile selects the agent gets `.claude/agents/af-<name>.md`
identical to the source; repositories whose profile does not select it do not.

**Why this priority**: it is the capability F1.4 PR 3 and F1.6 PR 5 wait for.

**Independent Test**: a fixture repository with two agents (one `org`, one
`kind:product`) is synced as core and as a product; the generated agent files are
byte copies of the selected sources only.

**Acceptance Scenarios**:

1. **Given** `agents/af-review.md` without a scope, **When** sync runs in core,
   **Then** `.claude/agents/af-review.md` exists and equals the source byte for byte.
2. **Given** an agent with `metadata.scope: "kind:product"`, **When** sync runs in
   core, **Then** no file is written for it; **When** sync runs into a product
   (`--target`), **Then** the product gets it.
3. **Given** an agent with `metadata.scope: "stack:react"`, **When** the profile
   lists stack `react`, **Then** the agent is generated; otherwise it is not.

---

### User Story 2 - A broken agent source fails sync before anything is written (Priority: P1)

A maintainer makes a mistake in an agent source (an unknown field, a `model`, a
tool name Copilot does not know, a skill the repository does not get, a name that
differs from the file). Sync names the file and the problem and writes nothing,
so no agent is silently skipped by Claude Code.

**Why this priority**: Claude Code skips an invalid agent file without an error
(research 2026-11-30); the generator is the only place that can catch it.

**Independent Test**: each invalid source in a fixture makes sync return an error
naming `agents/<file>` and the field, and leaves the output tree unchanged.

**Acceptance Scenarios**:

1. **Given** a source with a field outside `name`, `description`, `tools`,
   `skills`, `metadata` (for example `model` or `permissionMode`), **When** sync
   runs, **Then** it fails naming the file and the field.
2. **Given** a source whose `name` differs from its file name, lacks the `af-`
   prefix or is not kebab-case, **When** sync runs, **Then** it fails.
3. **Given** a source without frontmatter, with invalid YAML, an empty
   `description` or an empty body, **When** sync runs, **Then** it fails.
4. **Given** `tools: Read, Grep, Task`, **When** sync runs, **Then** it fails
   naming `Task` and listing the allowed tools.
5. **Given** `skills: [af-missing]` or a skill the profile does not select, or more
   than 32 skills, **When** sync runs, **Then** it fails naming the skill.
6. **Given** an unknown scope selector, kind or stack, **When** sync runs, **Then**
   it fails as for skills (ADR-0026).

---

### User Story 3 - `--check` and orphans cover agents (Priority: P2)

CI `Generated files` catches a hand-edited, missing or orphaned agent file in the
same way as skills and rules, and sync removes orphans it owns.

**Why this priority**: keeps generated agents in step with their sources (FR-03).

**Independent Test**: after sync, edit one agent, delete another and add
`.claude/agents/af-old.md`; `--check` reports differs, missing and orphaned; sync
restores and removes them while `.claude/agents/team.md` stays.

**Acceptance Scenarios**:

1. **Given** a synced repository, **When** a generated agent is edited, **Then**
   `--check` exits 1 and reports it as differing.
2. **Given** `.claude/agents/af-old.md` without a source, **When** sync runs,
   **Then** it is removed; a file without the `af-` prefix is kept.
3. **Given** no `agents/` directory, **When** sync runs, **Then** nothing changes
   compared with today's output.

### Edge Cases

- `agents/` contains a non-Markdown file, a subdirectory or editor litter
  (`.DS_Store`): sync fails for files and directories that are not
  `af-*.md`, ignores litter.
- Two sources cannot share a name because the name equals the file name.
- `tools` given as a YAML list instead of a string: an error (one form keeps the
  copy readable by both tools).
- `skills` given as a string: an error (Claude Code and Copilot read a list).
- `metadata` that is not a mapping, or `metadata` values that are not strings:
  an error, as in the Agent Skills format.
- `.claude/agents/` does not exist yet: it is created on the first agent.
- A product synced with `--target`: agents come from core's `agents/`, the
  profile from the product.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Sync MUST read every `agents/af-*.md` in the source root and, for
  each agent its profile selects, write `.claude/agents/<file>` as a byte copy.
- **FR-002**: Agent selection MUST use `metadata.scope` with the ADR-0026 grammar
  and the same matching as skills and policies; without a scope the agent is
  `org`.
- **FR-003**: Frontmatter MUST contain only `name`, `description`, `tools`,
  `skills` and `metadata`; `name` and `description` are required.
- **FR-004**: `name` MUST equal the file name without `.md`, start with `af-` and
  match lowercase letters, digits and single hyphens.
- **FR-005**: `description` MUST be a non-empty string; the body MUST be non-empty
  and at most 30,000 characters.
- **FR-006**: `tools`, when present, MUST be a comma-separated string of names
  from `Read`, `Edit`, `Write`, `Grep`, `Glob`, `Bash`, `WebFetch`, `WebSearch`,
  `TodoWrite`, without duplicates.
- **FR-007**: `skills`, when present, MUST be a list of 1 to 32 unique skill names,
  each a valid skill in `skills/` that the same profile selects.
- **FR-008**: `metadata`, when present, MUST be a mapping of string keys to string
  values.
- **FR-009**: Any validation error MUST be reported with the source path and stop
  sync before anything is written (existing behaviour for skills and policies).
- **FR-010**: `--check` MUST report generated agent files that differ, are missing
  or are orphaned; sync MUST remove orphaned `.claude/agents/af-*` files and never
  touch other files in `.claude/agents/`.
- **FR-011**: `docs/tech.md`, `docs/structure.md` and the generator's help text
  MUST describe the agent target; ADR-0029 (proposed) MUST record the source
  contract and its index row MUST be added.

### Key Entities

- **Agent source**: `agents/af-<name>.md`; frontmatter (`name`, `description`,
  `tools`, `skills`, `metadata.scope`) and a prompt body.
- **Generated agent**: `.claude/agents/af-<name>.md`, owned by `factory sync`.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: In a repository with agent sources, one sync run produces exactly one
  generated file per selected agent and none for the others (checked by tests).
- **SC-002**: Every invalid case of User Story 2 fails with a message naming the
  file, and no file in the output tree changes.
- **SC-003**: In core (no `agents/` today) sync and `--check` produce no change.
- **SC-004**: Every check in core `AGENTS.md` and `Init smoke` pass on the branch.

## Assumptions

- Claude Code reads `.claude/agents/*.md` and ignores unknown frontmatter keys
  such as `metadata` (Claude Code v2.1.332, research 2026-11-30); a live load
  test of a generated agent is part of F1.4 PR 3, not this change.
- VS Code reads `.claude/agents/` and maps Claude tool names; the Copilot target
  `.github/agents` stays in F2.5.
- No new third-party dependency: PyYAML 6.0.4 already parses frontmatter.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #52 | issue body, 2026-11-30 | decisions from feature grilling |
| FR-03 | requirements register | the generator produces agent files for both tools |
| ADR-0008 | accepted 2026-11-28 | one neutral source in `agents/` for `.claude/agents` and `.github/agents` |
| ADR-0017 | accepted 2026-11-29 | Claude target layout and ownership of `af-*` |
| ADR-0020 | accepted 2026-11-29 | generator scope, dependencies, orphan removal |
| ADR-0026 | accepted 2026-11-30 | scope selectors and per-profile selection |
| https://code.claude.com/docs/en/sub-agents | Claude Code v2.1.332, tag commit `eb8e6d2`, checked 2026-11-30 | subagent frontmatter fields, unknown fields ignored, invalid files skipped |
| https://docs.github.com/en/copilot/reference/custom-agents-configuration | checked 2026-11-30; VS Code 1.148.0 | Copilot fields, tool aliases, 30,000-character prompt limit |
| vault review "Format plików subagentów – Claude Code i Copilot custom agents 2026-11-30" | 2026-11-30 | full comparison of both formats |
