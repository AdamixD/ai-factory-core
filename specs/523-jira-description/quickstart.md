# Quickstart: validate the description mirror

## Prerequisites

Python 3, a clone of core on `feat/523-jira-description`. No Jira, no token: the tests use the fake Jira and the
fake GitHub.

## Run

```bash
python3 -m unittest scripts/tests/test_tracker_sync_description.py -v
python3 -m unittest discover -s scripts/tests -p 'test_tracker_sync*.py'
python3 -m unittest scripts/tests/test_check_consistency.py
uv run generator/factory_sync.py --check
```

## Expected

| Scenario (spec) | Test class |
|---|---|
| US1/1–5, SC-001, SC-002 | `Mirror` – backfill, no rewrite, body edit, Item and Notes, creation |
| US2/1–5, SC-003 | `PersonEdit` – comment and restore, fuse, changed source after the fuse, backfill comment, intake untouched |
| US3/1–2, SC-004 | `Limit` – existing ticket kept, new ticket's note, warnings |
| US3/3 | `test_check_consistency.py` – drift `long-body` |
| FR-002 | `Converter` – every construct, ADF validity, never fails |
| FR-012 | `Mirror.test_dry_run_lists_the_writes` |

## On core's project (after the merge, by the maintainer)

Dispatch `tracker-sync` with mode `full` and dry-run: the planned writes list one description per registered ticket
and a comment for each ticket whose description a person changed. Then without dry-run; check AF-103's description.
