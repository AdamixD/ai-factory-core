---
name: af-merge
description: "Merge a pull request through the merge train (scripts/merge-pr.sh). Use when asked to merge or land a pull request, or to release develop into main."
---

# af-merge

The **merge train** is the only merge path into `develop` and `main` (core ADR-0002):
the script updates the branch with the base tip, waits for green CI on that exact
head, and merges only that head. Options and exit codes: `scripts/merge-pr.sh --help`.
Into `develop` the update is a local merge pushed to the pull request branch
(`scripts/update-pr-branch.sh`, core ADR-0003), so run it from a clone with push access;
a pull request that GitHub shows as conflicting only in the requirements register
or the ADR index is expected to update cleanly.

## Steps

1. **Identify** the pull request number. A `develop → main` pull request is a
   release: add `--release` to every command below.
2. **Preview**: run `scripts/merge-pr.sh <pr> --dry-run`. Done when it exits 0;
   on any other exit code, report its error line to the maintainer and stop.
3. **Confirm**: show the maintainer the preview (base, head, behind-by, merge
   method) and ask whether to merge. Continue only on an explicit yes given in
   this session for this pull request.
4. **Merge**: run `scripts/merge-pr.sh <pr> --yes` in the background (waiting for
   CI can take minutes). Done when it exits 0 and prints `merged #<pr>`.
5. **Report**: the merge result, or the exit code and the step that stopped the
   train (1 refused, 2 checks failed, 3 update or merge failed, 4 base kept moving
   or timeout). After a merge, sync locally: `git switch <base> && git pull --ff-only`.

The merge train replaces the GitHub merge button and `gh pr merge`; when the
script refuses, fix the cause it names and run it again.
