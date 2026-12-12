# Quickstart: validate #692

1. Tests (temporary repositories, a `gh` stub):

   ```bash
   python3 -m unittest scripts/tests/test_next_id.py
   ```

   Expected: every case passes, among them the unpushed branch, another worktree's uncommitted file, the ended
   branch and detached worktree, the clash and the no-clash cases, the live and fetched remote branches, and a pull
   request head read in the clone.

2. On core's clone, online and offline:

   ```bash
   time python3 scripts/next_id.py
   python3 scripts/next_id.py --offline --kind CR
   ```

   Expected: under 5 s; every ID above `origin/develop` is listed with its branch (and pull request), and the
   offline run says that open pull requests and live remote branches were not read.

3. Replay of 2026-12-12 (SC-001): in a scratch clone, commit ADR-0117 and CR-031 on a branch without a pull
   request in a second worktree; from the first worktree `python3 scripts/next_id.py --kind ADR` prints ADR-0118
   with that branch as the place.
