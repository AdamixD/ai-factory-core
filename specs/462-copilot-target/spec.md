# Feature Specification: The `copilot` target of `factory sync`

**Feature Branch**: `feat/462-copilot-target`

**Created**: 2026-12-10

**Status**: Draft

**Input**: User description: "Issue #462, type feat. US-42 (E6 #459, track C1): the `copilot` target of `factory sync` – the profile key `agents`, `.github/skills`, `.github/instructions` with `applyTo`, `.github/agents` with the delegation tool and `include-custom-instructions`, `--check`, orphans, product sync and the CI init smoke (grounded input: the feature grilling of #462, 2026-12-10; FR-58, ADR-0087, ADR-0091)."

## Clarifications

### Session 2026-12-10 (feature grilling of #462, `af-grilling`; answered by the coordinator on the maintainer's delegation)

Facts checked before the grilling: `build()` in `generator/factory/__init__.py` renders every
target and collects every target's files on disk, and product sync, its manifest and the sync
exemption all work from `build()`, so a second target reaches `--check`, orphan removal and
product sync without a change of their own. No stack's file-class glob contains `{a,b}` braces,
so a comma-separated `applyTo` is unambiguous. The Copilot custom-agent tool names are `read`,
`edit`, `search`, `execute`, `agent`, `web` and `todo`; `Task` (not `Agent`) is an alias of
`agent`. The owner's comment on #462 (from the US-43 grilling) asks this item to filter Spec Kit's
Copilot files by `agents`. T-64 (#461), on which the roadmap row depends, has no results yet.

- Q: Build before T-64's results? → A: yes, from ADR-0087, ADR-0091 and the documented VS Code
  locations; T-64 can only narrow the target, which takes a new ADR (ADR-0087).
- Q: Which tool names does a Copilot agent get? → A: every source tool maps to Copilot's tool
  name (`Read` `read`, `Edit` and `Write` `edit`, `Grep` and `Glob` `search`, `Bash` `execute`,
  `WebFetch` and `WebSearch` `web`, `TodoWrite` `todo`, `Agent` `agent`), without duplicates, in
  source order; an agent without `tools` gets none (every tool).
- Q: Which frontmatter does a Copilot agent get? → A: `name`, `description`, `tools`, `skills`
  (when the source has them) and `include-custom-instructions: true`; no `metadata` (core's own
  selector), no `model`, no Local-only field. The body is the source's, byte for byte.
- Q: What do instructions look like? → A: `applyTo` with the domain's globs as one quoted,
  comma-separated string, `"**"` for an `always` domain; the body of the Claude rule; no
  `description` or `excludeAgent`; no file for a path-scoped domain without globs.
- Q: How does the profile select the tools? → A: `agents:` lists `claude` and `copilot`; missing
  means both; not a list, empty, an unknown value or a duplicate is one error naming the key. Core
  and the product template write it explicitly. The files of a target the profile does not list
  are orphans. `.factory/file-classes.json` moves to the tool-neutral step; `CLAUDE.md` stays
  with the Claude target.
- Q: Does `agents` also select the Spec Kit integrations (the comment on #462)? → A: yes, in this
  item: init and product sync install the lock's integrations that `agents` lists, in the lock's
  order; the lock keeps both. Core lists both, so its drift check keeps installing every
  integration of the lock.
- Q: How does a new product choose its tools, and what does CI check? → A: `factory_init.py
  --agents claude,copilot` (default both) fills `agents:` in the template profile. The init smoke
  asserts the Copilot files in the default product and creates the react product with
  `--agents claude`, asserting no Copilot file of the generator or of Spec Kit, and a passing
  product-mode `--check`.
- Q: Which shared files and documents does this item change? → A: `docs/tech.md` (with the
  deferred finding R3-1 of #474), `docs/structure.md`, the generated-file lists of `AGENTS.md`
  and `factory_sync.py`'s docstring; the template's `AGENTS.md`, the constitution template and
  `policies/README.md` stay T-66's; FR-58 stays `accepted` until E6 is done. No new ID.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Core's skills, rules and agents in the VS Code Copilot harness (Priority: P1)

A developer opens core or a product in VS Code with GitHub Copilot (Copilot harness). The `af-*`
skills, the policies as scoped instructions and the `af-reviewer` agent are found in the locations
the harness documents, generated from the same sources as the Claude Code files.

**Why this priority**: it is the point of the story; without these files no AI Factory step runs
in Copilot (FR-58).

**Independent Test**: run `factory sync` in a repository without `agents:` and list
`.github/skills/af-*`, `.github/instructions/af-*.instructions.md` and
`.github/agents/af-*.agent.md`.

**Acceptance Scenarios**:

1. **Given** a profile without `agents:`, **When** `factory sync` runs, **Then** every selected
   skill is under `.github/skills/af-*` byte for byte as under `.claude/skills/af-*`.
2. **Given** a policy domain with path globs, **When** sync runs, **Then**
   `.github/instructions/af-<domain>.instructions.md` has `applyTo` with those globs,
   comma-separated, and the body of `.claude/rules/af-<domain>.md`; an `always` domain gets
   `applyTo: "**"`.
3. **Given** an agent source with `tools: Read, Grep, Glob, Bash`, **When** sync runs, **Then**
   `.github/agents/af-<name>.agent.md` has `tools: [read, search, execute]`,
   `include-custom-instructions: true`, no `model` and no `metadata`, and the source's body.
4. **Given** an agent source naming `Agent`, **When** sync runs, **Then** its Copilot agent lists
   `agent` (the delegation tool, ADR-0091).

---

### User Story 2 - Generated Copilot files are checked and cleaned like the Claude ones (Priority: P1)

A maintainer changes a source and forgets to sync, edits a generated Copilot file by hand, or
removes a skill. CI `Generated files` fails and names the file; sync rewrites it or removes the
orphan; product sync carries the Copilot files to products.

**Why this priority**: generated files that drift silently would break the one-source rule
(ADR-0008, FR-58).

**Independent Test**: edit a generated Copilot file, add an orphan, run `--check` (fails, names
both), run sync (fixes both).

**Acceptance Scenarios**:

1. **Given** a hand-edited `.github/agents/af-reviewer.agent.md`, **When** `--check` runs,
   **Then** it fails and names the file as differing.
2. **Given** `.github/skills/af-gone/` with no source, **When** sync runs, **Then** it is removed,
   and `.github/skills/speckit-*` and non-`af-*` files under `.github/` stay.
3. **Given** a product synced from a core with this change, **When** product sync runs, **Then**
   the Copilot files are written, recorded in the manifest and compared by `--check` like the
   Claude files.

---

### User Story 3 - A product worked only in Claude Code (Priority: P2)

A product owner who works only in Claude Code creates the product with `--agents claude`, or sets
`agents: [claude]` in an existing product. The product has no Copilot files: neither the
generated ones nor Spec Kit's Copilot integration.

**Why this priority**: two copies of every skill cost review effort in products that never use
Copilot (ADR-0087 consequences); the owner's comment on #462 asks for the Spec Kit side.

**Independent Test**: `factory init --agents claude`, list `.github/`; set `agents: [claude]` in a
product that has both and run sync.

**Acceptance Scenarios**:

1. **Given** `factory init --agents claude`, **When** it finishes, **Then** the profile says
   `agents: [claude]`, Spec Kit has only the `claude` integration and there is no
   `.github/skills`, `.github/instructions` or `.github/agents`.
2. **Given** a product with both tools, **When** `agents: [claude]` is set and product sync runs,
   **Then** the generated Copilot files and Spec Kit's Copilot files are removed.
3. **Given** `agents: [copilot]`, **When** sync runs, **Then** `CLAUDE.md`, `.claude/rules/af-*`,
   `.claude/skills/af-*` and `.claude/agents/af-*` are removed and `.factory/file-classes.json`
   stays.

### Edge Cases

- `agents:` empty, not a list, with an unknown value or a duplicate: sync, init and product sync
  refuse with one error naming the key and write nothing.
- A lock without any integration that `agents` lists: init and product sync refuse with an error
  naming both lists.
- A path-scoped policy domain without globs in the profile: no instructions file, as no rule file.
- A hand-written `.github/instructions/team.instructions.md` or `.github/agents/team.agent.md`:
  never touched (only `af-*` belongs to the generator).
- The hook files `.github/hooks/af-*.json` are not written here (US-44 adds them with their
  scripts).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The profile MUST accept `agents:`, a list of `claude` and `copilot`; a missing key
  MUST mean both; a value that is not a non-empty list of known, distinct tools MUST be an error
  naming the key.
- **FR-002**: For `copilot`, `factory sync` MUST write
  `.github/instructions/af-<domain>.instructions.md` per selected policy domain, with `applyTo`
  the domain's resolved globs as one comma-separated string (`"**"` for `always`) and the body of
  the Claude rule, and no file for a path-scoped domain without globs.
- **FR-003**: For `copilot`, sync MUST write `.github/skills/af-*`, the same skills and bytes as
  `.claude/skills/af-*`.
- **FR-004**: For `copilot`, sync MUST write `.github/agents/af-<name>.agent.md` per selected
  agent with `name`, `description`, `tools` mapped to Copilot's tool names (`Agent` to `agent`),
  `skills` when present and `include-custom-instructions: true`, without `metadata`, `model` or
  any Local-only field, and with the source's body unchanged.
- **FR-005**: Sync MUST render only the targets `agents` lists; the files of the other target MUST
  be orphans (removed by sync, reported by `--check`); `.factory/file-classes.json` MUST be
  written whatever `agents` lists.
- **FR-006**: `--check`, orphan removal and product sync (its manifest included) MUST cover the
  Copilot files, and leave `.github/skills/speckit-*` and files without the `af-` prefix alone.
- **FR-007**: `factory init` and product sync MUST install only the Spec Kit integrations of the
  lock that `agents` lists, in the lock's order (the first is the default); `factory_init.py`
  MUST take `--agents` (default both) and write it into the profile.
- **FR-008**: The CI init smoke MUST assert the Copilot files in a product with both tools and
  their absence, Spec Kit's included, in a product created with `--agents claude`.
- **FR-009**: Core's and the template's profiles MUST write `agents:`; core's MUST list both.
- **FR-010**: `docs/tech.md`, `docs/structure.md`, `AGENTS.md` (its generated-file lists) and
  the `factory_sync.py` docstring MUST name the Copilot outputs and the profile key.

### Key Entities

- **Profile key `agents`**: the agent tools a repository is worked with, from `claude` and
  `copilot`; selects the generator targets and the Spec Kit integrations.
- **Copilot target**: the generated `.github/instructions/af-*`, `.github/skills/af-*` and
  `.github/agents/af-*` of a repository.
- **Tool-name map**: each source tool (Claude's names) to Copilot's tool name.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: `uv run generator/factory_sync.py --check` passes in core with both targets.
- **SC-002**: A product created by `factory init` has as many `.github/skills/af-*` skills as
  `.claude/skills/af-*`, one instructions file per rule file and one Copilot agent per Claude
  agent.
- **SC-003**: A product created with `--agents claude` has 0 files under `.github/skills`,
  `.github/instructions` and `.github/agents`, and its product-mode `--check` passes.
- **SC-004**: Every existing check of core (unit tests, generator tests, init smoke) passes on the
  change.

## Assumptions

- The VS Code Copilot harness reads `.github/skills`, `.github/instructions` (with `applyTo`) and
  `.github/agents` as documented (ADR-0087); T-64 confirms it, and a narrowing takes a new ADR.
- Whether VS Code forwards `include-custom-instructions` is unverified (ADR-0091); the field is
  written anyway and the agent's body names its checks itself (T-65).
- Core's profile lists both tools, so the Spec Kit drift check (core only) keeps installing every
  integration of the lock.
- The hook files (US-44), the template's docs naming the Copilot files (T-66) and a Copilot pilot
  (T-69) are separate items; a future executor agent gets the delegation tool from `Agent` in its
  source and `include-custom-instructions` from this target.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #462 | issue body and the owner's comment, 2026-12-10 | scope, acceptance; Spec Kit filtered by `agents` |
| #474 | R3-1, 2026-12-10 | the wording of the `Agent` mapping in `docs/tech.md` |
| US-42 | `docs/roadmap.md`, E6 | the roadmap item |
| FR-58 | `docs/requirements/requirements.md` | Copilot parity |
| FR-44 | `docs/requirements/requirements.md` | the Claude target, unchanged |
| CR-021 | `docs/requirements/changes.md` | the change request of E6 |
| ADR-0086 | accepted 2026-12-10 | the Copilot harness; no Local-only feature |
| ADR-0087 | accepted 2026-12-10 | the Copilot target, the profile key, generated and checked |
| ADR-0091 | accepted 2026-12-10 | `Agent` to `agent`, `include-custom-instructions`, no `model` |
| ADR-0092 | accepted 2026-12-10 | the Spec Kit paths the install writes |
| ADR-0017, ADR-0026, ADR-0029, ADR-0030 | accepted | rules per domain, skill selection, agent sources, file classes for review |
| https://code.visualstudio.com/docs/agents/reference/custom-agent-file-reference | read 2026-12-10 (vault research note of 2026-12-10) | agent frontmatter and tool names of the Copilot harness |
| https://code.visualstudio.com/docs/agents/reference/custom-instructions-reference | read 2026-12-10 (vault research note of 2026-12-10) | `applyTo`, comma-separated globs |
| https://code.visualstudio.com/docs/agents/reference/agent-skills-reference | read 2026-12-10 (vault research note of 2026-12-10) | `.github/skills` |
