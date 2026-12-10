# Data model: Session start and agent guards in both targets

## DenyList – `scripts/hooks/agent_guard.json`

```json
{
  "schema": 1,
  "protected-branches": ["main", "develop"],
  "rules": [
    {
      "id": "push-protected",
      "kind": "push-protected",
      "reason": "a push to main or develop; changes reach them only through the merge train (ADR-0002, ADR-0088)",
      "examples": [
        {"command": "git push origin develop", "settings": true},
        {"command": "git push", "branch": "develop", "settings": false}
      ]
    }
  ]
}
```

| Field | Rule |
|---|---|
| `schema` | `1` |
| `protected-branches` | the branch names ADR-0088 protects |
| `rules[].id` | unique, kebab-case; shown in the deny reason |
| `rules[].kind` | one the guard implements: `push-protected`, `delete-protected`, `push-option` (with `options`), `push-plus-refspec`, `hooks-path` (with `allowed`), `command` (with `argv`, a prefix of the parsed command) |
| `rules[].options` | `push-option` only: the long and short options that trigger it (e.g. `["--force", "-f"]`) |
| `rules[].allowed` | `hooks-path` only: the one value `git config core.hooksPath` may be set to (`scripts/hooks`) |
| `rules[].argv` | `command` only: e.g. `["gh", "pr", "merge"]` |
| `rules[].reason` | one sentence for the human, citing ADR-0088 |
| `rules[].examples[]` | `command` (denied by the guard), optional `branch` (the checked-out branch the guard sees), `settings` (whether `permissions.deny` denies it too) |

The rules (ADR-0088 set; clarify Q1–Q2):

| id | kind | parameters |
|---|---|---|
| `push-protected` | `push-protected` | – |
| `delete-protected` | `delete-protected` | – |
| `force-push` | `push-option` | `--force`, `-f`, `--force-with-lease` (also `--force-with-lease=…`) |
| `plus-refspec` | `push-plus-refspec` | – |
| `no-verify-push` | `push-option` | `--no-verify` |
| `hooks-path` | `hooks-path` | `allowed: "scripts/hooks"` |
| `gh-pr-merge` | `command` | `["gh", "pr", "merge"]` |

Validation (the guard's loader and the tests): unknown `kind`, a duplicate `id`, or a rule without an example
is an error; at load time the guard treats a broken list as "no decision" (fail open), the tests fail on it.

## GuardInput (one JSON object on stdin)

| Shape | Recognised by | Command |
|---|---|---|
| Claude | `tool_input` object | `tool_input.command` |
| Copilot | `toolArgs` (object or JSON string) | `toolArgs.command` |
| Copilot compatible (PascalCase) | `tool_input` object | `tool_input.command` |

`cwd` (all shapes) is the working directory for git calls; missing → the process's directory.

## GuardDecision

- **none** – Claude: no output; Copilot: `{}`.
- **deny** – reason `"agent guard, rule <rule id>: <reason> (command: <the simple command>)"`; Claude:
  `{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
  "permissionDecisionReason": …}}`; Copilot: `{"permissionDecision": "deny", "permissionDecisionReason": …}`.

## StartHookOutput (`factory_status.py --format`)

- `claude`: `{"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": <text>}}`.
- `copilot`: `{"additionalContext": <text>}`; `{}` when the input's `source` is `resume`.
- `<text>`: a header line, then the `--brief` text; on an error, the header and one line
  `State not read: <message>`.
