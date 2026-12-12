# Quickstart: validate the feature

Run from the repository root.

1. The driver's union and its limits:
   `python3 -m unittest scripts/tests/test_merge_registers.py`. Expect the new union cases to pass, the
   removal, reorder, mixed "Source", link and repeat cases to conflict, and every earlier case unchanged.
2. The observed case (SC-001):
   `git -c merge.register.driver="python3 $PWD/scripts/merge_registers.py %O %A %B %P" merge-tree --write-tree --name-only 7ea1076b eac7a3fd`.
   Expect `docs/adr/README.md` to be absent from the conflicting files, and `docs/tech.md`,
   `scripts/factory_dashboard.py` and `scripts/tests/test_factory_dashboard.py` to remain.
3. The train's update and prediction against a throwaway remote: `bash scripts/tests/test_update_branch.sh`.
   Expect the "Refined by" update to be clean, the predictions (clean, register row, other file) with their exit
   codes, and unchanged refs and worktrees after each prediction.
4. The dry run's line and exit code: `bash scripts/tests/test_merge_pr_dry_run.sh`.
5. The generated skills are in sync: `uv run generator/factory_sync.py --check`.
