# Data model: Copilot records to normalised events (#495)

The normalised `Event` and `Session` of `scripts/session_sources/model.py` and the branch summary (spec 468
`data-model.md`, version 1) do not change. This feature changes only how the Copilot adapter maps its records
onto them (input format: [contracts/copilot-session-record.md](contracts/copilot-session-record.md)).

## Session

| Field | From |
|---|---|
| `tool` | `copilot` |
| `id` | the session directory's name |
| `cwd` | `session.start` `data.context.cwd`, else `workspace.yaml` `cwd` |
| branch of its events | `session.start` `data.context.branch`, else `workspace.yaml` `branch`, else none (the worktree's branch then applies, spec 468) |

A session is skipped when its working directory is outside the repository (`Repo.holds`).

## Events

| Record line | Event `kind` | `model` | `usage` | `step` |
|---|---|---|---|---|
| `user.message` without `agentId` | `human` | – | – | – |
| `user.message` with `agentId` | `subagent` | – | – | – |
| `session.usage_record`, not yet counted (`accounting.usageId`) | `agent`, or `subagent` with `agentId` | `data.usage.model` verbatim | one call (below) | – |
| `skill.invoked` | `agent`, or `subagent` with `agentId` | – | – | `speckit-<s>` → `<s>`; `af-code-review` → `review`; else none (the feature hook `speckit-ai-factory-feature` gives the key `ai-factory-feature`, which the execution record treats as the hook, never as a Spec Kit step: FR-004 by the record, as for Claude Code) |
| `assistant.*`, `tool.*`, `subagent.*` | `agent`, or `subagent` with `agentId` | – | – | – |
| `session.shutdown` | none (totals only, below) | | | |
| any other type | none | | | |

Every event takes its time from `timestamp`; a line without a readable one is skipped and counted (as before).

## Usage of one call

| `Usage` field | From `data.usage` |
|---|---|
| `input_tokens` | `inputTokens − cacheReadTokens − cacheWriteTokens` (not below 0); unknown unless all three are counts |
| `output_tokens` | `outputTokens` |
| `cache_read_tokens` | `cacheReadTokens` |
| `cache_write_tokens` | `cacheWriteTokens` |
| `requests` | 1 |
| `cache_write_5m_tokens`, `cache_write_1h_tokens` | unknown (no split in the records) |

## Totals at shutdown (fallback)

Only when a session has no per-call usage event: for each `data.modelMetrics.<model>`, one `agent` event at the
time of the session's last activity, with the usage of `usage` (same rule) and `requests.count` requests.

## Unknown fields of a session (gaps)

| Field | When |
|---|---|
| `tokens`, `requests` | a usage event without a readable time; or no usage event and no totals |
| `tokens` | a usage event lacks a count |
| `requests` | totals without a request count |
| `records` | the record file cannot be read; or no event has a readable time; or only unreadable lines (a session with no activity event at all, an empty chat, is not counted and has no gap) |
| `skipped` | unreadable or untimed lines |
| `steps`, `subagents` | never (both are marked in the verified format) |
