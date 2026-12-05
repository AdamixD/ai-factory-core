# Research: subagent file formats of Claude Code and GitHub Copilot

Checked 2026-11-30 by the vault research agent (vault review "Format plików
subagentów – Claude Code i Copilot custom agents 2026-11-30"). No tool or package
is added, so no pin changes.

Versions: Claude Code v2.1.332 (released 2026-11-25, tag commit
`eb8e6d253d0dbee6e52fb0d5fdcb72c9396fe3e8`, https://github.com/anthropics/claude-code);
VS Code 1.148.0 (2026-11-25).

## R1 – Claude Code subagents (`.claude/agents/*.md`)
Source: https://code.claude.com/docs/en/sub-agents.
- Required: `name` (at most 256 characters, no `:`, does not start with `-`; it
  need not equal the file name) and `description`. The body is the system prompt.
- Optional: `tools` (comma-separated string or YAML list), `disallowedTools`,
  `model`, `permissionMode`, `maxTurns`, `autoCompactWindow`, `skills` (at most
  32), `mcpServers`, `hooks`, `memory`, `background`, `omitClaudeMd`, `effort`,
  `isolation`, `color`, `initialPrompt`, `experimental.cacheTtl`.
- Unknown fields are ignored without an error (visible only in `claude --debug`).
- A file is skipped, with the error only in the debug log, when `name` or
  `description` is missing, `---` is not on the first line, `name` is invalid or
  the YAML is invalid.
- Subdirectories are scanned; with two files of the same `name` in one directory
  only one loads. Precedence: managed > `--agents` > project > user > plugin.
- `claude plugin validate <dir>` exists but needs Claude Code installed and does
  not detect a missing `name`.

Decision: the generator validates sources itself (FR-003…FR-008), because Claude
Code skips a broken agent silently. Sources stay flat (`agents/af-*.md`), so the
name-equals-file rule also prevents duplicate names.

## R2 – GitHub Copilot custom agents (`.github/agents/*.agent.md`)
Sources: https://docs.github.com/en/copilot/reference/custom-agents-configuration,
https://code.visualstudio.com/docs/agents/reference/custom-agent-file-reference.
- Required: `description`; `name` optional (defaults to the file name).
- Fields include `target`, `tools`, `model`, `model-policy`,
  `disable-model-invocation`, `user-invocable`, `mcp-servers` and `metadata`
  (cloud agent only), `handoffs`, `agents`, `argument-hint`, `skills`, `hooks`.
- The prompt is limited to 30,000 characters.
- VS Code also reads `.claude/agents/*.md` in the Claude format and maps tool and
  model names; Claude tool names are Copilot aliases: `Bash` → execute, `Read` →
  read, `Edit`/`Write` → edit, `Grep`/`Glob` → search, `WebFetch`/`WebSearch` →
  web, `TodoWrite` → todo (`Task` → agent is listed too, but the Claude tool is
  now named `Agent`, so it is left out).

Decision: the neutral set is `name`, `description`, `tools` (alias names only,
as a string, the form both tools accept), `skills` (both tools), `metadata`
(ignored by Claude Code, known to Copilot); `model` is excluded because model
names differ. `.github/agents` stays in F2.5.

## R3 – Schemas and validators
No published JSON Schema for either format (SchemaStore has none for agents) and
no counterpart of `skills-ref` for agents. Decision: a small validator in
`generator/factory/agents.py` on PyYAML, already a generator dependency.

## Alternatives considered (grilling, maintainer)
- Source as a directory `agents/af-<name>/AGENT.md`: rejected – an agent file does
  not load supporting files, and both tools use a single file.
- Claude format 1:1 (any Claude field): rejected – the source would not be neutral
  (ADR-0008).
- A `claude:` block flattened by the generator now: deferred until an agent needs
  a tool-specific field.
