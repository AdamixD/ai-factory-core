# Quickstart: validate the product dashboard snapshot on Pages

From the repository root.

1. Unit tests (the workflow read and its steps run with a stub `gh`; the setup step's states):
   `python3 -m unittest discover -s scripts/tests -p 'test_*.py'` – all pass, including
   `test_dashboard_workflow` and the `pages` cases of `test_factory_status`.
2. Ruleset derivation needs PyYAML:
   `uv run --no-project --with pyyaml==6.0.4 python -m unittest discover -s scripts/tests -p test_dashboard_workflow.py`
   – the case that derives `Dashboard snapshot` and `Dashboard on Pages` runs (it is skipped without
   PyYAML).
3. Generated files and generator tests: `uv run generator/factory_sync.py --check` and
   `uv run --no-project --with pyyaml==6.0.4 --with skills-ref==0.1.1 python -m unittest discover -s generator/tests -t generator`.
4. A product from `factory init`:
   `d="$(mktemp -d)/react"; uv run generator/factory_init.py --product smoke --stack react --skip-speckit "$d"`
   – `$d/.github/workflows/dashboard.yml` equals `stacks/common/managed/dashboard.yml`; in `$d`,
   `python3 scripts/factory_status.py --json --offline` lists `pages` after `rulesets` (state
   `null`, "GitHub was not read").
5. The site in that product: copy a built bundle (core's `dashboard/dist` without `.vite/`, or a
   release archive) to `$d/.factory/dashboard/`, run the `Assemble the site` block with
   `RUNNER_TEMP` set: the site holds `index.html`, the assets and `dashboard.json`; serving it with
   `python3 -m http.server` shows the product's dashboard. With a build at hand,
   `test_dashboard_workflow.SiteLoads` does the same automatically (skipped without `dashboard/dist`).
   Recorded 2026-12-11 (review R1-2): the bundle built from this branch, assembled by the step in a
   `factory init` product and served under `/site/`, showed the product "smoke" as a "CI snapshot"
   with its stage, gates and next steps from the run's own `dashboard.json`.
6. Core's own setup list online: `python3 scripts/factory_status.py --json | jq '.setup[] | select(.id=="pages")'`
   – `done`.
