---
status: accepted
date: 2026-12-11
decision-date: 2026-12-11
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0064, ADR-0110
---
# ADR-0112 A sync pull request is judged by the exemption helper of the release it syncs to

## Context and Problem Statement
ADR-0064 ("One decision, one script") has product CI put the merge base's copy of
`scripts/ci/sync_exemption.py` next to `Spec artefacts`, `Catalogue` and `Review record` (and `Review
summary`), so a pull request cannot change the rule for itself. The merge base is the release the product
is leaving. Core `v0.4.0` added `.github/skills/speckit-*/**` to the Spec Kit paths that sync owns (#463,
#479); `v0.3.5`'s helper does not know them. So the sync pull requests to `v0.4.0` of both pilot products on
`v0.3.5` – ai-factory-report-service #64 and ai-factory-formula-maker #106 – get `exempt=false` for the 10
Copilot Spec Kit files, while `v0.4.0`'s helper says `exempt=true` on the same diffs (204 and 209 files,
replayed 2026-12-11). The merge train has no override (ADR-0070), so both are stuck (Bug #640).

In the same pull requests the new managed `tracker-sync.yml` (ADR-0109, ADR-0110) checks out `develop` and
runs `scripts/tracker_sync.py`, which a `v0.3.x` `develop` lacks, so `Relay` fails until the sync merges.

The fix must reach products whose base helper core cannot change. GitHub runs a `pull_request` workflow from
the pull request's merge ref, so a sync pull request runs the synced release's `ci.yml` and `review.yml`, and
the base's `Core sync` (`pull_request_target`, ADR-0064) proves them equal to the tag's.

Which helper decides a sync pull request, and what does the relay do without the bot?

## Decision Drivers
- A pull request never changes the rule that judges it (ADR-0064, ADR-0042).
- A product on any older release must reach the current one through its own train (ADR-0070: no override).
- The rule for the files a release syncs is the release's own.
- No token or secret in the checks; the core repository is a constant (ADR-0046, ADR-0064).

## Considered Options
1. On a head `sync/<N>-core-vX.Y.Z`, core's helper at the tag `vX.Y.Z`, downloaded from public core; else
   the merge base's; a failed download falls back to the merge base's.
2. On a sync head, the head's helper; `Core sync` proves it equals the tag's.
3. An intermediate release `v0.3.6` whose helper knows the new paths, synced before `v0.4.x`.
4. Exempt when either the base's or the tag's helper exempts.

## Decision Outcome
Chosen option: "1", because the release's own rule judges the files that release syncs, the code that decides
is core's at a published tag and never the pull request's, and it heals every older product in one sync
(the maintainer, grilling of #640, 2026-12-11).

- **Which helper.** The four managed steps that place the helper (`Spec artefacts`, `Catalogue`, `Review
  record`, `Review summary`) take, on a head matching `^sync/[1-9][0-9]*-core-(v\d+\.\d+\.\d+)$` whose merge
  base has `.github/workflows/core-sync.yml`, the file `scripts/ci/sync_exemption.py` of
  `AdamixD/ai-factory-core` at that tag with one anonymous request to
  `raw.githubusercontent.com` (no token, `--retry 3`, 30 s). Any other head takes the merge base's copy, as
  before. When the download fails (a network error, or a tag without the helper), the step prints a
  `::warning` and the merge base's copy decides. None at either: nothing is exempt. Each step logs `Sync
  exemption helper: <ai-factory-core vX.Y.Z | the merge base | none (nothing is exempt)>`. The head's copy is
  never placed. The branch name reaches the shell only through `env`, and only its validated version enters
  the URL; the step reads no file of the head.
- **Why it is not weaker.** The tag's helper exempts only when the head's lock names the branch's tag, and
  every helper since `v0.2.0` refuses a lock older than the merge base's. A branch naming an older tag only
  gets an older helper that refuses; naming the base's tag gets the base's rule. The tag's helper is used
  only when the merge base has `core-sync.yml`, so the base's `Core sync` (`pull_request_target`) runs on
  the pull request and proves every file, the workflows included, equals the tag's, and the merge train
  requires that run (ADR-0064, #268 R4-1). A product made before US-13 has no `core-sync.yml` and no
  helper at the base: it takes no helper and nothing is exempt, as before (ADR-0070).
- **Relay.** The relay of `tracker-sync.yml` checks, before reading the tracker, that the checked-out commit
  has `scripts/tracker_sync.py`; without it the job prints a `::notice` and passes without dispatching (after
  a push and after a pull-request event alike). This refines ADR-0110; the overlay cannot be on without the
  bot, so nothing is lost.
- **Stale sync pull requests.** A sync pull request opened by an older release keeps that release's
  workflows and stays red; it is closed in favour of the newer release's sync
  (`docs/runbooks/product-sync.md`, section 4).
- **Not changed.** The helper's rule; `Core sync`; the train's red-base exemption (`sync_exemption_of` in
  `scripts/merge-pr.sh`, ADR-0077), which still runs the base's helper and matters only on a red `develop`.

This refines ADR-0064 (only where it says product CI puts the merge base's copy next to the checks) and
ADR-0110 (the relay); the rest of both holds.

### Consequences
- Good: a product on `v0.3.x` merges its sync to `v0.4.1` through its own train with no override, no hand
  merge and no intermediate release.
- Good: a future release that widens the paths sync owns no longer breaks the first sync of older products.
- Bad: the exempting checks of a sync pull request depend on GitHub's raw content host; when it is down they
  fall back to the base's helper and may fail until a rerun.
- Bad: the base's helper no longer decides a sync head; the guarantee "a pull request cannot change the rule"
  rests on core's tags being immutable (ADR-0060) as well as on `Core sync`.
- Bad: the merge train's red-base exemption still uses the base's helper (a follow-up).

### Confirmation
- `scripts/tests/test_core_sync_job.py` (`ExemptionHelperSource`): the block is byte-identical in the four
  steps, placed before the check; without `core-sync.yml` at the merge base it never downloads; it names only the constant core repository, no token or `${{ }}`, never
  copies the head's helper; run with a stub `curl` it places core's helper on a sync head, the merge base's on
  a failed download and on every other head, none without one.
- `scripts/tests/test_tracker_sync_workflow.py`: the relay without the bot passes with the notice and calls no
  `gh`.
- Replay of #640 on report-service #64 and formula-maker #106: the base's helper `exempt=false`, the block
  places `v0.4.0`'s, which says `exempt=true`; `Spec artefacts`, `Review record` and `Catalogue` skip.

## Pros and Cons of the Options

### 1. Core's helper at the branch's tag
- Good: the release's rule, core's code; one sync heals every older product.
- Bad: a network request per exempting step on a sync head; trust in tag immutability.

### 2. The head's helper, proven by `Core sync`
- Good: no network; simplest.
- Bad: the pull request's code decides its own exemption until `Core sync` reports, against ADR-0064.

### 3. An intermediate `v0.3.6`
- Good: no change to how the helper is chosen.
- Bad: two syncs per product, a release from outside `develop`, and every later path change repeats it;
  `Relay` still needs a `v0.4.x` fix.

### 4. Either helper
- Good: never stricter than today.
- Bad: a newer helper that narrows a path would be bypassed by the base's.

## More Information
- Bug #640, spec `specs/640-sync-from-older-core/`; ai-factory-report-service #64, ai-factory-formula-maker #106.
- Refines ADR-0064 and ADR-0110. Related: ADR-0042, ADR-0046, ADR-0060, ADR-0070, ADR-0077, ADR-0109, FR-07.
