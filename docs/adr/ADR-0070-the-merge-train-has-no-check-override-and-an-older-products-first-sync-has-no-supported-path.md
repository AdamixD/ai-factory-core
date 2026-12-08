---
status: accepted
date: 2026-12-08
decision-date: 2026-12-08
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0070 The merge train has no check override, and an older product's first sync has no supported path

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
- GR-GIT-005 (MUST): a pull request merges only with green checks on its head; no
  exception without a user

## Considered Options
1. `merge-pr.sh --override-check <name> --reason <text>`, allowed only on a first sync pull
   request and checked with `factory_sync.py --check`
2. The same, with the maintainer attesting the `--check` instead of the train running it
3. No override in the train and no merge with red checks: such a product has no supported
   sync path; should one appear, a core issue decides it first

## Decision Outcome
Chosen option: "3", because no product needs the override, and both an untested bypass flag
in the train and a hand merge with red checks break GR-GIT-005 for a case with no user (the
maintainer, feature grilling and review round 1 of #327, 2026-12-08).

- The merge train keeps refusing every failing check. It has no override, and no runbook
  prescribes a merge with red checks: the train stays the only merge path (ADR-0002).
- No product created before US-13 remains: formula-maker's first sync is merged (`7c07dbe`,
  by hand, before this decision), report-service run1 is archived, and `factory init` gives
  every new product the exemption helper and `core-sync.yml`. Should such a product appear,
  it has no supported sync path: the maintainer opens a core issue first, and a core change
  decides the path.
- The sync pull request body and `docs/runbooks/product-sync.md` section 4 say so.

This replaces only the bullet "First sync of an older product" of ADR-0064 and the
matching "Bad" consequence; the rest of ADR-0064 holds.

### Consequences
- Good: the train stays without a bypass; every train merge has green checks.
- Good: no code path without a user to maintain and test.
- Bad: should an older product appear, it cannot sync until a core change gives it a path.

### Confirmation
- `scripts/merge-pr.sh` has no option that accepts a failing check; its tests refuse a red
  head (`scripts/tests/test_merge_pr_*.sh`).
- `docs/runbooks/product-sync.md` section 4 and the sync pull request body name no override
  and no hand merge; they send such a product to a core issue (a test reads the body).

## Pros and Cons of the Options

### 1. A verified override in the train
- Good: the first sync goes through the train, with the reason recorded.
- Bad: a check-bypass path in the only merge path, for no current product.

### 2. An attested override in the train
- Good: simpler than option 1.
- Bad: the same bypass, with the verification left to the maintainer's word.

### 3. No override and no supported path
- Good: the train stays narrow and GR-GIT-005 has no exception.
- Bad: an older product, should one appear, waits for a core change.

## More Information
- Replaces, in part: ADR-0064's "First sync of an older product".
- Issue #298 (closed by this decision), #327 (T-28); PR AdamixD/ai-factory-formula-maker#57,
  commit `7c07dbe`; ADR-0002, ADR-0042, ADR-0064; GR-GIT-004, GR-GIT-005.
- Merged as `proposed` in #342 and accepted by the maintainer on 2026-12-08 (#346).
