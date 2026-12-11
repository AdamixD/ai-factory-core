# Contract: `docs/runbooks/vscode-copilot.md`

Audience: a human who works with the Copilot agent in VS Code, in core or a product; once per machine.

| Section | Holds | Spec |
|---|---|---|
| intro | who, when (once per machine, default profile), why user settings (the repository cannot ship them, ADR-0091; `.vscode/settings.json` serves only the human's terminal, ADR-0104), the setup step `vscode` | FR-001 |
| `## Surfaces` | Editor chat (harness Copilot, mode Agent; verified by T-64); the Agents window (agent host): the coordinator's sentence – the same custom agents as subagents as the Editor chat, `af-worker` included (verified 2026-12-11, #582) – and no other claim; user settings live on the machine running VS Code's UI | FR-001 |
| `## 1. Approvals mode` | keep "Manual permissions" (default; `chat.defaultConfiguration` `approvals: "manual"`); never "Allow all" or `chat.tools.global.autoApprove`, and why (ADR-0105: no agent guard under `ChatHooks = false`); an organisation may restrict the levels | FR-003 |
| `## 2. The allowlist` | how to open the user settings (JSON) and merge the block of `data-model.md` into `chat.tools.terminal.autoApprove`; each subcommand is matched on its own, matching is best effort (VS Code); never add a broad entry (`"git": true`) | FR-001, FR-002 |
| `## 3. Approve when asked` | the script, Spec Kit, push and pull request commands, "Allow Once" not "Always Allow …", one sentence on why per group (every workspace; ADR-0100) | FR-002 |
| `## 4. Hooks` | where allowed: trust the folder, Customizations → Hooks shows `af-session.json` and `af-guard.json` will run; under `ChatHooks = false` (Developer: Policy Diagnostics) nothing to do (ADR-0090, ADR-0088, ADR-0105) | FR-001 |
| `## 5. Check` | `python3 scripts/factory_status.py --json`, the `vscode` entry: the states and causes of `data-model.md` | FR-004 |

Anchors used elsewhere: `#2-the-allowlist` (the setup list's `runbook`, af-setup's link).
