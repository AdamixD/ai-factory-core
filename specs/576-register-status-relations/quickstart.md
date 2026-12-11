# Quickstart: verify the register statuses and relations

1. CI `Document IDs` passes on the repository and fails a broken row:
   ```bash
   python3 scripts/ci/check_doc_ids.py --base origin/develop
   python3 -m unittest scripts/tests/test_check_doc_ids.py
   ```
   Expected: `[ok]` for every part; the tests include a row with an unescaped `|` (fails with
   `has 8 cells, the header has 7`) and one with `\|` (passes).

2. The contract on core itself:
   ```bash
   python3 scripts/factory_dashboard.py --json --offline | python3 -c "import json,sys; d=json.load(sys.stdin); r={x['id']:x for x in d['requirements']}; print([(i, r[i]['status'], r[i]['replaced_by']) for i in ('FR-43','FR-46','FR-48')]); print(sorted({x['status'] for x in d['requirements']}))"
   ```
   Expected: `deprecated FR-46`, `deprecated FR-48`, `implemented None`; the set of statuses holds
   single words only.

3. Contract and fixture tests:
   ```bash
   python3 -m unittest scripts/tests/test_factory_dashboard.py
   ```

4. The application:
   ```bash
   npm --prefix dashboard ci && npm --prefix dashboard run lint && npm --prefix dashboard run typecheck && npm --prefix dashboard test && npm --prefix dashboard run build
   npm --prefix dashboard run e2e
   ```
   Expected: Requirements shows `deprecated` for FR-91 with "replaced by FR-90" under Relations; the
   status filter lists the words present in lifecycle order; Changes has one Relations column; the
   register baselines differ only in those columns (new baselines from CI, `npm run e2e:accept -- <run id>`).

5. Locally: `python3 scripts/factory_dashboard.py` and open Requirements: FR-43, FR-46, FR-48 show
   their real status; a relation of FR-48 opens FR-46's graph node.
