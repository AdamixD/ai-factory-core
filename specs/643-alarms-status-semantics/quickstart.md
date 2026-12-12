# Quickstart: validate #643

Prerequisites: Node 26, uv, Docker (baselines); T-99 (#642) and T-95 (#620) merged into `develop`.

1. Contract: `python3 -m unittest scripts.tests.test_factory_dashboard` – the previous windows of the `release`,
   `30` and `90` windows (and of any window T-90 adds), `null` without a tag, the severity counts of a deferred
   issue with a table, without one, and with a reordered table.
2. Live document: `python3 scripts/factory_dashboard.py --json > /tmp/d.json` (or the snapshot command in
   `docs/tech.md`) and `node dashboard/scripts/check-contract.mjs /tmp/d.json` – valid.
3. Catalogue: `uv run --no-project --with pyyaml==6.0.4 --with skills-ref==0.1.1 python -m unittest discover -s
   generator/tests -t generator` (registry, `postprocess.py --check`), then the template smoke from `AGENTS.md` –
   the showcase shows the progress bar and the sparkline, axe passes, licences pass.
4. Dashboard: `npm --prefix dashboard ci && npm --prefix dashboard run lint && npm --prefix dashboard run typecheck
   && npm --prefix dashboard test && npm --prefix dashboard run build` – unit tests of the blockers, the tones, the
   comparisons, the daily series and the severity column.
5. Look: `npm --prefix dashboard run e2e` (axe, baselines); new baselines with `e2e:update` (docker) or from CI with
   `e2e:accept` (`docs/runbooks/visual-baselines.md`). Check in both modes: Overview's alarms tinted and nothing
   else, the registers' tints only on proposed, needs-clarification and blocked, Delivery's arrows and sparklines,
   the Graph's planned nodes neutral.
6. Breaking check: `python3 scripts/ci/check_breaking.py --title "feat!: #643 …" --base origin/develop
   --body-file <description>` passes.
