# Quickstart: validate the review rounds count

Prerequisites: Python 3.12+, uv; Node 26 for the dashboard checks.

1. Regression tests (spec US1, US2):

   ```bash
   python3 -m unittest discover -s scripts/tests -p test_factory_dashboard.py -k round
   ```

   Expected: #553's shape (review rounds 1–3, a technical round, review round 4) gives
   `review.last.round` 4 and the window's `rounds.total` 4, its `rounds[].number` stay 1–5; a record
   whose last round is technical after two review rounds gives 2.

2. The whole suite and the contract:

   ```bash
   python3 -m unittest discover -s scripts/tests -p 'test_*.py'
   npm --prefix dashboard ci && npm --prefix dashboard run lint && npm --prefix dashboard run typecheck && npm --prefix dashboard test && npm --prefix dashboard run build
   ```

   Expected: green; no e2e baseline changes (the fixture is unchanged).

3. On `develop`'s own records (optional): build the document and read #553's fact.

   ```bash
   python3 scripts/factory_dashboard.py --offline --output "$TMPDIR/dashboard.json"
   python3 -c "import json,os; d=json.load(open(os.environ['TMPDIR']+'/dashboard.json')); print([f['review']['last'] for f in d['delivery']['pull_requests'] if f['number']==553])"
   ```

   Expected: `[{'round': 4, 'verdict': 'pass'}]`.
