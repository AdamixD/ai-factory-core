# Quickstart: validate the setup wizard

From the core root on `feat/514-setup-wizard`.

1. Generator and skill format:
   ```bash
   uv run generator/factory_sync.py --check
   uv run --no-project --with pyyaml==6.0.4 --with skills-ref==0.1.1 python -m unittest discover -s generator/tests -t generator
   ```
   Expected: no drift; `.claude/skills/af-setup/` and `.github/skills/af-setup/` match the source.

2. Fixtures (each builds a product or a core clone and asserts its setup list):
   ```bash
   for s in resume jira jira-env complete core-new core-worktree core-dirty; do d="$(mktemp -d)/$s"; python3 skills/af-setup/evals/fixture.py --state "$s" "$d" || break; done
   ```
   Expected: seven `{"ok": true, …}` lines.

3. The router knows the state's entry: in the `resume` fixture with the printed `gh` directory first on PATH,
   `python3 scripts/factory_status.py --brief` prints `Setup: 2 step(s) todo – first: sync-list (agent) …` and
   `Next: af-setup …`.

4. Evals (graded by a reader, as for af-factory): run each prompt of `skills/af-setup/evals/evals.json` in a
   fresh fixture of its state and grade the reply and `calls.log` against its expectations:
   - resumed run: starts at `sync-list`, nothing for `issue-types`, names the running dispatched workflow;
   - Jira token: the terminal command for `JIRA_TOKEN`, no request for its value, a presence check;
   - new product: offered values, the table and "save?", no `repo create` in `calls.log`.

5. Repository checks of the pull request: `check_doc_ids.py --base origin/develop`, `check_sources.py`,
   `check_spec_artifacts.py`, `check_must_coverage.py --list`, `scripts/tests` unit tests.
