# Research: the Copilot session source verified (#495)

Evidence: the metadata-only skeleton of one real session (kit v3), outside the repository. VS Code 1.150.0
(commit c1c08d4b), Copilot runtime `1.0.122-unstable.r48192117278.g64d038d`, the VS Code **Agents window**
(the agent host: `workspace.yaml` `client_name: vscode-agent-host`, `session.start` `producer: copilot-agent`),
Windows 11, Claude Opus 5.5 (medium) as the session model, 2026-12-11, 189 events, 0 unreadable lines. The
session ran five prompts: a terminal command, a skill the model invoked (`af-factory`), `/speckit-specify`, a
subagent request (the model ran the built-in `explore` subagent on GPT-6 Luna, because `af-worker` was not offered
in the Agents window, Bug #582) and a closing prompt. T-64 (`docs/runbooks/copilot-harness-test.md`) found the
same layout in the Editor chat on 2026-12-10.

## R1. Record layout and per-line fields
- **Decision**: the adapter keeps reading `<COPILOT_HOME or ~/.copilot>/session-state/<session>/events.jsonl` and
  `workspace.yaml`. Every line has `type`, `data`, `id`, `timestamp` (ISO 8601 UTC with milliseconds) and
  `parentId`; a subagent's lines also have `agentId` and `occurredAt`. `timestamp` is the event time.
- **Rationale**: every line of the real record carries `timestamp`; `occurredAt` exists only on subagent lines
  and differs from `timestamp` by under a millisecond to a few dozen.
- **Alternatives**: `session-store.db` (`assistant_usage_events` holds the same per-call counts): rejected
  (grilling Q5): a second format, an SQLite store in WAL mode that VS Code holds open, and `events.jsonl` has
  all the adapter needs. ADR-0095 point 2 (the adapter reads the session records) holds, so no new ADR (Q1).

## R2. Per-call usage
- **Decision**: one `session.usage_record` is one API call: `data.usage` holds `model`, `inputTokens`,
  `outputTokens`, `cacheReadTokens`, `cacheWriteTokens` (also `reasoningTokens`, `initiator`, `cost`,
  `accounting {sourceSessionId, sequence, usageId}`, `copilotUsage.tokenDetails`). `inputTokens` includes both
  cache buckets, so fresh input is `inputTokens − cacheReadTokens − cacheWriteTokens`. Requests count one per
  event (Q8). The model id is kept verbatim (Q7).
- **Rationale**: on all 14 calls `inputTokens = input + cache_read + cache_write` of `copilotUsage.tokenDetails`
  (for example 46378 = 4 + 0 + 46374, 47103 = 2 + 46374 + 727). The assumed format had the same field names and
  the same accounting, so the arithmetic stays and is now verified (Q6: known, not guessed).
- **Alternatives**: `copilotUsage.tokenDetails` (per token type): rejected, it is a billing view whose
  `input` is already the fresh input; the flat counts are simpler and complete. Reasoning tokens: part of the
  output tokens in the Anthropic accounting; not added.
- **Dropped**: the assumed `assistant.usage` event and the assumed variant with counts directly under `data`:
  neither occurs.

## R3. Counting each call once
- **Decision**: a usage event whose `data.usage.accounting.usageId` was already counted in this run is not
  counted again (across sessions of the store).
- **Rationale**: a session can be forked (`workspace.yaml` `fork_count`, `.workspace-fork.lock`), and its
  records name their source session (`accounting.sourceSessionId`); copies would double the tokens. This mirrors
  the Claude Code adapter, which counts each API message id once.

## R4. Totals at shutdown
- **Decision**: `session.shutdown` `data.modelMetrics.<model>` `{requests {count}, usage {inputTokens,
  outputTokens, cacheReadTokens, cacheWriteTokens}}` is used only when the session has no per-call usage event,
  at the time of its last activity; `session.shutdown` is never activity.
- **Rationale**: the shape is verified. It covers only the main model (12 requests, without the subagent's two
  calls), and closing VS Code appends a `session.shutdown` to every older session at the time of closing, so its
  `timestamp` says nothing about the session's work.

## R5. Spec Kit step invocations
- **Decision**: a `skill.invoked` event names the skill in `data.name` and how it started in `data.trigger`:
  `user-invoked` for a slash command (`/speckit-specify` gave one at the time of the prompt) and `agent-invoked`
  for a skill the model loads through its `skill` tool (`af-factory`). Both paths are marked, so Copilot steps are
  **measured** (Q2, Q3): a `skill.invoked` of `speckit-<step>` gives the step `<step>`, `af-code-review` gives
  `review`, any other skill gives none; the feature hook `speckit-ai-factory-feature` gives `ai-factory-feature`,
  which the execution record treats as the hook (`HOOK_STEP`), as for Claude Code.
- **Rationale**: the harness's own marker, never a file read of a `SKILL.md` (FR-064's point). The slash command
  also shows as `user.message` content `/speckit-specify …`, but that is session text; `skill.invoked` covers both
  paths with one rule.
