# Quickstart: validate the ticket key (#621)

## Prerequisites

PR #659 (T-95) merged into `develop`; Python 3.12, `gh` signed in, Node 26.

## 1. The report carries the map

```bash
python3 -m unittest scripts/tests/test_tracker_sync_projection.py -k tickets
python3 -m unittest scripts/tests/test_tracker_read.py -k report
```

Expected: a `project` and a `full` report have `tickets` with every registered Ref; `bootstrap` and error
reports have none; `read_report` passes `tickets` and the report's project through. See
[contracts/report-tickets.md](contracts/report-tickets.md).

## 2. The build writes `tracker`

```bash
python3 -m unittest scripts/tests/test_factory_dashboard.py -k tracker
python3 scripts/factory_dashboard.py --json | python3 -c "import json,sys; print(json.dumps(json.load(sys.stdin)['tracker'], indent=1)[:600])"
python3 scripts/factory_dashboard.py --json --offline | python3 -c "import json,sys; t=json.load(sys.stdin)['tracker']; print(t['available'], t['reason'])"
```

Expected on core: `tracker.kind` `jira`, `#619` → `AF-195` once a bot run with this change has run (before
that: available false, "the latest report (mode project) has no tickets"); offline: `False offline`. A
repository with `external-tracker: none`: `tracker` is null and no `gh run` call is made. See
[contracts/dashboard-tracker.md](contracts/dashboard-tracker.md).

## 3. The app renders it

```bash
npm --prefix dashboard ci && npm --prefix dashboard run lint && npm --prefix dashboard run typecheck && npm --prefix dashboard test && npm --prefix dashboard run build
npm --prefix dashboard run e2e
```

Expected: Work's and Delivery's Item and Epic cells and the execution card's badges show the key as a muted
mono link to `<site>/browse/<KEY>`; with an unavailable map one notice "Jira keys: <reason>"; with
`tracker: null` the pages look as before (existing baselines unchanged); axe passes.

## 4. The local mode

```bash
python3 scripts/factory_dashboard.py
```

Open http://127.0.0.1:8765/work: keys after the IDs; the build reads the artifact at most every 10 minutes.
