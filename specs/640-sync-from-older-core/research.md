# Research: #640

## D1 – Why a fix in `v0.4.1` reaches a product still on `v0.3.5`

- **Decision**: change only the managed workflow steps; rely on GitHub running a `pull_request` workflow from the
  pull request's merge ref.
- **Rationale**: report-service #64 and formula-maker #106 both change `.github/workflows/ci.yml`, `review.yml` and
  `tracker-sync.yml` (`gh pr diff --name-only`, 2026-12-11), so their sync pull requests to `v0.4.1` run `v0.4.1`'s
  steps. The base's `Core sync` (`pull_request_target`, the base's definition) proves every manifest key – those
  workflows included – equals the tag's, so the steps are core's code, not the pull request's.
- **Alternatives considered**: change the helper's data (the `v0.3.5` helper at the base cannot read new data); let
  `Core sync` decide the exemption (its definition is the base's `v0.3.5` one); an intermediate `v0.3.6` (rejected
  in grilling).

## D2 – Which helper on a sync head

- **Decision**: core's helper at the tag `vX.Y.Z` of the branch `sync/<N>-core-vX.Y.Z` when the merge base has
  `.github/workflows/core-sync.yml`; the merge base's elsewhere. Without `core-sync.yml` at the base (a product
  made before US-13) no `Core sync` would prove the head's files, so the tag's helper is not used (review R1-2).
- **Rationale**: the tag's helper is the rule of the release being synced, written and reviewed in core. It cannot
  be weaker than the base's for an exempt pull request: every helper since `v0.2.0` (checked on all tags
  `v0.2.0`–`v0.4.0`) refuses a lock older than the merge base's and a lock that names another tag than the branch,
  so naming an older tag in the branch only gets an older helper that refuses.
- **Alternatives considered**: the head's helper guarded by `Core sync` (rejected in grilling: the pull request
  would change the rule for itself); "exempt if either helper says so" (a newer helper that narrows a path would be
  bypassed by the base's).

## D3 – How to fetch it, and the tag's source

- **Decision**: `curl -fsSL --retry 3 --max-time 30` of
  `https://raw.githubusercontent.com/AdamixD/ai-factory-core/refs/tags/$version/scripts/ci/sync_exemption.py`, the
  version taken from `HEAD_REF` by the same regex as `SYNC_BRANCH`; the repository is a literal of the step.
- **Rationale**: one small anonymous request inside the existing `run:` block (no new step, no token, no checkout of
  core's whole tree); core is public (ADR-0046). The branch name reaches the shell through `env` only and is
  validated before use, so it cannot inject. Reading the version from the branch instead of the head's lock means
  the step parses no content of the head; the helper then compares the lock with the branch (ADR-0064), so the
  outcome equals the maintainer's "the lock's tag" choice. Checked: `refs/tags/v0.4.0/…` answers 200, a tag
  without the helper (`v0.1.0`) 404.
- **Alternatives considered**: `actions/checkout` of core with `sparse-checkout` (two extra steps in each of four
  jobs and an output to pass the tag); `git fetch` of the tag into a temporary repository (the whole tree, or a
  promisor setup for a partial clone).

## D4 – Failure of the download

- **Decision**: `::warning` naming the version, then the merge base's helper decides; the log line
  `Sync exemption helper: …` names the source (`ai-factory-core vX.Y.Z`, `the merge base`, or `none`).
- **Rationale**: fail closed – the fallback is today's behaviour, never a wider exemption; a rerun repeats the
  download. A non-existent tag or a tag before the helper (404) ends the same way.

## D5 – Relay without the bot

- **Decision**: in the relay's dispatch step, before reading the tracker:
  `[ -f scripts/tracker_sync.py ]` or `::notice` "… has no scripts/tracker_sync.py yet …; nothing is dispatched"
  and exit 0. The same for a push and a pull-request event.
- **Rationale**: the overlay cannot be on without the bot, so nothing is lost; the check is general (any pull
  request before the sync merges, any push), not tied to a branch name (ADR-0042).
- **Alternatives considered**: skip the relay on a sync head (rejected in grilling).

## D6 – Out of scope, noted

- `scripts/merge-pr.sh` `sync_exemption_of` (the red-base exemption, ADR-0077) still runs the base's helper; it
  matters only on a red `develop`. Bug #635 owns the script; a follow-up can apply D2 there.
- The open `v0.4.0` sync pull requests keep `v0.4.0`'s steps and stay red: close them; `Product sync` of `v0.4.1`
  opens new ones (runbook section 4).
