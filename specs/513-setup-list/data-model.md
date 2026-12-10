# Data model: the setup list (#513)

## Setup step (an entry of `setup`)

| Field | Type | Rule |
|---|---|---|
| `id` | string | one of `issue-types`, `sync-list`, `sync-app`, `actions-policy`, `rulesets`, `jira`, `vscode`; the list holds each once, in this order |
| `state` | `"done"` \| `"todo"` \| `"n/a"` \| `null` | `null` = unknown |
| `actor` | `"agent"` \| `"human"` | `sync-list` is `agent`; every other step `human` |
| `check` | string | one line: what is read (the API or the file) |
| `runbook` | string | `<path in core>#<anchor>` |
| `reason` | string \| `null` | `null` only when `state` is `done` |

State precedence, first match wins:
1. the profile's `setup-not-applicable` names the id → `n/a`, "marked n/a: <reason>";
2. the step does not apply by the profile or the repository (core for `sync-list`, overlay off for `jira`, no
   `copilot` for `vscode`, no `pull_request_target` workflow for `actions-policy`) → `n/a`;
3. a pending item (`PENDING`: `vscode` → T-66 always; `rulesets` → T-67 when no ruleset is found) → `n/a`;
4. GitHub not read, or the step's read failed → `null` with the reason;
5. the check → `done` or `todo`.

## Setup marking (profile)

`setup-not-applicable:` mapping `<step id>: <reason>`, printed as read in `profile.setup_not_applicable` (an
object; `{}` without the key). An id that is no step changes no step; the brief and the text output name it
(research R8), and the document shows it through `profile.setup_not_applicable`.

## Gate `setup-incomplete`

`{"id": "setup-incomplete", "blocks": "new-work", "reason": "<n> setup step(s) todo; first: <id> (<actor>): <reason>; see <runbook>"}`
– present exactly when some step is `todo`.

## State transitions

`null` → `done`/`todo` when GitHub answers; `todo` → `done` when the check passes; any → `n/a` through the
marking. T-67 removes `rulesets` from `PENDING`, turning "none found" from `n/a` into `todo`; T-66 replaces the
`vscode` rule.
