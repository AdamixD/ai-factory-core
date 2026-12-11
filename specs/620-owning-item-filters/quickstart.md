# Quickstart: validate #620

Prerequisites: Python 3.12+, `uv`, Node 26, `gh` signed in (step 5 only), Docker (baselines).

1. Contract and owner rule (Python):
   `python3 -m unittest scripts/tests/test_factory_dashboard.py`. Expect the owner tests (row, parent row,
   rowless Bug under an epic, epic without a row, loop, unknown parent, offline) and the regenerated fixture to
   pass. Regenerate the fixture with `DASHBOARD_FIXTURE_UPDATE=1` after a deliberate change.
2. Contract (app): `npm --prefix dashboard test -- contract.rules`. The fixture follows
   `dashboard/dashboard.schema.json`, `issues` included.
3. App: `npm --prefix dashboard run lint && npm --prefix dashboard run typecheck && npm --prefix dashboard test`.
   Expect Work, Delivery, the execution card and Plan tests to show the item and epic, the filters to act, the
   single URL value to be accepted and the live "next snapshot" case.
4. End to end with axe and baselines: `npm --prefix dashboard run build && npm --prefix dashboard run e2e`; new
   baselines through `npm --prefix dashboard run e2e:update` (Docker, `docs/runbooks/visual-baselines.md`).
   Expect the new scenarios "work filtered by epic", "work filtered by item" (reload kept) and the updated Work,
   Delivery, execution card and Plan baselines.
5. Core itself: `python3 scripts/factory_dashboard.py --json --mode snapshot > /tmp/d.json` (with `gh`), then
   check that `issues` holds #619 with `epic.id == "E8"` and that the file grew by less than 150 KB against
   `develop`'s build (SC-004).
6. By hand: `python3 scripts/factory_dashboard.py` and open `http://127.0.0.1:8765/#/work?epic=E9`: only E9's
   open pull requests; reload keeps the filter.
