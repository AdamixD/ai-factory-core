# Data model: session sources and the branch summary (spec 468)

## Adapter interface (`scripts/session_sources/model.py`)

```python
class SessionSource(Protocol):
    tool: str                                  # "claude-code", "copilot"
    def available(self) -> bool: ...          # the tool's record store exists on this machine
    def sessions(self, repo: Repo) -> list[Session]: ...   # sessions with events in the repository
```

Adapters are registered by name (`register(name, factory)`, `adapters()`); a factory takes the tool's home
directory or `None` for its default.

| Type | Fields |
|---|---|
| `Repo` | `root` (main worktree), `worktrees: dict[path, branch or None]`, `fork_time` (datetime or `None`) |
| `Usage` | `input_tokens`, `output_tokens`, `cache_read_tokens`, `cache_write_tokens`, `requests` – each `int` or `None` (unknown); `+` keeps `None` when either side is `None` |
| `Event` | `time` (aware datetime, UTC), `kind` (`human`, `agent`, `subagent`), `branch` (recorded branch or `None`), `cwd` (or `None`), `model` (or `None`), `usage` (`Usage` or `None`; one API call is on exactly one event), `step` (Spec Kit step name without `speckit-`, or `None`) |
| `Session` | `tool`, `id`, `cwd`, `events: list[Event]`, `unknown: dict[field, reason]` for fields among `tokens`, `requests`, `time`, `steps`, `subagents`, `skipped` (unreadable lines) |
| `Gap` | `tool`, `field`, `reason` |

An adapter returns only events whose working directory is the repository or one of its worktrees, and never
any text of a session.

## Attribution (`aggregate.py`)

For a session and the measured branch `B`:

1. An event's branch is its recorded branch, else the branch of the worktree that holds its (or the
   session's) working directory, the longest matching path winning.
2. If any event's branch is `B`: events on `B` are **attributed**; events before the first of them are
   **unattributed**; later events on another branch are not counted.
3. Otherwise, if no event of the session records a branch, its working directory is not in a linked
   worktree (of another branch) and the session overlaps `[fork_time, now]`, the whole session is
   **unattributed**; otherwise it is not counted.

A session with no event (its file cannot be opened, or no event has a readable time) is not attributed; its
reason (`unknown["records"]`) becomes one gap `records` of the tool.

## Time model

Main-thread events (`human`, `agent`) of a session in time order; for each pair of neighbours the gap
belongs to the part (attributed / unattributed) of the later event. A gap over the away threshold (15
minutes) is away; else a gap ending at a `human` event is **waiting**, any other gap is **active**. `subagent`
events give no time.

## Branch summary (the command's output, version 1)

```json
{
  "version": 1,
  "branch": "feat/468-measurement-source",
  "measured_at": "2026-12-10T15:00:00Z",
  "away_minutes": 15,
  "tools": [
    {
      "tool": "claude-code",
      "status": "measured",
      "steps": {"specify": "2026-12-10T12:01:00Z", "plan": "2026-12-10T12:40:00Z"},
      "attributed": {
        "sessions": 2,
        "models": {"claude-opus-5-5": {"main": "<Usage>", "subagent": "<Usage>"}},
        "totals": {"main": "<Usage>", "subagent": "<Usage>", "all": "<Usage>"},
        "active_seconds": 5400,
        "waiting_seconds": 1200
      },
      "unattributed": {"sessions": 1, "models": {}, "totals": {}, "active_seconds": 600, "waiting_seconds": 0}
    }
  ],
  "gaps": [{"tool": "copilot", "field": "steps", "reason": "the records hold no Spec Kit invocations"}]
}
```

- `<Usage>` is `{"input_tokens", "output_tokens", "cache_read_tokens", "cache_write_tokens", "requests"}`.
- `status`: `measured` (at least one session attributed to the branch), `none` (the store exists, no
  session attributed; unattributed work is still reported), `unavailable` (no store on this machine). A part
  with no session has `sessions: 0` and every other measure `null`; `steps` is `null` when no session was
  counted.
- A measure is `null` when any counted session does not know it; each such case adds one gap. `subagent`
  usage is `null` when the tool does not tell subagent calls apart, and then `main` holds every call and
  `all` equals `main`.
- `steps` holds the earliest invocation of each step, by the main thread or a subagent, over both parts (the `specify` step usually starts before
  the branch exists, in the unattributed part); `null` when the tool's records cannot show steps.
- Times are whole seconds; timestamps are UTC with `Z`.
