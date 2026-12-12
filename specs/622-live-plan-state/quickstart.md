# Quickstart: validate live states on Plan (#622)

## Prerequisites

Node 26, uv and Python 3.12, and `gh` signed in for the local run. Run from the repository root.

## 1. The rule and the bot (FR-001, FR-002, FR-010)

```bash
python3 -m unittest scripts.tests.test_item_state scripts.tests.test_tracker_sync_projection
python3 -m unittest discover -s scripts/tests -p 'test_tracker_sync*.py'
```

Expected:
- every case of `dashboard/src/test/item-state.cases.json` agrees between Jira and the board;
- the bot's suites pass unchanged.

## 2. The contract (FR-003, FR-004)

```bash
python3 -m unittest scripts.tests.test_factory_dashboard
python3 scripts/factory_dashboard.py --json --offline | python3 -c "import json,sys; d=json.load(sys.stdin); print({i['id']: (i['row_state'], i['state']) for i in d['items'][:5]})"
```

Expected: offline, each item's `state` equals its `row_state`, except a `done` row whose issue is known to be open.

## 3. The app (FR-005 to FR-009)

```bash
npm --prefix dashboard ci && npm --prefix dashboard run lint && npm --prefix dashboard run typecheck && npm --prefix dashboard test && npm --prefix dashboard run build
npm --prefix dashboard run e2e -- plan.spec.ts live.spec.ts
```

Expected:
- `state.test.ts` passes the shared cases;
- Plan shows five columns;
- the fixture's claimed item shows the badge "claimed" and "@…";
- the live test moves an item to In progress after a refresh with a new assignee.

## 4. Locally, by eye

```bash
python3 scripts/factory_dashboard.py
```

Open http://127.0.0.1:8765/plan. An issue you are assigned to shows in In progress. A worktree with an
`af-brief.md` and no `af-report.md` shows "session running" on its item.
