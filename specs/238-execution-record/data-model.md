# Data model: the execution record (spec 238)

`specs/<feature>/usage.json`, written by `python3 scripts/execution_record.py write` (ADR-0096). JSON, two-space
indent, trailing newline, keys in the order below.

```json
{
  "schema": "af-execution-record",
  "version": 1,
  "feature": "238-execution-record",
  "branch": "feat/238-execution-record",
  "base": "origin/develop",
  "head": "<40-hex SHA of HEAD when measured>",
  "measured_at": "2026-12-10T18:00:00Z",
  "away_minutes": 15,
  "summary_version": 1,
  "tools": ["<the branch summary's tool objects, unchanged (spec 468 data-model.md)>"],
  "steps": [
    {"step": "specify", "at": "2026-12-10T12:01:00Z", "source": "claude-code"},
    {"step": "clarify", "at": null, "source": null},
    {"step": "plan", "at": "2026-12-10T12:40:00Z", "source": "claude-code"},
    {"step": "tasks", "at": "2026-12-10T13:05:00Z", "source": "commits"},
    {"step": "analyze", "at": null, "source": null},
    {"step": "implement", "at": "2026-12-10T13:30:00Z", "source": "commits"}
  ],
  "gaps": [
    {"tool": "copilot", "field": "records", "reason": "no session record store of this tool on this machine"},
    {"tool": "commits", "field": "steps.clarify", "reason": "no session shows the step and it leaves no file"}
  ]
}
```

| Field | Rule |
|---|---|
| `schema`, `version` | constant `af-execution-record`, `1`; a reader refuses others ("no data") |
| `feature` | the name of the one spec directory the branch adds (`specs/<feature>/`) |
| `branch`, `base` | the measured branch; the base as passed (`--base`, default `origin/develop`, else `develop`) |
| `head` | full SHA of `HEAD` at the measurement; the record's own commit comes after it |
| `measured_at` | UTC with `Z`, whole seconds; the summary's `measured_at` |
| `away_minutes`, `summary_version` | copied from the summary (`version` of the summary is `summary_version`) |
| `tools` | the summary's `tools`, unchanged: per tool `status`, `steps`, `attributed`, `unattributed` |
| `steps` | six entries in Spec Kit order; `at` UTC `Z` or `null`; `source` a tool name, `commits` or `null` |
| `gaps` | the summary's gaps, then one per step without a start (`tool: "commits"`, `field: "steps.<step>"`) |

## Step rules

1. Session start of a step: the earliest `tools[*].steps[<step>]` over every tool whose `steps` is not
   `null`; `source` is that tool (ties: the tool listed first).
2. Else, for specify / plan / tasks: the author date of the first branch commit (oldest first, no merges,
   not on the base) that adds `specs/<feature>/spec.md` / `plan.md` / `tasks.md`; `source: "commits"`.
3. Else, for implement: the author date of the first such commit, at or after the tasks commit (any commit
   when there is none), that changes a path outside `specs/<feature>/`; `source: "commits"`.
4. Else `at: null`, `source: null`, and a gap.

The `Usage:` line is specified in [contracts/usage-line.md](contracts/usage-line.md).
