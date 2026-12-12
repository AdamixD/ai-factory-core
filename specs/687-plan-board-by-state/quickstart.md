# Quickstart: validate #687

Prerequisites: Node 26, Python 3.12, `uv`; in core.

1. Collector and contract:
   `python3 -m unittest scripts.tests.test_factory_dashboard` – passes, including the release-containment tests.
   `python3 scripts/factory_dashboard.py --json --offline | python3 -c "import json,sys; d=json.load(sys.stdin); print(d['release']['tags'][-1], sum(m['released_in'] is None for m in d['merged']))"`
   – prints the latest tag and the number of merges since it (equals `release.since_total`'s merged pull requests).
2. The app: `npm --prefix dashboard ci && npm --prefix dashboard run lint && npm --prefix dashboard run typecheck && npm --prefix dashboard test && npm --prefix dashboard run build`.
3. End to end with axe: `npm --prefix dashboard run e2e` (baselines in the pinned container,
   `docs/runbooks/visual-baselines.md`).
4. By hand: `python3 scripts/factory_dashboard.py`, open http://127.0.0.1:8765/plan:
   - US-56 under In progress and every open item of Next and Later on the board with no filter;
   - "n deferred-findings Tasks hidden" links to Findings;
   - the Done column names `v0.4.1`; switching to 30 days adds older work, newest first;
   - US-23 says "Waits for US-24 (planned)" with a dashed border;
   - `/plan?epic=E6` shows only T-69 and T-77 among the open cards;
   - Overview lists E9, E6 and E8 with progress; "Done" lists E7 and expanding it shows its items; "Open on Plan" opens
     `/plan?epic=E7`.
