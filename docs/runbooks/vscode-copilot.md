# Runbook: VS Code with Copilot, the one-time setup

Done **once per machine** by each human who works in a repository with the `copilot` agent (core, or a product
whose `.factory/factory.yaml` lists `copilot` under `agents:`, the default). Before this step a Copilot session asks
for every terminal command. After it, the read-only and local `git` and `gh` commands run without a prompt. Every
repository script, push and pull request still asks you.

The approvals and the terminal allowlist live in your VS Code **user** settings. The repository cannot ship them
(ADR-0091), and VS Code applies terminal rules for Copilot sessions from user settings, not from workspace settings.
The repository's `.vscode/settings.json` only gives your own integrated terminal `SPECKIT_PYTHON_EXECUTABLE`
(ADR-0104).

Put the settings into the **default profile**: the setup list reads only the default profile's user settings
(section 5). The setup list's step `vscode` (`python3 scripts/factory_status.py`, `af-setup`) links section 2 and
reads the result.

## Surfaces

- **Editor chat**: the Chat view of a VS Code window with the repository open, harness Copilot, mode Agent. T-64
  verified it on 2026-12-10 (VS Code 1.150.0, `docs/runbooks/copilot-harness-test.md`). Start a session there with
  `/af-factory`.
- **Agents window** (the agent host). The Agents window offers the same custom agents as subagents as the Editor
  chat, `af-worker` included (verified 2026-12-11, VS Code 1.150.0, core #582;
  `docs/runbooks/copilot-harness-test.md`).
- User settings belong to the machine that runs VS Code's window. With Remote-SSH or a dev container, do this step
  on that machine; the setup list, run inside the remote, reports `n/a` there.

## 1. Approvals mode

Keep **Manual permissions**, the default of the permissions picker in the chat input. New sessions start from the
user setting `chat.defaultConfiguration`, default `{"mode": "interactive", "approvals": "manual"}`. Leave it unset,
or set exactly that.

Never turn these on for a repository of the factory:
- **Allow all** (`"approvals": "allowAll"` in `chat.defaultConfiguration`, or the picker);
- `chat.tools.global.autoApprove` (VS Code: it "disables critical security protections").

Why: under the Copilot Business policy `ChatHooks = false` the agent guard does not run (ADR-0105), so nothing would
stand between an agent and a push to `develop` or `main` but the `pre-push` hook and the rulesets. Your organisation
may also restrict or pin the levels; that only narrows them.

## 2. The allowlist

1. Command Palette → **Preferences: Open User Settings (JSON)** (the default profile).
2. Merge this block into the top-level object. If `chat.tools.terminal.autoApprove` exists, add these keys to it.
   Keep `chat.tools.terminal.enableAutoApprove` on (the default):
   ```jsonc
   "chat.tools.terminal.autoApprove": {
     // AI Factory (docs/runbooks/vscode-copilot.md): read-only and local git and gh only
     "/^git status\\b/": true,
     "/^git diff\\b/": true,
     "/^git log\\b/": true,
     "/^git show\\b/": true,
     "/^git ls-files\\b/": true,
     "/^git merge-base\\b/": true,
     "/^git rev-parse\\b/": true,
     "/^git fetch\\b/": true,
     "/^git branch --show-current$/": true,
     "/^git worktree list\\b/": true,
     "/^git add\\b/": true,
     "/^git commit\\b(?!.*\\s(?:--no-verify|-[a-zA-Z]*n[a-zA-Z]*)(?:\\s|$))/": true,
     "/^git switch\\b/": true,
     "/^gh pr (view|checks|list|diff)\\b/": true,
     "/^gh issue (view|list)\\b/": true,
     "/^gh run (list|view)\\b/": true
   }
   ```
3. Save. The first entry, `/^git status\b/`, is the one the setup list looks for (section 5).

