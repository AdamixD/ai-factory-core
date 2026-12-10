# Quickstart: validate the agent cost (spec 524)

Prerequisites: Python 3, Node 26, `npm --prefix dashboard ci` done; Docker for visual baselines.

1. **Price table and cost rules** – unit tests:
   ```bash
   python3 -m unittest discover -s scripts/tests -p "test_*.py"
   ```
   Expected: the committed table has no problem; synthetic records give exact costs, ranges (no split, Haiku
   5.5 tier) and unknown costs (no price, Copilot without tokens, no table, a `Usage:` line) as in
   [data-model.md](data-model.md); windows give total, medians, n and `without`; every built document
   validates against `dashboard/dashboard.schema.json`.
2. **The split and fast mode** – the session-sources tests read synthetic Claude Code lines with and without
   `cache_creation` and one with `speed: "fast"`; the summary shows the split and `<id>:fast`.
3. **Real data** – on this branch:
   ```bash
   python3 scripts/session_sources | python3 -c "import json,sys; d=json.load(sys.stdin); print(d['tools'][0]['attributed']['totals']['all'])"
   python3 scripts/factory_dashboard.py --json --offline | python3 -c "import json,sys; d=json.load(sys.stdin); print([w['cost'] for w in d['delivery']['windows']]); print(d['delivery']['prices'])"
   ```
   Expected: the totals carry `cache_write_5m_tokens` and `cache_write_1h_tokens`; the windows carry `cost`;
   `prices.available` is true with `as_of` 2026-12-10.
4. **The application** – `npm --prefix dashboard run lint && npm --prefix dashboard run typecheck && npm --prefix dashboard test && npm --prefix dashboard run build`, then `npm --prefix dashboard run e2e`.
   Expected: the card shows the four token columns, the cost per tool, the total with the estimate label and
   "< 1 min"; Delivery shows the cost section with n and the merged table's Cost column; axe passes.
5. **Products** – the init smoke (`AGENTS.md`, "Checks") installs `scripts/model_prices.json` beside
   `scripts/factory_dashboard.py`.
