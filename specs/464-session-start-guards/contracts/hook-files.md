# Contract: hook files

## `.claude/settings.json` (managed; core and products)

```json
"hooks": {
  "SessionStart": [{"matcher": "startup", "hooks": [{"type": "command",
    "command": "python3 \"$CLAUDE_PROJECT_DIR/scripts/factory_status.py\" --brief --format claude --offline --root \"$CLAUDE_PROJECT_DIR\"",
    "timeout": 30}]}],
  "PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command",
    "command": "python3 \"$CLAUDE_PROJECT_DIR/scripts/hooks/agent_guard.py\" --format claude",
    "timeout": 10}]}]
}
```

`env` and `permissions` stay as they are.

## `.github/hooks/af-session.json` (Copilot target)

```json
{
  "version": 1,
  "hooks": {
    "sessionStart": [
      {
        "type": "command",
        "bash": "python3 scripts/factory_status.py --brief --format copilot --offline",
        "powershell": "python scripts/factory_status.py --brief --format copilot --offline",
        "cwd": ".",
        "timeoutSec": 30
      }
    ]
  }
}
```

## `.github/hooks/af-guard.json` (Copilot target)

```json
{
  "version": 1,
  "hooks": {
    "preToolUse": [
      {
        "type": "command",
        "bash": "python3 scripts/hooks/agent_guard.py --format copilot",
        "powershell": "python scripts/hooks/agent_guard.py --format copilot",
        "cwd": ".",
        "timeoutSec": 10
      }
    ]
  }
}
```

No entry has `type: "prompt"`. Both files are generated (`factory sync --check` compares them), written for every
profile that lists `copilot`, and orphans when it does not.

## Copilot instructions (ADR-0103)

| `agents` | `.github/instructions/af-*` |
|---|---|
| `[claude, copilot]` (also the default) | not written; existing files are orphans |
| `[copilot]` | written |
| `[claude]` | not written (no Copilot target) |
