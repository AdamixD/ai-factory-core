# Quickstart: validate #619

## Local

```bash
python3 -m unittest scripts/tests/test_tracker_sync_workflow.py scripts/tests/test_tracker_read.py -v
uv run generator/factory_sync.py --check          # core's copy equals the managed source
python3 -m unittest discover -s scripts/tests -p 'test_*.py'
d="$(mktemp -d)/react"; uv run generator/factory_init.py --product smoke --stack react --skip-speckit "$d" && uv run generator/stack_smoke.py --stack react "$d"
```

Expected: the workflow tests show that a push run holds only job `relay` (see
[contracts/tracker-sync-workflow.md](contracts/tracker-sync-workflow.md)), that the relay dispatches on the pushed
branch, retries twice with a stubbed `sleep` and fails after the third failure; the reader tests show the report
of the newest bot run read past relay and cancelled runs
([contracts/tracker-read-report.md](contracts/tracker-read-report.md)).

## After the merge (core, the overlay on)

1. The train's merge of this pull request: the push run of `tracker-sync` on the new `develop` commit has one job,
   `Relay`, green; a `workflow_dispatch` run follows with job `Jira`.
2. The next train merge that closes an issue: whatever run GitHub cancels in the group, `merge-pr.sh` finds
   `develop` green without a rerun.
3. `python3 scripts/tracker_read.py report` names an `issues`, `schedule` or `workflow_dispatch` run.
