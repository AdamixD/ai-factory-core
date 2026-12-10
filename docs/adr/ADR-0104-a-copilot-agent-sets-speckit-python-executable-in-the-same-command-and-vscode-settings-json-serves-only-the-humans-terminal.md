---
status: accepted
date: 2026-12-10
decision-date: 2026-12-10
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0087
---
# ADR-0104 A Copilot agent sets `SPECKIT_PYTHON_EXECUTABLE` in the same command, and `.vscode/settings.json` serves only the human's terminal

## Context and Problem Statement
Spec Kit's template resolution needs Python with PyYAML, given as
`SPECKIT_PYTHON_EXECUTABLE=scripts/speckit-python` (ADR-0027). Claude Code gets it from `env` in
`.claude/settings.json`. ADR-0087 sets it for the Copilot agent's terminal through
`terminal.integrated.env.*` in `.vscode/settings.json`, keeps the `export` line of `AGENTS.md` as
the fallback, and leaves the check to T-64.

T-64 (2026-12-10, VS Code 1.150.0, Copilot runtime 1.0.122, Windows;
`docs/runbooks/copilot-harness-test.md`, T7) showed:
- the integrated terminal gets the value (`SPK=scripts/speckit-python`);
- the agent's shell does not (`SPK=`): with `chat.agentHost.customTerminalTool.enabled = false`,
  pinned by the organisation's managed settings, the harness runs commands with its own shell
  tool, which `terminal.integrated.env.*` does not reach;
- every agent command is a new process: a value set by one command (`$env:X = …`, `export X=…`)
  is gone in the next; only a value set in the same command applies.

So neither `.vscode/settings.json` nor the `export` fallback reaches a Copilot agent's Spec Kit
command. How does that command get `SPECKIT_PYTHON_EXECUTABLE`?

## Decision Drivers
- Spec Kit's commands work in a Copilot session without the human's help.
- No edits to files Spec Kit installs (`.specify/`, `speckit-*` skills).
- Works on macOS, Linux and Windows (the agent's shell is PowerShell on Windows).
- Nothing that depends on an organisation's policy for the custom terminal tool.

## Considered Options
1. The always-on rule in `AGENTS.md` tells an agent to set the variable in the same command as a
   Spec Kit script (`SPECKIT_PYTHON_EXECUTABLE=scripts/speckit-python <script>` in a POSIX shell,
   `$env:SPECKIT_PYTHON_EXECUTABLE='scripts/speckit-python'; <script>` in PowerShell);
   `.vscode/settings.json` stays for the human's terminal.
2. A one-time user or machine environment variable set by the product setup (T-66), inherited by
   VS Code's agent host.
3. Rely on `.vscode/settings.json` and the organisation enabling the custom terminal tool.

## Decision Outcome
Chosen option: "1", because it is the only one T-64 verified, and it needs no setting outside the
repository.

- **Rule.** `AGENTS.md` (core and the product template) replaces "other agents and terminals run
  `export …`" with: an agent whose tool has no repository `env` sets
  `SPECKIT_PYTHON_EXECUTABLE=scripts/speckit-python` in the same command that runs a Spec Kit
  script, in the syntax of its shell; a human's terminal gets it from `.vscode/settings.json` or
  runs the `export` once.
- **Where it lands.** The rule changes with the next E6 item that edits both `AGENTS.md` files
  (US-44, #464, which writes the always-on start rule there); `docs/tech.md` follows.
- **`.vscode/settings.json` stays**, documented as serving the human's integrated terminal only.
- **A user variable (option 2)** is not adopted: it was not tested, and it is set outside the
  repository on every machine. It returns through a new ADR if the pilot T-69 shows the rule is
  not followed reliably.

### Consequences
- Good: verified to work in the Copilot harness; no machine setup.
- Good: Claude Code is unaffected (`env` in `.claude/settings.json`).
- Bad: it relies on an agent following an instruction for every Spec Kit script; a missed prefix
  makes template resolution fall back or fail (the pilot T-69 records it).
- Bad: two syntaxes in the rule (POSIX and PowerShell).

### Confirmation
- Review of the change to `AGENTS.md` and the template's `AGENTS.md`; `docs/tech.md` updated.
- The pilot T-69 runs `/speckit-specify` with a preset in a Copilot session and the template
  resolves through `scripts/speckit-python`.

## Pros and Cons of the Options

### 1. Same-command variable from the always-on rule
- Good: verified; repository only.
- Bad: depends on the agent following the rule.

### 2. User or machine environment variable
- Good: no instruction to follow.
- Bad: untested inheritance by the agent host; a setup step outside the repository per machine.

### 3. `.vscode/settings.json` with the custom terminal tool
- Good: no change.
- Bad: refuted by T-64 under the organisation's managed settings; depends on each administrator.

## More Information
- Refines ADR-0087 (Spec Kit's Python for the Copilot agent).
- Related: FR-58; ADR-0027, ADR-0086, ADR-0103; roadmap T-64, US-44, T-66, T-69.
- Sources: `docs/runbooks/copilot-harness-test.md` (T-64, 2026-12-10).
