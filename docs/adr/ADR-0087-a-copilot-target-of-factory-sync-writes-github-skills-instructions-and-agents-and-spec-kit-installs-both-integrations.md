---
status: accepted
date: 2026-12-10
decision-date: 2026-12-10
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0005, ADR-0008, ADR-0017, ADR-0029
---
# ADR-0087 A `copilot` target of `factory sync` writes `.github` skills, instructions and agents, and Spec Kit installs both integrations

## Context and Problem Statement
ADR-0086 makes the VS Code Copilot harness core's second agent target. Today:
- `generator/factory/targets/__init__.py` returns only the Claude target, which writes
  `.claude/rules/af-<domain>.md` with `paths` (ADR-0017), `.claude/skills/af-*`,
  `.claude/agents/af-*` (ADR-0029) and `CLAUDE.md` (`@AGENTS.md`); `AGENTS.md` is shared.
- `.factory/speckit.lock.json` lists `"integrations": ["claude"]`, so the Spec Kit commands
  exist only as `.claude/skills/speckit-*`; the managed Spec Kit paths
  (`SPECKIT_PATHS` in `generator/factory/speckit.py`, `scripts/ci/sync_exemption.py`,
  `scripts/ci/check_speckit_drift.py`) cover only `.claude/skills/speckit-*`.
- `SPECKIT_PYTHON_EXECUTABLE` reaches Claude Code through `env` in `.claude/settings.json`;
  other terminals export it by hand (`AGENTS.md`).

The Copilot harness reads `AGENTS.md` (also nested), skills from `.github/skills` (and
`.agents/skills`), scoped instructions from `.github/instructions/*.instructions.md` with
`applyTo`, and custom agents from `.github/agents`. Whether it also reads `.claude/rules`,
`.claude/skills` and `.claude/agents` is documented for Copilot CLI but not for VS Code.
Spec Kit's Copilot integration installs its commands as skills `.github/skills/speckit-<name>`
(invoked as `/speckit-<name>`, the same names as in Claude Code) and a hook file
`.github/hooks/speckit.json`. ADR-0008 planned `.github/copilot-instructions.md` as a pointer to
`AGENTS.md`.

What does the generator write for Copilot, how does a repository choose its agents, and how is
Spec Kit installed for both?

## Decision Drivers
- One source of truth: `policies/`, `skills/` and `agents/` stay written once (ADR-0008).
- Rely only on what the Copilot harness documents, not on undocumented reading of `.claude/*`.
- No silent loading failures; generated files are checked in CI like the Claude ones (FR-44).
- No symlinks: products are also worked on Windows, where Git checks symlinks out as files.
- Spec Kit files stay installed by Spec Kit, never edited, and covered by the drift check.

## Considered Options
1. A generated `copilot` target writing `.github/skills`, `.github/instructions` and
   `.github/agents` from the same sources, chosen by a profile key `agents`; Spec Kit installs
   both integrations.
2. No Copilot target: rely on Copilot reading `.claude/*` and `AGENTS.md` directly.
3. Symlinks from `.github/skills` and `.github/agents` to the `.claude` directories.

## Decision Outcome
Chosen option: "1", because it uses only locations the Copilot harness documents and keeps one
source, at the cost of a second generated copy.

- **Profile key.** `.factory/factory.yaml` gets `agents:`, a list of `claude` and `copilot`;
  a missing key means both, in core and in products. `generator/factory/profile.py` validates
  it (an unknown value or an empty list is an error naming the key). The Claude target runs for
  `claude`, the Copilot target for `copilot`.
- **Copilot target.** For `copilot`, `factory sync` writes, beside the Claude files:
  - `.github/skills/af-*`: the same skills as `.claude/skills/af-*`, selected by the same
    profile (ADR-0026);
  - `.github/instructions/af-<domain>.instructions.md`: one file per policy domain with the
    same body as `.claude/rules/af-<domain>.md` and `applyTo` from the domain's `paths`
    (comma-separated globs); a domain with `applies-to: always` gets `applyTo: "**"`;
  - `.github/agents/af-<name>.agent.md`: one per agent of `agents/`, with the tool names and
    the Copilot-only fields mapped by US-42 after the empirical test T-64 (ADR-0091);
  - `.github/hooks/af-session.json` (`sessionStart`, ADR-0090) and `.github/hooks/af-guard.json`
    (`preToolUse`, ADR-0088); US-44 adds them to the target together with the scripts they call,
    so no hook file ships before its script.
  It writes no `.github/copilot-instructions.md` (the harness reads `AGENTS.md` itself; this
  replaces that row of ADR-0008), no prompt files and no Local-only field (ADR-0086).
  `AGENTS.md` stays the shared instructions file for both tools.
