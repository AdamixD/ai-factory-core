# Feature Specification: Spec Kit for GitHub Copilot

**Feature Branch**: `feat/463-speckit-copilot`

**Created**: 2026-12-10

**Status**: Draft

**Input**: User description: "Issue #463, type feat. US-43 (E6 #459, track C2): Spec Kit for GitHub Copilot – the pin at Spec Kit 1.5.0 and both integrations (grounded input: the feature grilling of #463, 2026-12-10; FR-58, ADR-0087)."

## Clarifications

### Session 2026-12-10 (feature grilling of #463, `af-grilling`; answered by the coordinator on the maintainer's delegation)

Facts checked before the grilling, by installing Spec Kit 1.5.0 (tag `v1.5.0`, commit
`5e688358d1b016b4ea9ff0c06d463e0a526bdecf`) into an empty directory with core's extension,
preset and bundle: the release notes of 1.4.6 to 1.5.0 name no breaking change for presets,
extensions or bundles, and 1.4.6 keeps other installed integrations on a re-init (#5536).
`specify integration install copilot` needs `--force` beside an installed `claude` and writes only
`.github/skills/speckit-<command>/SKILL.md` for the nine core commands,
`.specify/integrations/copilot.manifest.json` and the list of installed integrations in
`.specify/integration.json`; it writes no `.github/hooks/speckit.json` (that file holds extension
*events*; core's extension has only the `before_specify` hook in `.specify/extensions.yml`, which
the Copilot `speckit-specify` skill reads the same way) and no `.vscode/settings.json` (only the
`--commands` layout writes it). Core's presets carry templates only, no commands. An extension
command registers only for the active integration (upstream #2948, by design); an inactive
integration receives it when `specify integration use` selects it.

- Q: How does the extension command `speckit.ai-factory.feature` reach Copilot? → A: after the
  extensions, presets and bundles, the installer runs `specify integration use copilot` and then
  `specify integration use claude`, so Spec Kit renders both skills itself and core keeps no
  renderer of its own. The Claude skill `.claude/skills/speckit-ai-factory-feature/SKILL.md`
  changes once from a `--dev` symbolic link to a regular file with the same content; the pull
  request says so.
- Q: Which integration is the default? → A: `claude` (`ai: claude` in `.specify/init-options.json`).
- Q: Does `.github/hooks/speckit.json` join the managed Spec Kit paths? → A: no. The managed
  paths cover what the 1.5.0 install writes: `.github/skills/speckit-*` and
  `.specify/integrations/copilot.manifest.json`. That point of issue #463 is dropped because the
  install test did not confirm it; a change that brings an extension with events adds the path.
- Q: How does `SPECKIT_PYTHON_EXECUTABLE` reach the Copilot agent's terminal? → A: through
  `.vscode/settings.json` with `terminal.integrated.env.linux`, `.osx` and `.windows` set to
  `scripts/speckit-python`: a template file that `factory init` writes once, core's own copy, and
  `!.vscode/settings.json` in the template's and core's `.gitignore`. It is not a managed file:
  `.vscode/*` is git-ignored in existing products, so product sync could not stage it, and a
  managed file would overwrite a product's own VS Code settings. Existing products keep the
  `export` line of `AGENTS.md`; T-64 (T7) checks that the agent's terminal receives the variable.
- Q: What about a product that will set `agents: [claude]` (the profile key of US-42)? → A: this
  change installs both integrations in every repository (one lock in core); filtering Spec Kit's
  Copilot files by `agents` is a follow-up of US-42, noted on #462.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Spec Kit commands in a new product's Copilot harness (Priority: P1)

A developer creates a product with `factory init` and opens it in VS Code with GitHub Copilot.
The Spec Kit commands (`/speckit-specify`, `/speckit-plan`, …) and core's extension command
`/speckit-ai-factory-feature` are available as Copilot skills, under the same names as in Claude
Code, without any manual install step.

**Why this priority**: it is the point of the story; without it no process step that uses Spec
Kit can run in the Copilot harness (FR-58).

**Independent Test**: run `factory init` for a new product and list `.github/skills/speckit-*`:
the nine core commands and the extension command are there, and the Claude skills are unchanged.

**Acceptance Scenarios**:

1. **Given** core pins Spec Kit 1.5.0 with the integrations `claude` and `copilot`, **When**
   `factory init` creates a product, **Then** the product has `.claude/skills/speckit-<command>`
   and `.github/skills/speckit-<command>` for each of the nine core commands and for
   `speckit-ai-factory-feature`, and `.specify/integrations/copilot.manifest.json`.
2. **Given** that product, **When** its Spec Kit state is read, **Then** the default integration
   is `claude` and both integrations are listed as installed.
3. **Given** that product, **When** VS Code opens it, **Then** `.vscode/settings.json` sets
   `SPECKIT_PYTHON_EXECUTABLE` for the integrated terminal on Linux, macOS and Windows, and the
   file is tracked by git.

---

### User Story 2 - Existing products get the Copilot integration through product sync (Priority: P1)

A product created before this change runs product sync from the release that contains it. The
sync pull request brings the new Spec Kit pin and the Copilot integration's files and is clean:
it changes only Spec Kit files, and a second sync changes nothing.

**Why this priority**: every existing product must reach the same state as a new one, and a
broken sync blocks every later core release.

**Independent Test**: sync a product made at the old pin with core at this change: the Spec Kit
paths equal a fresh install, `--check` then passes, and nothing outside the Spec Kit paths changed.

**Acceptance Scenarios**:

1. **Given** a product at Spec Kit 1.4.5 with only the Claude integration, **When** product sync
   runs from this change, **Then** its Spec Kit paths equal a fresh install at 1.5.0 with both
   integrations, including `.github/skills/speckit-*` and the Copilot manifest.
2. **Given** that synced product, **When** sync runs again or `--check` runs, **Then** nothing
   changes and no difference is reported.
3. **Given** a product with a hand edit in `.github/skills/speckit-plan/SKILL.md`, **When** sync
   runs, **Then** the file is replaced by the install's copy, like any Spec Kit file.

---

### User Story 3 - Core's own process and its drift check cover both integrations (Priority: P2)

The core maintainer works core itself from VS Code with Copilot as well as from Claude Code. Core
holds its own install of Spec Kit at the pin with both integrations (ADR-0014), and the CI drift
check fails when any installed Spec Kit file, Copilot ones included, differs from the pinned
upstream with core's extension, presets and bundles.

**Why this priority**: core is built with its own process; drift in the Copilot files would go
unnoticed otherwise.

**Independent Test**: run the drift check on core after the reinstall: it passes; edit one
Copilot skill: it fails and names the file.

**Acceptance Scenarios**:

1. **Given** core reinstalled at 1.5.0 with both integrations, **When** the drift check runs
   online, **Then** every step passes.
2. **Given** a hand edit in `.github/skills/speckit-tasks/SKILL.md` or in
   `.github/skills/speckit-ai-factory-feature/SKILL.md`, **When** the drift check runs, **Then**
   it fails and names that file.
3. **Given** a pull request that only syncs Spec Kit files in a product, **When** the sync
   exemption judges it, **Then** the Copilot files count as Spec Kit paths like the Claude ones.

### Edge Cases

- A repository whose `.github/skills` or `.github` directory is a symbolic link: sync refuses to
  write through it, as it does for `.claude/skills` today.
- A git-ignored file (editor or OS file) under `.github/skills/speckit-*`: sync neither replaces,
  removes nor compares it.
- `.github/skills/af-*` (generated by US-42 later) and other files under `.github/` are not Spec
  Kit paths: sync and the exemption never touch or exempt them.
- A product that already has its own `.vscode/settings.json`: product sync does not change it.
- The `export` fallback in `AGENTS.md` stays for terminals that do not read the VS Code setting.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The Spec Kit pin MUST name release 1.5.0 (tag, commit, release date) and list the
  integrations `claude` and `copilot`, in that order.
- **FR-002**: The Spec Kit install used by `factory init`, product sync and the Spec Kit upgrade
  MUST install every integration of the pin, the first one as the default, then core's
  extensions, presets and bundles, and then make each extension command available to every
  integration through Spec Kit itself, ending with the first integration as the default.
- **FR-003**: The managed Spec Kit paths MUST include `.github/skills/speckit-*` (everything
  below each such directory) beside `.specify/**` and `.claude/skills/speckit-*`, in the
  generator and in the sync exemption, which stay equal.
- **FR-004**: Product sync MUST replace, compare, refuse symbolic-link parents and ignore
  git-ignored files under `.github/skills/speckit-*` the same way it does under
  `.claude/skills/speckit-*`.
- **FR-005**: The drift check MUST install the pin with every integration in the same way as
  FR-002 and compare every manifest-listed file and every extension skill of every integration,
  failing on a missing, extra or differing file.
- **FR-006**: Core MUST hold its own Spec Kit install at the pin with both integrations, made by
  the same steps (ADR-0014), so the drift check passes on core.
- **FR-007**: `factory init` MUST write `.vscode/settings.json` once, setting
  `SPECKIT_PYTHON_EXECUTABLE` to `scripts/speckit-python` in `terminal.integrated.env.linux`,
  `.osx` and `.windows`, and the template's `.gitignore` MUST let git track that file; core MUST
  hold the same file, tracked.
- **FR-008**: Product sync MUST NOT write or change `.vscode/settings.json`.
- **FR-009**: The CI init smoke MUST assert, in the product it creates, the Copilot skills of the
  core commands and of the extension command, the Copilot manifest, `claude` as the default
  integration and the tracked `.vscode/settings.json`.
- **FR-010**: The Spec Kit documentation of core (`docs/tech.md`, `docs/structure.md`) MUST name
  both integrations, the managed Copilot paths, the `integration use` step and the VS Code
  setting with its `AGENTS.md` fallback.

### Key Entities

- **Spec Kit pin** (`.factory/speckit.lock.json`): version, tag, commit, release date, script
  type, integrations (ordered, first is default), extensions, presets, bundles, files excluded
  from drift.
- **Managed Spec Kit paths**: the path patterns that sync replaces and compares and the exemption
  treats as installed by Spec Kit.
- **Integration manifest** (`.specify/integrations/<key>.manifest.json`): the files one
  integration installed, with their hashes and the Spec Kit version.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A product created by `factory init` has 10 Spec Kit skills for Copilot (9 core
  commands and 1 extension command) and the same 10 for Claude Code, with no manual step.
- **SC-002**: The drift check passes on core with both integrations and fails on a one-byte edit
  of any Copilot Spec Kit skill.
- **SC-003**: Product sync of a product at the previous pin changes only Spec Kit paths, and a
  second sync changes 0 files.
- **SC-004**: Apart from the one symbolic link becoming a regular file, the Claude skills of a
  fresh install differ from the previous pin's only where Spec Kit 1.5.0 changed them.
- **SC-005**: Every existing check of core (unit tests, generator tests, init smoke, drift check)
  passes on the change.

## Assumptions

- Spec Kit 1.5.0 is the current release on 2026-12-10 and has the skills layout of the Copilot
  integration (ADR-0087).
- `specify integration use` rescaffolds extension commands for the selected integration and
  leaves the other integration's extension skills in place (verified in the install test).
- Whether the Copilot agent's terminal receives `terminal.integrated.env.*` is checked by T-64;
  if it does not, only the delivery of the variable changes.
- The generator's `copilot` target (US-42), the hook files `.github/hooks/af-*` (US-44), the
  tool-neutral skills and agents (T-65) and the template docs naming Copilot files (T-66) are
  separate items.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #463 | issue body, 2026-12-10 | scope and acceptance of US-43 |
| US-43 | `docs/roadmap.md`, E6 | the roadmap item |
| FR-58 | `docs/requirements/requirements.md` | Copilot parity |
| FR-35 | `docs/requirements/requirements.md` | `factory init` installs Spec Kit at the pin |
| ADR-0087 | accepted 2026-12-10 | both integrations, managed paths, the VS Code variable |
| ADR-0092 | proposed 2026-12-10 (review round 1, R1-1 and R1-4) | refines ADR-0087 and ADR-0008: Spec Kit renders the extension skills through `integration use`; `.github/hooks/speckit.json` is not managed (Clarifications Q1, Q3) |
| ADR-0008 | accepted 2026-11-28 | extension commands delivered to both tools |
| ADR-0005 | accepted | Spec Kit integrations |
| ADR-0014 | accepted | core installs its own process from HEAD |
| ADR-0027 | accepted | presets, bundles and `SPECKIT_PYTHON_EXECUTABLE` |
| ADR-0086 | accepted 2026-12-10 | no repository hooks in the organisation's Copilot |
| https://github.com/github/spec-kit/releases/tag/v1.5.0 | commit `5e688358d1b016b4ea9ff0c06d463e0a526bdecf`, released 2026-12-09 | the pin and its release notes (1.4.6 to 1.5.0) |
| https://github.com/github/spec-kit | `src/specify_cli/integrations/copilot/__init__.py`, `src/specify_cli/extensions/__init__.py` at `v1.5.0` | the Copilot skills layout and the active-integration registration of extension commands |