How VS Code applies it: a key is a command prefix or a `/regex/`, and `true` runs the command without asking. Each
command of a compound line (`a && b`, `a; b`) is matched on its own, so `git status && git push` still asks for the
push. VS Code calls the matching "best effort", so do not add broad keys such as `"git": true` or `"gh": true`.
`git commit` with `--no-verify` or `-n` is left out on purpose: a commit that skips the repository's git hooks is
yours to approve, never an agent's routine.

## 3. Approve when asked

These commands have no entry. Approve each with **Allow Once**, never with an "Always Allow …" choice, which saves a
rule that, like the block above, applies in every workspace.

| Command | Why it asks |
|---|---|
| `python3 scripts/factory_status.py …`, `python3 scripts/execution_record.py …`, the checks of `AGENTS.md` (`python3 scripts/ci/…`, `uv run …`, `npm …`, `bash scripts/tests/…`; `python` in PowerShell) | User settings apply in every workspace: an entry for a repository script would run any repository's file of that name, an untrusted one too. With hooks off, your prompt is the only guard. |
| Spec Kit scripts with their same-command prefix (`SPECKIT_PYTHON_EXECUTABLE=scripts/speckit-python .specify/scripts/bash/<script>.sh …`, or `$env:SPECKIT_PYTHON_EXECUTABLE='scripts/speckit-python'; …` in PowerShell, ADR-0104) | The same: repository code, matched by file name. |
| `git push origin <type>/<issue>-<slug>`, `gh pr create …` | Starting an item with a worker approves the push of its branch and its pull request (ADR-0100). You still see each prompt, because no guard checks the command under `ChatHooks = false`. |

A background worker's command that needs approval waits in the **main** chat until you answer ("Skip" stops the
worker; T-64, T6). Never approve a push to `develop` or `main`, a force push, `--no-verify` or `gh pr merge`. Merges
go only through `af-merge`, after your yes in the lead's session.

## 4. Hooks

The repository ships two Copilot hook files from `factory sync`: `.github/hooks/af-session.json` (the brief state at
a new session) and `.github/hooks/af-guard.json` (the agent guard). They are an enhancement. The start never depends
on them (ADR-0090).
- See your policy: Command Palette → **Developer: Policy Diagnostics**. Under `ChatHooks = false` Copilot runs no
  repository, user or folder-plugin hook (ADR-0105). There is nothing to set up: the always-on rule of `AGENTS.md`
  starts every session.
- Where your organisation allows hooks: trust the folder (Workspace Trust; repository hooks need a trusted folder),
  keep `chat.useHooks` on (the default), and check in the Chat **Customizations → Hooks** view that `af-session.json`
  and `af-guard.json` are listed as running. They call `python3` (bash) or `python` (PowerShell).
- Do not install AI Factory hooks as user hooks or a folder plugin (ADR-0088).

## 5. Check

```bash
python3 scripts/factory_status.py --json
```
The `setup` list's entry `vscode` reads this machine's user settings: `Code`, then `Code - Insiders`, the default
profile (macOS `~/Library/Application Support/<edition>/User/settings.json`, Linux
`${XDG_CONFIG_HOME:-~/.config}/<edition>/User/settings.json`, Windows `%APPDATA%\<edition>\User\settings.json`).
- `done`: the block's entry `/^git status\b/` is `true` (or `{"approve": true}`), the allowlist is on, and neither Allow all nor the global
  auto-approve is set (one edition is enough).
- `n/a`: the profile's agents lack `copilot`, or this machine has no VS Code user settings, or the maintainer marked
  the step not applicable (`setup-not-applicable:`).
- unknown, with the cause: the entry is missing or does not approve, the allowlist is off
  (`chat.tools.terminal.enableAutoApprove: false`), Allow all or the global auto-approve is on, or the file cannot be
  read or parsed. Fix the cause with sections 1–2 and read the state again.

The step is never `todo`. Your settings belong to your machine, while the gate `setup-incomplete` belongs to the
repository, so this step never blocks new work for anyone (core spec 466).
