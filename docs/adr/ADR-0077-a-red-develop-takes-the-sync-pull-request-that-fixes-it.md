---
status: accepted
date: 2026-12-09
decision-date: 2026-12-09
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0002, ADR-0064
---
# ADR-0077 A red develop takes the sync pull request that fixes it

## Context and Problem Statement
The merge train refuses every pull request while the base tip is not green (ADR-0002: "a red
`develop` stops the train"). In a product, a file core manages can turn `develop` red. That
happened in report-service run2, bootstrapped from v0.3.0, whose managed image smoke failed on a
fresh volume (#382). The fix reaches a product only through the sync pull request (ADR-0021,
ADR-0064). So the train refused the one pull request that would turn `develop` green.
AdamixD/ai-factory-report-service#11 (sync to v0.3.2, every check green, `API image`
included) stopped at step 2 of the train. It was merged once outside the train with the
maintainer's approval (`515a74c`), which GR-GIT-004 and ADR-0002 allow for no pull request.
Every product runs its own managed copy of the train, so a rule for this case must already be in
that copy when the next one happens (#393).

How does a product take the sync that fixes a `develop` made red by core?

## Decision Drivers
- the train stays the only merge path, and every merge has green checks on its head (ADR-0002,
  GR-GIT-004, GR-GIT-005, ADR-0070: no check override)
- only core's content may ride onto a red base: nothing the product wrote
- the rule must be checked by what the train can see, from the base, so a pull request cannot
  change it for itself (ADR-0064)

## Considered Options
1. Into `develop`, the train takes an exempt sync pull request onto a red base when its head is
   green and its `Core sync` comes from the base's `core-sync.yml`
2. The base counts only the checks that also pass on the head (a base red only where the head is
   green counts as green)
3. No change: a red `develop` caused by core is merged outside the train with the maintainer's
   approval

## Decision Outcome
Chosen option: "1", because it lets only core's own files, verified at the sync's tag, onto a
red base, keeps every other rule of the train, and is decided by the helper the checks of the
sync exemption already use.

- **When.** Step 2 of `scripts/merge-pr.sh`, into `develop`, when the base tip's checks fail.
  A base whose checks are missing, pending past the timeout, or that is `main` (`--release`,
  `--hotfix`) is refused as before.
- **Which pull request.** A head `sync/<N>-core-vX.Y.Z` whose diff the helper
  `scripts/ci/sync_exemption.py`, taken from the base, finds exempt (ADR-0064: only files sync
  owns, the lock at the branch's tag, no downgrade, the blocks of `AGENTS.md` and
  `.gitattributes`). A sync pull request that also carries a product change is refused; the
  train names the helper's reason.
- **What still holds.** The head must be green (the train still waits for its checks and exits 2
  on a failure), and step 4 requires a `Core sync` check run from a `pull_request_target` run of
  the base's `core-sync.yml`: a base without that workflow refuses. `Core sync` proves that the
  changed files are core's at the tag. Before the merge the train runs the helper again on the
  head it merges.
- **Products before v0.3.3.** Their train predates the rule. The sync that brings it is merged
  once with the sync branch's own train, from a temporary worktree of the product's clone:
  that file is core's at the tag once `Core sync` is green. `docs/runbooks/product-sync.md`
  section 4 has the commands. After that merge, `develop` holds the rule.
- A sync that needs a product change in the same merge (a breaking core change, ADR-0074) is not
  exempt, so this rule does not cover it; the maintainer opens a core issue first.

This refines the "Merge train" row of ADR-0002 (a red `develop` stops the train, except for this
pull request) and extends the sync exemption of ADR-0064 to step 2 of the train.

### Consequences
- Good: a product with a `develop` made red by core recovers through the train, with green
  checks on the merged head.
- Good: no new trust: the helper and `Core sync` come from the base, as for the three checks
  ADR-0064 exempts.
- Bad: the train fetches the base and the head and runs Python for this case only; a clone
  that cannot fetch is refused.
- Bad: a product before v0.3.3 needs the one-off recovery once.

### Confirmation
- `scripts/tests/test_merge_pr_sync_red_base.sh` (CI `Shell scripts`): a pure sync pull request
  with a green head merges onto a red `develop`. A feature pull request, a sync with a product
  file, a red head, a missing `Core sync`, a base without `core-sync.yml`, a base without
  checks and a base without the helper are refused.
- `scripts/tests/test_process_rules.py` pins the train's bash copy of `SYNC_BRANCH` to
  `process_rules.SYNC_BRANCH`.

## Pros and Cons of the Options

### 1. An exempt sync pull request onto a red base
- Good: only core's files at the sync's tag, decided from the base.
- Good: every check of the head still has to pass.
- Bad: one more path in the train, with its own test.

### 2. Count on the base only the checks that pass on the head
- Good: no branch name or helper involved.
- Bad: any pull request whose head happens to be green where the base is red merges onto a red
  base, a product change included.
- Bad: a check missing on the head would silently drop the base's failure.

### 3. No change
- Good: nothing new in the train.
- Bad: every such case is a merge outside the train, which ADR-0002 and GR-GIT-004 forbid.

## More Information
- Refines ADR-0002 and ADR-0064.
- Issue #393; #382; AdamixD/ai-factory-report-service#11, commit `515a74c`; ADR-0021,
  ADR-0070, ADR-0074; GR-GIT-004, GR-GIT-005.
- Accepted by the maintainer on 2026-12-09, before the pull request of #393: "Akceptuję".
