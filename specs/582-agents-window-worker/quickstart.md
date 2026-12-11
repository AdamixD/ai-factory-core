# Quickstart: verify the fix of #582

## In the repository

```bash
uv run generator/factory_sync.py --check          # no generated file changes
git diff --stat origin/develop...HEAD             # only docs/runbooks/copilot-harness-test.md and specs/582-agents-window-worker/
python3 scripts/ci/check_doc_ids.py --base origin/develop
python3 scripts/ci/check_sources.py
python3 scripts/ci/check_spec_artifacts.py --base origin/develop --head-branch "$(git branch --show-current)"
```

Expected: every command passes.

## Read the runbook

In `docs/runbooks/copilot-harness-test.md`:

1. The setup table's repository row says the product of 2026-12-10 predates `af-worker`
   (spec FR-006).
2. "To repeat" says: generate the throwaway product from the core commit under test, check that
   `.github/agents` holds every agent the profile selects, and that an existing product gets
   `af-worker` through product sync from a core release (FR-003, FR-004).
3. The section "Agents window (Bug #582)" gives the date, VS Code version, the probe agents and
   their `tools`, what both surfaces listed, that `p582-full` ran, and the cause (FR-001, FR-002).

## On a machine with VS Code (optional, repeats the probe)

Generate a product from the branch's core commit (`factory init … --agents claude,copilot`), open
it in VS Code, start a session in the Agents window in that folder and ask for the subagents it can
use: `af-worker` is listed; ask it to start `af-worker` for a read-only task: the worker runs.
