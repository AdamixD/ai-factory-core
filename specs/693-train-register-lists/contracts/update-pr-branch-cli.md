# Contract: `scripts/update-pr-branch.sh` (delta to spec 004)

```text
scripts/update-pr-branch.sh <remote> <base> <head> [--expect-base SHA] [--expect-head SHA] [--dry-run]
```

The base contract is `specs/004-parallel-doc-appends/contracts/update-pr-branch-cli.md`. This feature adds:

| Step | Behaviour |
|---|---|
| fetch | `git fetch --no-write-fetch-head --refmap=` (no remote-tracking ref is refreshed or created as a side effect). The temporary refs `refs/update-pr-branch/*` are deleted on exit, as before |
| `--dry-run` | the same steps up to and including the merge in the temporary detached worktree. Then: no push. stdout `up-to-date <head SHA>`, `clean` or `conflict`. The worktree and refs are removed |
| conflict (both modes) | git's merge output on stderr, then one error line: `merge conflict: register rows the driver cannot merge: <path> (<ID>: <why>; …), …; other files: <path> …; merge <base> into <head> by hand in a clone with the register driver (AGENTS.md setup), then review the resolution in a round 'Kind: technical – base merge: …' (ADR-0071)`. A part with no files is left out. A register file without a driver message reads `<path> (text outside the tables)` |

A register file is one whose `merge` attribute is `register` (`git check-attr merge`, `.gitattributes`).

| Exit code | Meaning (unchanged codes, new dry-run meanings) |
|---|---|
| 0 | updated or up to date; `--dry-run`: up to date or clean |
| 1 | an expected SHA did not match, or a protected head |
| 3 | merge conflict (both modes) or push rejected |
| 64 | usage error |

With `--dry-run` nothing is pushed. The caller's branch, working tree, refs and worktree list stay as they were.
