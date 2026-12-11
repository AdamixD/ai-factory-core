# Contract: the Copilot session record the adapter reads (#495)

Verified on 2026-12-11 on one real session: VS Code 1.150.0 (c1c08d4b), Copilot runtime
`1.0.122-unstable.r48192117278.g64d038d`, the Agents window (agent host), Windows 11. Only the fields below
are read; every other field and every text is ignored.

## Files

`<COPILOT_HOME or ~/.copilot>/session-state/<session>/`
- `events.jsonl`: one JSON object per line.
- `workspace.yaml`: flat `key: value` lines; read: `cwd`, `branch`.

## Every line

| Field | Type | Use |
|---|---|---|
| `type` | string | the event type |
| `timestamp` | ISO 8601 UTC string | the event's time |
| `agentId` | string, only on a subagent's lines | marks the subagent |
| `data` | object | per type, below |

## Types read

| `type` | `data` fields read |
|---|---|
| `session.start` | `context.cwd`, `context.branch` |
| `user.message` | none (only its presence and `agentId`) |
| `session.usage_record` | `usage.model`, `usage.inputTokens`, `usage.outputTokens`, `usage.cacheReadTokens`, `usage.cacheWriteTokens`, `usage.accounting.usageId` |
| `skill.invoked` | `name` (`trigger` is `user-invoked` or `agent-invoked`; both count) |
| `assistant.*`, `tool.*`, `subagent.*` | none |
| `session.shutdown` | `modelMetrics.<model>.requests.count`, `modelMetrics.<model>.usage.{inputTokens, outputTokens, cacheReadTokens, cacheWriteTokens}` |

`usage.inputTokens` includes `cacheReadTokens` and `cacheWriteTokens`.

## Seen and not read

`session.model_change`, `session.tool_baseline`, `session.usage_checkpoint`, `instruction.update`,
`system.message`, `assistant.turn_start`, `assistant.message`, `assistant.turn_end` (read only as activity),
`tool.execution_start` and `tool.execution_complete` (activity), `permission.requested`,
`permission.completed`, `human_response.recorded`, `hook.start`, `hook.end`, `skill.context_delivered_ref`,
`subagent.started`, `subagent.configured`, `subagent.selected`, `subagent.completed` (activity).
