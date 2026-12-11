# Quickstart: check the round kind on the execution card

## Contract

```bash
python3 -m unittest scripts.tests.test_factory_dashboard   # or: discover -s scripts/tests -p 'test_factory_dashboard.py'
```

Expected: the round tests give #553's shape `review` 1, 2, 3, null, 4 and `kind` null, null, null, `ci`, null,
with the reason, `scope` and `escalated` verbatim; the schema test validates the document; the fixture test
passes (after `DASHBOARD_FIXTURE_UPDATE=1 …` once).

Against core itself (PR #553's record is on develop):

```bash
python3 scripts/factory_dashboard.py --json --offline | python3 -c "import json,sys; d=json.load(sys.stdin); print([ (r['number'], r['review'], r['kind'], r['escalated']) for s in d['specs'] if s['directory']=='541-dashboard-in-products' for r in s['review']])"
```

Expected: `[(1, 1, None, None), (2, 2, None, None), (3, 3, None, None), (4, None, 'ci', None), (5, 4, None, '1. Zgoda')]`.

## Application

```bash
npm --prefix dashboard ci && npm --prefix dashboard run lint && npm --prefix dashboard run typecheck && npm --prefix dashboard test && npm --prefix dashboard run build
npm --prefix dashboard run e2e
```

Expected: the card's unit tests pass; e2e passes with axe. Baselines: take them from the CI run of the branch
(`npm --prefix dashboard run e2e:accept -- <run id>`, `docs/runbooks/visual-baselines.md`) after checking the
diff shows only the execution card states.

Local look: `python3 scripts/factory_dashboard.py` and open
`http://127.0.0.1:8765/#/delivery/execution?pr=553` (needs `gh`; offline, the spec's card is reachable through
its item).
