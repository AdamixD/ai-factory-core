# Contract: `scripts/merge-pr.sh --dry-run` (delta to spec 001)

For a pull request into `develop`, or a `--hotfix` into `main`, whose head is behind its base, the dry run calls
`scripts/update-pr-branch.sh <remote> <base> <head> --expect-base <base SHA> --expect-head <head SHA> --dry-run`.
It prints one line:

| Update script | Line | Dry run exits |
|---|---|---|
| exit 0, `clean` | `merge-pr: dry run: the update of <head> with <base> would merge cleanly (register rows merged by the driver)` | 0 (after the other dry-run lines) |
| exit 0, `up-to-date …` | `merge-pr: dry run: <head> already contains <base>` | 0 |
| exit 3 | the update script's conflict line (stderr), then `merge-pr: error: dry run: the update of <head> with <base> would stop on a conflict (see above); nothing was pushed` | 3 |
| exit 1, or exit 3 without `conflict` (a failed fetch) | `merge-pr: error: dry run: could not predict the update (a branch moved, or a fetch failed; see above)` | 1 |

`--release` never predicts, because it never updates. The dry run still never pushes, waits or merges.
