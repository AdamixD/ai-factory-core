# Contract: `tickets` in the bot's report

Producer: `scripts/tracker_sync.py --mode project|full --report FILE` (the workflow's artifact
`tracker-sync-report`, file `tracker-sync-report.json`). Consumers: `scripts/tracker_read.py read_report`
and, through it, `scripts/factory_dashboard.py`.

```json
{
  "schema": 1,
  "mode": "project",
  "dry_run": false,
  "target": {"site": "https://af-site.atlassian.net", "project": "AF", "label": "af-core", "cloud_id": "…"},
  "status": "ok",
  "facts": [], "actions": [], "warnings": [], "alarms": [],
  "tickets": {
    "AdamixD/ai-factory-core/E9": {"key": "AF-150", "state": "In Progress"},
    "AdamixD/ai-factory-core/T-96": {"key": "AF-201", "state": "To Do"},
    "AdamixD/ai-factory-core#619": {"key": "AF-195", "state": "Done"}
  },
  "planned": []
}
```

Rules:

- Present in modes `project` and `full` (a dry-run too), after the run, from the whole register.
- An entry without a key is left out; `state` is null when the register has none.
- Absent in `bootstrap`, in error reports (`status: "error"`) and in notices (`status: "off"`).
- `schema` stays 1: the field is additive; older readers ignore it.

`tracker_read.read_report(run, tickets=True)` answers, besides its existing keys, `tickets` (the report's map,
or None when the report has none or was not read) and `project` (the report's `target.project`, or None).
Without `tickets=True` its answer is unchanged, so the `report` command and `factory_status.py` do not carry
the map.
