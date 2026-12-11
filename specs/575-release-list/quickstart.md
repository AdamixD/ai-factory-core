# Quickstart: check #575

From the repository root.

1. The contract (caps and totals, the fixture drift, the schema):

   ```bash
   python3 -m unittest discover -s scripts/tests -p 'test_factory_dashboard.py'
   ```

   Expected: pass; the tests with the cap made small show `since` cut and `since_total` true, with
   and without a tag.

2. Core's own document:

   ```bash
   python3 scripts/factory_dashboard.py --json --offline | python3 -c 'import json,sys; r=json.load(sys.stdin)["release"]; print(r["latest"]["tag"], len(r["since"]), r["since_total"])'
   ```

   Expected: the latest tag, then the same number twice (below 1,000).

3. The application (Node 26):

   ```bash
   npm --prefix dashboard ci && npm --prefix dashboard run lint && npm --prefix dashboard run typecheck && npm --prefix dashboard test && npm --prefix dashboard run build
   npm --prefix dashboard run e2e
   ```

   Expected: pass; `src/app/Overview.test.tsx` shows 25 of 59 rows, page 2 from the URL, the filter
   and the search, and the cut lines in English and Polish. The e2e run checks axe on the Overview
   states, the new release states "overview release paged", "overview release cut, filtered and searched" and "overview release without a tag" included (the screenshot comparison runs only in CI's
   container).

4. By eye: `python3 scripts/factory_dashboard.py` and open `http://127.0.0.1:8765/`. Overview →
   Release shows "N changes since", a table of 25 rows and the pages; `#/?page=2&type=%5B%22fix%22%5D`
   opens page 2 of the fixes (or page 1 when there are fewer).

5. Baselines: after the first CI run of the pull request, in `dashboard/`:
   `npm run e2e:accept -- <run id>`; review the images, commit them.
