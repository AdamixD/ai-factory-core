# Contract: the helper-source block of the exempting steps

Present byte-identical in the `run:` block of `Spec artefacts` (`stacks/common/managed/ci.yml`), `Catalogue`
(`stacks/react/managed/ci.yml`), `Review record` and `Review summary` (`stacks/common/managed/review.yml`).

**Inputs** (shell variables set before the block): `dir` – the directory of the copied check; `base` – the merge
base SHA; `HEAD_REF` – the pull request's head branch, from `env` only.

**Output**: `$dir/sync_exemption.py` or no such file; one log line `Sync exemption helper: <source>`.

| Head branch | Download of core's helper at `vX.Y.Z` | Helper placed | Log source |
|---|---|---|---|
| `sync/<N>-core-vX.Y.Z` | succeeds | core's at `vX.Y.Z` | `ai-factory-core vX.Y.Z` |
| `sync/<N>-core-vX.Y.Z` | fails (network, 404) | the merge base's, if any; `::warning` | `the merge base` or `none (nothing is exempt)` |
| `sync/<N>-core-vX.Y.Z`, merge base without `.github/workflows/core-sync.yml` (review R1-2) | not attempted | the merge base's, if any | `the merge base` or `none (nothing is exempt)` |
| anything else | not attempted | the merge base's, if any | `the merge base` or `none (nothing is exempt)` |

Never: the head's `scripts/ci/sync_exemption.py`, a repository other than `AdamixD/ai-factory-core`, a token, a
`${{ }}` expression inside the block.

# Contract: the relay without the bot

`tracker-sync.yml`, job `relay`, step "Dispatch mode project": when `scripts/tracker_sync.py` is not a file in the
checked-out commit, print `::notice title=tracker-sync relay::$TARGET has no scripts/tracker_sync.py yet (the Jira
overlay arrives with a core sync); nothing is dispatched` and exit 0 before any other command. Otherwise unchanged.
