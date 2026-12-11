# Quickstart: validating the delivery windows

Prerequisites: `uv`, Node 26, Docker for visual baselines (`docs/runbooks/visual-baselines.md`).

1. Collector: `python3 -m unittest scripts.tests.test_factory_dashboard -k windows` (from the repository
   root with `scripts/tests` discovery as in `AGENTS.md`) – five windows in order; the 7-day window
   counts the merges of the last week only; a merge at the start is outside.
2. Application: `npm --prefix dashboard ci && npm --prefix dashboard run lint && npm --prefix dashboard run
   typecheck && npm --prefix dashboard test` – `?window=1d` and `?window=7d` restore their window, an
   unknown value shows the release window, a window of at most 7 days shows no rate per week.
3. End to end: `npm --prefix dashboard run build && npm --prefix dashboard run e2e` – "7 days" shows
   counts without "per week"; at 375 px the window choice is a select and the page has no sideways
   scroll; axe passes.
4. By hand: `python3 scripts/factory_dashboard.py`, open `http://127.0.0.1:8765/delivery`, choose "1 day"
   and "7 days"; narrow the window below 640 px and choose from the select.
