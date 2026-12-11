# Contract: `tracker_read.py report` – which run it reads (#619)

`read_report(run)` without a run id (the router, `factory_status.py`, and `tracker_read.py report`):

1. `gh run list --workflow tracker-sync.yml --status completed --limit 20 --json
   databaseId,conclusion,event,headBranch,updatedAt,url` (newest first).
2. Keep a run when `event` ∈ {`issues`, `schedule`, `workflow_dispatch`} and `conclusion` ≠ `cancelled`.
3. The first kept run is read as before (download `tracker-sync-report`, alarms, warnings, actions).
4. No kept run (or no completed run at all): `alarms` and `warnings` are `None` and `reason` is `no finished
   tracker-sync run of the bot (issues, schedule or workflow_dispatch, not cancelled) among the latest 20`.
   This is FR-57's "latest finished `tracker-sync` run" (spec Assumptions).

Unchanged: `read_report(run, run_id)` (used by `check` after its own dispatch); the errors for a missing workflow
and for output that is not JSON; exit codes of `report` (0 none, 1 alarms, 2 unknown).
