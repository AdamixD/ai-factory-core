# Data model: the setup step `vscode`

## Setup step `vscode` (an entry of the state document's `setup` list, schema 3, spec 513)

| Field | Value |
|---|---|
| `id` | `vscode` (unchanged, last in the list) |
| `actor` | `human` (unchanged) |
| `check` | "with the copilot agent, the VS Code approvals mode and allowlist in this machine's user settings" |
| `runbook` | `docs/runbooks/vscode-copilot.md#2-the-allowlist` (core's repository) |
| `state` | `done`, `n/a` or `null` (unknown); never `todo` |
| `reason` | `null` when `done`; otherwise one of the reasons below |

### Precedence (the first that applies)

1. The maintainer's marking `setup-not-applicable: {vscode: <reason>}` → `n/a`, "marked n/a: <reason>".
2. The profile's agents lack `copilot` → `n/a`, "the profile's agents do not include copilot".
3. No settings file exists for any edition on this machine → `n/a`, "no VS Code user settings on this machine".
4. A file is `done` (research R3) → `done`.
5. Else unknown with the cause of the first existing file (`Code` before `Code - Insiders`):

| Cause | Reason (`<edition>` is `Code` or `Code - Insiders`) |
|---|---|
| unreadable | `the <edition> user settings cannot be read: <error>` |
| not JSON with comments, or not an object | `the <edition> user settings are not valid JSON with comments` |
| global auto-approve on | `the <edition> user settings turn chat.tools.global.autoApprove on (approvals off everywhere)` |
| Allow all by default | `the <edition> user settings make Allow all the default approvals` |
| allowlist off | `the <edition> user settings turn the terminal allowlist off (chat.tools.terminal.enableAutoApprove)` |
| marker missing | `the <edition> user settings lack the runbook's allowlist entry /^git status\b/` |

The causes are checked in this order; the first that holds is the reason.

## VS Code user settings (read only)

| Key | Shape read | Meaning for the check |
|---|---|---|
| `chat.tools.terminal.autoApprove` | object: key → `true`/`false` or `{approve, matchCommandLine}` | holds the marker key with approve `true` |
| `chat.tools.terminal.enableAutoApprove` | boolean | `false` → the allowlist is off |
| `chat.tools.global.autoApprove` | boolean | `true` → blanket approval |
| `chat.defaultConfiguration` | object with `approvals` (`manual`, `assisted`, `allowAll`) and `mode` | `approvals: "allowAll"` → blanket approval |

## Allowlist block (the runbook's section 2)

Keys (JSON string form; each value `true`):

```text
/^git status\b/            (marker)
/^git diff\b/
/^git log\b/
/^git show\b/
/^git ls-files\b/
/^git merge-base\b/
/^git rev-parse\b/
/^git fetch\b/
/^git branch --show-current$/
/^git worktree list\b/
/^git add\b/
/^git commit\b(?!.*\s(?:--no-verify|-[a-zA-Z]*n[a-zA-Z]*)(?:\s|$))/   (no --no-verify, no -n)
/^git switch\b/
/^gh pr (view|checks|list|diff)\b/
/^gh issue (view|list)\b/
/^gh run (list|view)\b/
```

Never in the block: `git push`, `gh pr create`, `gh pr merge`, `python3`/`python`/`uv`, Spec Kit scripts.
