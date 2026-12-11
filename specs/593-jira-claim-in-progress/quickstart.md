# Quickstart: validating #593

All offline; nothing reaches Jira or writes to GitHub.

1. The state rule on the fake Jira and fake GitHub:
   ```bash
   python3 -m unittest discover -s scripts/tests -p 'test_tracker_sync*.py'
   ```
   Expected: a claimed `ready` row's ticket is In Progress, an open pull request wins (In Review), an
   unassigned issue returns to its row's state, an intake issue's assignee changes nothing.
2. The workflow and the relay:
   ```bash
   python3 -m unittest discover -s scripts/tests -p 'test_tracker_sync_workflow.py'
   ```
   Expected: the triggers of `contracts/tracker-sync-workflow.md`; the relay dispatches only for `jira`
   and holds no secret; `issues` runs `project`.
3. The claim:
   ```bash
   bash scripts/tests/test_create_feature_branch.sh
   ```
   Expected: `CLAIMED:true` with a stub `gh` that succeeds, a warning and `CLAIMED:false` with one that
   fails or is missing, no `gh` call in a dry run.
4. The withdrawal and the consistency warning:
   ```bash
   python3 -m unittest discover -s scripts/tests -p 'test_withdraw.py'
   python3 -m unittest discover -s scripts/tests -p 'test_check_consistency.py'
   ```
   Expected: the assignees of closed issues are removed after the close; `stale-claim` at 5 working
   days, exit 0.
5. A pause and an abandonment (AC US2/5):
   ```bash
   python3 -m unittest discover -s scripts/tests -p 'test_claim_rules.py'
   ```
   Expected: the skills keep the claim on a pause and name the command that removes it on an
   abandonment; the evals `park-keeps-the-claim` and `abandon-removes-the-claim` of `af-orchestrate`
   run the behaviour in a fixture product.
6. The router's gate:
   ```bash
   python3 -m unittest discover -s scripts/tests -p 'test_factory_status.py'
   ```
   Expected: a `feat/` branch whose row exists only on the branch has the gate `not-in-roadmap`.
7. Generated files and the extension:
   ```bash
   uv run generator/factory_sync.py --check
   python3 scripts/ci/check_speckit_drift.py --offline
   ```
8. A live dry-run (the maintainer's token, never in the chat): after the merge,
   `python3 scripts/tracker_sync.py --mode project --dry-run --root .` lists In Progress for claimed
   issues.