- **Alternatives**: the `skill` tool call (`tool.execution_start` `toolName: skill`): rejected, its argument is
  text and `skill.invoked` follows it. `user.message` content: rejected (text; only the slash path).
- **Consequence for the gate** (FR-64, ADR-0107): a measured Copilot session now has `steps` (possibly `{}`), so
  CI `Review record` no longer turns its unseen steps into warnings: a Spec Kit step done by hand in Copilot fails
  like one in Claude Code. The proposed ADR-0108 (refining ADR-0107, accepted the same day) records it.

## R6. Subagents
- **Decision**: a line with a top-level `agentId` belongs to a subagent: its event is kind `subagent` (tokens,
  no time), its usage counts in the subagent share, and its `user.message` (the task the lead gave it) is not a
  human prompt. The `subagents` gap goes (Q4).
- **Rationale**: in the real record both subagent usage events carry `agentId` (`initiator: sub-agent`, model
  `gpt-6-luna`), and so does every event between `subagent.started` and `subagent.completed`.

## R7. Human and agent activity
- **Decision**: a `user.message` without `agentId` is a human prompt; `assistant.*`, `tool.*`,
  `session.usage_record`, `skill.invoked` and `subagent.*` are activity of the agent (or the subagent); other
  events (`hook.*`, `permission.*`, `human_response.recorded`, `instruction.update`, `system.message`,
  `session.*` other than `session.usage_record`) are not activity.
- **Rationale**: parity with the Claude Code adapter, where only a real prompt is human and an answer to the
  agent's question is a tool result of the agent; the runtime's own hooks (`hook.start`/`hook.end`, T-64) and
  bookkeeping events say nothing about work.

## R8. Branch and working directory
- **Decision**: unchanged: the branch and working directory of `session.start` `data.context` (`cwd`, `gitRoot`,
  `branch`, `headCommit`), else `workspace.yaml` (`cwd`, `branch`); a switch inside one session in the main
  worktree counts for the start branch (Q9), stated as a limit in `docs/tech.md`.
- **Rationale**: the record has no per-event branch and no context-change event.

## R9. Cache-write split
- **Decision**: unchanged: no 5-minute / 1-hour split per call, so it stays unknown for Copilot (spec 524).
- **Rationale**: only `session.usage_checkpoint` names a cache TTL (`cacheTtlSeconds: 300`) per model, not per
  call; reading it would be a guess.

## R10. Model ids and price
- **Decision**: verbatim (`claude-opus-5.5`, `gpt-6-luna`); the price table (ADR-0106) names Anthropic ids
  (`claude-opus-5-5`), so Copilot calls show unpriced until the follow-up Task T-92 (#590) prices them (Q7).

## R11. Documentation
- **Decision**: `docs/tech.md` (session sources: verified format and versions; the step gate: "Copilot today"
  goes), `docs/structure.md` (the "assumed format" note), the runbook's "The Copilot session record" section
  (markers, versions, the metadata-only method, Bug #582's observation), ADR-0095's More Information (one
  factual line, Q1), the proposed ADR-0108 refining ADR-0107 (Q11, coordinator update), and the comments of the managed
  `scripts/ci/record_rules.py` and `scripts/ci/check_review_record.py` and the `af-pr` skill source
  (`skills/af-pr/SKILL.md`, then `factory sync`) that say "Copilot today".
