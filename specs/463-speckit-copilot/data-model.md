# Data model: Spec Kit for GitHub Copilot

## Spec Kit pin (`.factory/speckit.lock.json`)

| Field | Value after this change | Rule |
|---|---|---|
| `version`, `tag`, `commit`, `released` | `1.5.0`, `v1.5.0`, `5e688358d1b016b4ea9ff0c06d463e0a526bdecf`, `2026-12-09` | the tag's commit |
| `integrations` | `["claude", "copilot"]` | ordered; the first is the default and is installed first |
| `extensions`, `presets`, `bundles`, `owned_files_excluded_from_drift` | unchanged | – |

## Install sequence (`install_speckit`, `check_speckit_drift.fresh_install`)

1. `specify init --here --integration <first> --script <script> --non-interactive --ignore-agent-tools`
2. for each further integration: `specify integration install <key> --script <script> --force`
3. for each extension: `specify extension add --dev <source>`
4. for each preset: `specify preset add --dev <source> --priority <p>`
5. for each bundle: `specify bundle install <source> --offline`
6. when there is a further integration: `specify integration use <key>` for each further one,
   then `specify integration use <first>`

With one integration the sequence is the one of 1.4.5 (steps 1, 3–5).

## Managed Spec Kit paths (`SPECKIT_PATHS`)

| | Patterns |
|---|---|
| include | `.specify/**`, `.claude/skills/speckit-*/**`, `.github/skills/speckit-*/**` |
| exclude | `.specify/memory/constitution.md`, `.specify/templates/overrides/**` |

`.specify/integrations/copilot.manifest.json` is under `.specify/**`. `.github/skills/af-*` and
every other `.github` path are outside.

## Skills directories by integration (drift check)

| Integration | Skills directory |
|---|---|
| `claude` | `.claude/skills` |
| `copilot` | `.github/skills` |

## `.vscode/settings.json` (template and core)

```json
{
  "terminal.integrated.env.linux": {"SPECKIT_PYTHON_EXECUTABLE": "scripts/speckit-python"},
  "terminal.integrated.env.osx": {"SPECKIT_PYTHON_EXECUTABLE": "scripts/speckit-python"},
  "terminal.integrated.env.windows": {"SPECKIT_PYTHON_EXECUTABLE": "scripts/speckit-python"}
}
```
