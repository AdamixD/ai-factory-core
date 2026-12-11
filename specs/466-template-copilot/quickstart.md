# Quickstart: validating T-66

Run from the repository root on the feature branch.

1. State reader tests (scratch home, every state of `vscode`):
   ```bash
   python3 -m unittest scripts.tests.test_factory_status
   ```
   Expected: pass; `vscode` reaches `n/a` (no copilot, no settings), `done`, and unknown for each cause of
   `data-model.md`; the gate `setup-incomplete` never names `vscode`.
2. Init test and the generator suite:
   ```bash
   uv run --no-project --with pyyaml==6.0.4 --with skills-ref==0.1.1 python -m unittest discover -s generator/tests -t generator
   ```
   Expected: the fresh product's `AGENTS.md`, `docs/tech.md`, `docs/structure.md` name the Copilot files,
   `AGENTS.md` names `/af-factory` and the VS Code step, `bootstrap.md` step 9 names core's runbook.
3. Generated files and Spec Kit drift:
   ```bash
   uv run generator/factory_sync.py --check
   python3 scripts/ci/check_speckit_drift.py --offline
   ```
4. The template smoke (react) and the init smoke as in `AGENTS.md` "Checks".
5. Your own machine, by hand (not a test): paste the block of `docs/runbooks/vscode-copilot.md` section 2 into
   your VS Code user settings, then `python3 scripts/factory_status.py --json` shows `vscode` `done`; remove the
   marker entry and it shows unknown with "lack the runbook's allowlist entry".
6. The allowlist block against commands (contract `runbook.md`): each routine `git`/`gh` command matches a key
   (JavaScript regex semantics, checked with Python's `re` for these patterns); `git push origin feat/1-x`,
   `gh pr create`, `python3 scripts/factory_status.py` and `.specify/scripts/bash/check-prerequisites.sh` match
   none (a unit test holds the block from the runbook and checks this).
