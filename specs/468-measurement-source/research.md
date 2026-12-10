# Research: session records of Claude Code and Copilot (spec 468)

Only metadata keys were inspected; no content of a session was read into this repository.

## R1 Claude Code (verified on the maintainer's machine, 2026-12-10)

- Location: `<CLAUDE_CONFIG_DIR or ~/.claude>/projects/<encoded cwd>/<sessionId>.jsonl`; a subagent's lines in
  `<sessionId>/subagents/agent-<agentId>.jsonl` (`isSidechain: true`, `agentId`). The directory name is the
  working directory with every character other than a letter or a digit replaced by `-`
  (`/…/ai-factory-core/.claude/worktrees/x` → `-…-ai-factory-core--claude-worktrees-x`), so the worktrees under
  `.claude/worktrees/` share the repository's prefix.
- Every `user` and `assistant` line has `timestamp` (ISO 8601, UTC), `sessionId`, `cwd`, `gitBranch`,
  `isSidechain`; `isMeta` marks injected user lines.
- `assistant` lines: `message.model`, `message.id`, `requestId`, `message.usage` with `input_tokens`,
  `output_tokens`, `cache_creation_input_tokens`, `cache_read_input_tokens`. One API message is written as one
  line per content block with the same `message.id` and the same usage. A model name starting with `<`
  (`<synthetic>`) is not an API call.
- A human prompt is a `user` line that is not `isMeta`, not a sidechain, and whose `message.content` is a string
  or a list without a `tool_result` block; a `user` line with a `tool_result` block is the agent's tool round.
- Spec Kit steps: a `tool_use` block named `Skill` whose `input.skill` is `speckit-<step>`, or a prompt string
  holding `<command-name>/speckit-<step></command-name>` (a slash command). Only the step's name is taken.
- Other line types (`attachment`, `system`, `api-request`, `cost-state`, …) are ignored.

Decision: read only `user` and `assistant` lines of the repository's directories; dedupe usage by `message.id`
(else `requestId`); count requests as distinct ids. Alternative rejected: `cost-state` totals (per session,
no branch, not on every session).

## R2 Copilot (not verifiable locally; assumed format)

- No Copilot-harness session exists on the maintainer's machine: VS Code `globalStorage/agent-host.db` holds no
  session, `workspaceStorage/*/chatSessions/*.jsonl` are empty journals of the Local harness, `~/.copilot/` has
  only logs.
- Third-party descriptions (ccusage, codeburn; GitHub Docs for the SDK events): the Copilot CLI and the VS Code
  agent host write `${COPILOT_HOME:-~/.copilot}/session-state/<sessionId>/events.jsonl` and a `workspace.yaml`
  with the working directory. Events carry `type`, `data`, `id`, `timestamp`, `parentId`. Usage per call:
  `session.usage_record` or `assistant.usage` (`model`, `inputTokens`, `outputTokens`, `cacheReadTokens`,
  `cacheWriteTokens`); totals at the end: `session.shutdown` `data.modelMetrics.<model>.usage.*` and
  `requests.count`. `inputTokens` includes both cache buckets. `assistant.usage` is described as ephemeral,
  so it may be missing from the file. The branch (`session.start` `data.context.branch`?), the timestamp field
  and how subagent calls are marked are not documented.

Decision (assumed format, ADR-0095): `user.message` is a human prompt; other `assistant.*` and `tool.*` events
are the agent's; per-call usage events are summed and `session.shutdown` totals are used only when a session
has none; input tokens are `inputTokens − cacheReadTokens − cacheWriteTokens` (never below 0); the branch is
`data.context.branch` of `session.start` when present, else the working directory's worktree
(`data.context.cwd`, else `cwd:` of `workspace.yaml`). Step starts and the subagent split are always unknown
with a gap; tokens and requests are unknown with a gap when a session has no usage event. The follow-up Task
of E6 checks the format on a real session.

Alternatives rejected: VS Code's `agent-traces.db` (OpenTelemetry, opt-in), Chronicle's local index (no token
counts per its docs), the Local harness's `chatSessions` (removed in February 2027, ADR-0086).

## R3 Attribution and time

- Attribution and the time model are the grilling's (spec, Clarifications). The fork point is
  `git merge-base <base> <branch>` with base `origin/develop`, else `develop`; its committer time bounds the
  overlap of sessions with no recorded branch (spec FR-004).
- Two sessions in parallel: their times are added – the record measures agent effort, not wall time.
