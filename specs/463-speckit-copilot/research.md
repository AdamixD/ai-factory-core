# Research: Spec Kit for GitHub Copilot

All findings come from installing Spec Kit 1.5.0 (commit
`5e688358d1b016b4ea9ff0c06d463e0a526bdecf`) into empty directories with core's extension
`ai-factory`, preset `ai-factory-base` and bundle `ai-factory` on 2026-12-10, and from its source
at tag `v1.5.0`.

## R1 The pin

- Decision: Spec Kit 1.5.0, tag `v1.5.0`, commit `5e688358d1b016b4ea9ff0c06d463e0a526bdecf`,
  released 2026-12-09 (the tag object `27337cc…` points to that commit).
- Rationale: the current release; it has the skills layout of the Copilot integration
  (ADR-0087). The release notes of 1.4.6 to 1.5.0 name no breaking change for presets,
  extensions or bundles; relevant fixes: "keep other installed integrations on re-init" (1.4.6,
  #5536), preset section and front-matter parsing fixes, PowerShell 5.1 deprecated (core uses
  `sh`).
- Alternatives: 1.4.9 (no reason to stop short of the current release).

## R2 The second integration

- Decision: `specify init --here --integration claude --script sh --non-interactive
  --ignore-agent-tools`, then `specify integration install copilot --script sh --force`.
- Rationale: `init` takes one integration; `integration install` adds more. Without `--force`
  it refuses ("multi-install is only automatic when all involved integrations are declared
  multi-install safe"). It writes `.github/skills/speckit-{analyze,checklist,clarify,
  constitution,converge,implement,plan,specify,tasks}/SKILL.md`,
  `.specify/integrations/copilot.manifest.json` and adds `copilot` to
  `.specify/integration.json`; the default stays `claude`.
- Alternatives: `specify init --integration copilot` first (rejected: ADR-0087 installs `claude`
  first and keeps it the default).

## R3 The extension command for Copilot

- Decision: after the extensions, presets and bundles, `specify integration use copilot` and
  then `specify integration use claude` (in general: `use` every further integration, then the
  first).
- Rationale: `ExtensionManager` registers extension commands for the active integration only
  (`extensions/__init__.py`, upstream #2948, by design); `integration use` rescaffolds them for
  the newly selected one and keeps the other's. The round trip leaves
  `.github/skills/speckit-ai-factory-feature/SKILL.md` (a regular file rendered by the Copilot
  integration) and turns `.claude/skills/speckit-ai-factory-feature/SKILL.md` from the `--dev`
  symbolic link into a regular file with the same bytes; `.specify/extensions/.registry` gains
  `registered_skills: ["speckit-ai-factory-feature"]`; `init-options.json` ends as before.
  Installing the extension while `copilot` is active instead leaves a link for Copilot and a
  file for Claude, and a later `extension add --force` with `claude` active removes the Copilot
  skill. Presets carry templates only, so they register no command.
- Alternatives: core renders the Copilot skill itself (ADR-0008's fallback; rejected in the
  grilling: an own renderer of Spec Kit's format drifts from upstream).

## R4 The hook file `.github/hooks/speckit.json`

- Decision: not managed.
- Rationale: the Copilot integration writes it only for extension *events*
  (`events_config_file`, `session_start` and so on); core's extension declares none, only the
  `before_specify` hook in `.specify/extensions.yml`, which the Copilot `speckit-specify` skill
  reads like the Claude one. The 1.5.0 install writes no such file (grilling Q3).

## R5 `SPECKIT_PYTHON_EXECUTABLE` in VS Code

- Decision: `.vscode/settings.json` with `terminal.integrated.env.linux`, `.osx` and `.windows`,
  each `{"SPECKIT_PYTHON_EXECUTABLE": "scripts/speckit-python"}`; a template file of
  `stacks/common/template/` (written once by `factory init`) and core's own file; `.gitignore`
  gains `!.vscode/settings.json` after `!.vscode/extensions.json`.
- Rationale: the same relative value as `.claude/settings.json` (Spec Kit's scripts run from the
  repository root). A managed file fails product sync's `git add` where `.vscode/*` is ignored
  and would overwrite product settings (grilling Q4). The Copilot integration's skills layout
  writes no `.vscode/settings.json`, so the file does not collide with Spec Kit.
- Open: T-64 (T7) checks that the Copilot agent's terminal receives the variable.

## R6 The drift check

- Decision: `fresh_install` runs the R2 and R3 sequence; `managed_files` already reads every
  `*.manifest.json`; `extension_files` reads `speckit-<extension>-*` under the skills directory
  of every integration of the lock (`claude` → `.claude/skills`, `copilot` → `.github/skills`).
- Rationale: the extension skills are in no manifest, so without the second directory a hand
  edit of the Copilot extension skill would go unnoticed.

## R7 Core's own reinstall

- Decision: install the pin into a temporary directory with `install_speckit` (the base preset
  and bundle, as the lock lists), then replace core's Spec Kit paths with it through
  `generator/factory/speckit.py` `apply` (constitution and overrides untouched), and take
  `.specify/init-options.json` from the fresh install as well (the drift check compares its
  `speckit_version` with the pin).
- Rationale: the same code path products use; nothing written by hand.

## R8 The reinstall procedures in `docs/tech.md`

- Decision: the extension reinstall (`specify extension add --dev … --force`) is followed by the
  `integration use` round trip, because `--force` re-registers only for the active integration
  and removes the Copilot skill (verified).
