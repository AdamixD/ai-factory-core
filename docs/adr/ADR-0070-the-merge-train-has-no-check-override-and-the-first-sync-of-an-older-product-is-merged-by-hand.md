---
status: proposed
date: 2026-12-08
decision-date:
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0070 The merge train has no check override, and the first sync of an older product is merged by hand

## Context and Problem Statement
ADR-0064 ("First sync of an older product") says that a product created before US-13 has
no exemption helper and no `Core sync` at the merge base. So `Spec artefacts`, `Review
record` and `Catalogue` may fail once on its first sync pull request, and the maintainer
overrides those checks once. The merge train (`scripts/merge-pr.sh`, ADR-0002) has no such
override: it exits 2 on any failing check. The first sync of formula-maker
(AdamixD/ai-factory-formula-maker#57) was therefore squash-merged by hand outside the train,
with the maintainer's approval (`7c07dbe`, 2026-12-07). #298 asks for an override flag in the
train.

`factory init` copies the helper (`scripts/ci/sync_exemption.py`) and `core-sync.yml` into
every new product (`stacks/common/stack.yaml`). Formula-maker's first sync is done.
Report-service run1 is archived, and the next products are created by init from `v0.3.0`.
No product is left that the override would serve.

Should the train learn to override a failing check?

## Decision Drivers
- the train is the only path into `develop` and `main` (ADR-0002, GR-GIT-004, GR-GIT-005); a
  bypass flag in it is a risk every merge carries
- no remaining product needs the path
- a hand merge, if it is ever needed again, leaves the same record as a train merge

## Considered Options
1. `merge-pr.sh --override-check <name> --reason <text>`, allowed only on a first sync pull
   request and checked with `factory_sync.py --check`
2. The same, with the maintainer attesting the `--check` instead of the train running it
3. No override in the train: should such a product appear, the maintainer merges its first
   sync pull request by hand, with the train's subject and body

## Decision Outcome
Chosen option: "3", because no product needs the override and an untested bypass flag in the
train is risk without a user (the maintainer, feature grilling of #327, 2026-12-08).

- The merge train keeps refusing every failing check. It has no override.
- Should a product created before US-13 need its first sync, the maintainer checks locally
  that `uv run <core>/generator/factory_sync.py --root <core> --product <product> --check`
  passes on the sync branch. Then he merges the pull request by hand, as a squash at its head,
  with the subject `<title> (#<pr>)` and the body from `scripts/squash_body.py`, as the train
  writes them. The body names the failing checks and the reason (formula-maker#57,
  `7c07dbe`). Agents never do this merge.
- The sync pull request body and `docs/runbooks/product-sync.md` section 4 say so.

This replaces only the bullet "First sync of an older product" of ADR-0064 and the
matching "Bad" consequence; the rest of ADR-0064 holds.

### Consequences
- Good: the train stays without a bypass; every train merge has green checks.
- Good: no code path without a user to maintain and test.
- Bad: should an older product appear, its first sync is merged outside the train, and its
  record depends on the maintainer following the runbook.

### Confirmation
- `scripts/merge-pr.sh` has no option that accepts a failing check; its tests refuse a red
  head (`scripts/tests/test_merge_pr_*.sh`).
- `docs/runbooks/product-sync.md` section 4 and the sync pull request body describe the hand
  merge, not an override in the train.

## Pros and Cons of the Options

### 1. A verified override in the train
- Good: the first sync goes through the train, with the reason recorded.
- Bad: a check-bypass path in the only merge path, for no current product.

### 2. An attested override in the train
- Good: simpler than option 1.
- Bad: the same bypass, with the verification left to the maintainer's word.

### 3. No override; a hand merge with the train's record
- Good: the train stays narrow.
- Bad: a merge outside the train if the case ever returns.

## More Information
- Replaces, in part: ADR-0064's "First sync of an older product".
- Issue #298 (closed by this decision), #327 (T-28); PR AdamixD/ai-factory-formula-maker#57,
  commit `7c07dbe`; ADR-0002, ADR-0042, ADR-0064; GR-GIT-004, GR-GIT-005.
