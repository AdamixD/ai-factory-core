# Contract: `scripts/merge-pr.sh`

```text
scripts/merge-pr.sh <pr-number> [--release] [--dry-run] [--yes] [--max-rounds N]
```

| Option | Meaning |
|---|---|
| `<pr-number>` | pull request in the current repository (`gh repo view`) |
| `--release` | `develop → main` with a merge commit; required for that pair, refused for any other. Never updates the head (`develop`): when `main` is ahead it merges only if `main` adds nothing `develop` lacks (`git merge-tree`), else refuses (#290, ADR-0066) |
| `--dry-run` | read-only: validates and reports; never updates, waits or merges |
| `--yes` | skip the interactive confirmation (the caller already confirmed) |
| `--max-rounds N` | maximum update rounds, default 5 |

Environment: `MERGE_PR_POLL_SECONDS` (default 10), `MERGE_PR_TIMEOUT_SECONDS`
(default 1800) for waiting on checks.

| Exit code | Meaning |
|---|---|
| 0 | merged, or dry run completed |
| 1 | refused: precondition failed (state, base, base not green, declined) |
| 2 | checks on the head failed |
| 3 | branch update failed (conflict) or merge rejected |
| 4 | too many rounds or timeout |
| 64 | usage error |

Output: one line per step, prefixed `merge-pr:`; errors on stderr.
