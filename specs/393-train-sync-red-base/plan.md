# Implementation Plan: The merge train takes the sync that fixes a red develop

**Branch**: `fix/393-train-sync-red-base` | **Date**: 2026-12-09 | **Spec**: [spec.md](spec.md)

## Summary

Step 2 of the train refused every pull request onto a red base, so a product whose `develop` core
made red could not take the sync that fixes it. Into `develop`, a failed base now lets through a
`sync/` head that the base's sync-exemption helper finds exempt; the head must be green, and step 4
requires `Core sync` from the base and repeats the helper on the merged head.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (`scripts/`, `.github/`) |
| II. `docs/` living state | Pass – `docs/tech.md`, `docs/runbooks/product-sync.md`, ADR-0077 (accepted 2026-12-09); a Bug has no roadmap row |
| III. Stable IDs | Pass – one new ADR, its number from the coordinating session |
| VI. `MUST` rules have checks | Pass – no rule changes; GR-GIT-005 holds (green head), the shell test is the regression check |

## Design

- `scripts/merge-pr.sh` (managed in products, `stacks/common/stack.yaml`):
  - `SYNC_BRANCH_RE`, a bash copy of `process_rules.SYNC_BRANCH`, and `SYNC_HELPER`.
  - `sync_exemption_of <sha>`: `not` outside `develop` or for `--release` and `--hotfix`, and for
    a head that is not a sync branch. Otherwise it fetches the base and the head from the remote,
    takes `scripts/ci/sync_exemption.py` from `<remote>/<base>` into a temporary directory and
    runs it with `--base <remote>/<base> --head <sha> --head-branch <head>`. It prints
    `exempt <reason>` or `not <reason>`; a missing helper, a failed fetch or a helper error is
    `not`.
  - Step 2: exit 2 of `wait_for_checks` (failed checks) calls `red_base_exemption`. A non-sync
    head dies with the old message; a sync head dies with the helper's reason, or sets
    `sync_red_base=1` and logs the exemption. Exit 4 (no checks, timeout) dies as before. A dry
    run logs the helper's decision for a failed base and a sync head, and otherwise behaves as
    before.
  - Step 4: under the exemption, `Core sync` `absent` dies. The helper runs again on the final
    `head_sha` and must still say `exempt`.
  - The header says so (the usage range grows by one line).
- `scripts/tests/test_merge_pr_sync_red_base.sh` (new; CI job `Shell scripts`): a fake `gh` and a
  local product clone. Its `develop` is synced from v0.3.2 with the helper copied from core;
  `sync/11` is a pure sync to v0.3.3, `sync/12` the same plus a product file, `feat/13` a
  product change, and `develop-bare` is `develop` without the helper.
- `scripts/tests/test_process_rules.py`: `SYNC_BRANCH_RE` matches the same names as
  `process_rules.SYNC_BRANCH`.
- Docs: `docs/runbooks/merge-train.md` (the exception), `docs/tech.md` (the sync section's merge-train bullets and the branch protection table),
  `docs/runbooks/product-sync.md` section 4 (the case and the one-off recovery), ADR-0077 and
  its index row, with ADR-0002 and ADR-0064 refined by it.
- Not changed: `scripts/ci/sync_exemption.py`, `stacks/common/managed/ci.yml` and `review.yml`,
  the `af-merge` skill (the train's messages explain the exemption).

## Breaking change (ADR-0074)

Not breaking. `scripts/merge-pr.sh` is managed (signal W1): every pull request it merged before
it still merges, and it refuses nothing new; options and exit codes are unchanged. The only
other change for a product is a dry-run line for a red base and a `sync/` head.

## Tests

- Red: `scripts/tests/test_merge_pr_sync_red_base.sh` on `develop` (`852ba64`) fails for the
  exempt sync pull request (exit 1, nothing merged), for the red head (exit 1, not 2) and for
  the messages that name the exemption, the helper's reason, `Core sync` and the missing helper.
- Green: the same test, the other merge train tests (`test_merge_pr_*.sh`,
  `test_checks_state.sh`), ShellCheck, the unit tests and the checks of `AGENTS.md`.