- **Generated and checked.** The Copilot files are generated files, never edited by hand:
  `factory sync --check` and product sync compare them, remove orphans of the target, and the
  CI init smoke asserts them for a product with `copilot`. The file classes and the
  documentation of generated files (`docs/structure.md`, `docs/tech.md`) name them.
- **Spec Kit.** The pin moves to the current Spec Kit release that has the skills layout of the
  Copilot integration (1.5.0 or later) and lists `"integrations": ["claude", "copilot"]`;
  `factory init` and the Spec Kit upgrade install both, `claude` first. The managed Spec Kit
  paths, the sync exemption and the drift check cover `.github/skills/speckit-*` and
  `.github/hooks/speckit.json`. When an extension or preset command registers only for the
  first integration, the generator delivers it to the other as a skill (ADR-0008); US-43 checks
  which case holds.
- **Spec Kit's Python.** For the Copilot agent's terminal, `.vscode/settings.json` sets
  `SPECKIT_PYTHON_EXECUTABLE` through `terminal.integrated.env.*`; T-64 checks that the agent's
  terminal receives it. The `export` line in `AGENTS.md` stays the fallback for any terminal.

### Consequences
- Good: everything Copilot needs is in documented locations; one source still drives both tools.
- Good: a product that works only in Claude Code sets `agents: [claude]` and gets no `.github`
  copies.
- Bad: two generated copies of every skill and agent in each repository (more files in pull
  requests of product sync).
- Bad: T-64 may show that Copilot reads some `.claude/*` files directly; narrowing the target
  then takes a new ADR, not a silent change.
- Bad: a Spec Kit upgrade becomes part of E6 (US-43), with its own drift and smoke work.

### Confirmation
- `uv run generator/factory_sync.py --check` fails on a changed or orphaned Copilot file;
  generator tests cover the profile key and both targets.
- The CI init smoke asserts `.github/skills/af-*`, `.github/instructions/af-*`,
  `.github/agents/af-*` and the `.github/hooks/af-*` files for a product with `copilot`, and their absence with `agents: [claude]`.
- `python3 scripts/ci/check_speckit_drift.py` passes with both integrations installed.
- T-64 and the pilot T-69 load the skills, instructions and agents in the Copilot harness.

## Pros and Cons of the Options

### 1. Generated `copilot` target
- Good: documented locations; checked in CI; the same source.
- Bad: duplicated generated files; a target to build.

### 2. Copilot reads `.claude/*` directly
- Good: no new files.
- Bad: undocumented for the VS Code Copilot harness; a missing skill or rule would fail
  silently; Copilot-only agent fields have no place.

### 3. Symlinks
- Good: one copy on disk.
- Bad: Git on Windows checks symlinks out as plain files by default; tools differ in following
  them; harder to check in CI.

## More Information
- Refines ADR-0008 (the Copilot outputs; no `.github/copilot-instructions.md`), ADR-0017 (the
  `applyTo` mapping of its domains), ADR-0029 (the Copilot agents target it left to F2.5) and
  ADR-0005 (both Spec Kit integrations).
- Related: FR-44, FR-58; ADR-0026, ADR-0086, ADR-0088, ADR-0090, ADR-0091; roadmap US-42, US-43,
  US-44, T-64.
- Sources (read 2026-12-10): VS Code agent skills reference
  https://code.visualstudio.com/docs/agents/reference/agent-skills-reference, custom
  instructions reference
  https://code.visualstudio.com/docs/agents/reference/custom-instructions-reference, Spec Kit's
  Copilot integration https://github.com/github/spec-kit (`src/specify_cli/integrations/copilot`).
