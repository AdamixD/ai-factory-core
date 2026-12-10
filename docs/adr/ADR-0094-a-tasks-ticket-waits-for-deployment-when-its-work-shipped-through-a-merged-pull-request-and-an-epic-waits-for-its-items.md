---
status: accepted
date: 2026-12-10
decision-date: 2026-12-10
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0081
---
# ADR-0094 A Task's ticket waits for deployment when its work shipped through a merged pull request, and an Epic waits for its items

## Context and Problem Statement
ADR-0081 sets a ticket's state from the repository. Its "Done with code" waits for `main`: Ready
for Deployment while the last merged pull request of the issue is only on `develop`, Done once it
is an ancestor of `main`. Its "Done without code" makes a `T-` row in state `done` Done whatever
its issue, and an Epic Done as soon as its `E` row is `done` (spec 429 FR-006; `compute()` in
`scripts/tracker_sync.py`).

The dry-run of `tracker-sync` on core on 2026-12-10 showed the effect: the Tasks T-56, T-57, T-59
and T-65, merged into `develop` after v0.3.5 and not released, projected to Done, while the
Stories US-34…US-43 and the Bugs #485 and #486 of the same period projected to Ready for
Deployment. A Task often carries code (`feat/` and `chore/` branches take Task issues,
`process_rules.ALLOWED_TYPES`), and the bot is managed into products (`stacks/common/stack.yaml`):
there a Done Task tells the product owner that unreleased work is live. On a minor release,
`scripts/release.py prepare` sets the release Task's row and the epic's row `done` on `develop`
(ADR-0076), so the Epic is Done before its items reach `main`.

When is the ticket of a `T-` or `E` row in state `done` Done?

## Decision Drivers
- Done means the work is on `main`, for every type: one meaning for the product owner
- the release process and the roadmap's states stay as they are (ADR-0060, ADR-0076)
- deterministic from data the bot already reads: no diff, no file classification
- Done stays monotonic (ADR-0081)

## Considered Options
1. The criterion is a merged pull request, not the type: a `T-` row `done` whose issue has one
   follows "Done with code"; an `E` row `done` waits until none of its items waits for deployment
2. Like option 1, but a docs-only pull request counts as no code
3. Keep ADR-0081: every `T-` row `done` and every `E` row `done` is Done at once

## Decision Outcome
Chosen option: "1", because it gives Done one meaning (the work is on `main`) with the data the
bot already has, and the release Task and the Epic then reach Done with the release itself.
Decided by the maintainer on 2026-12-10 in the feature grilling of #491.

This replaces only the bullet "Done without code" of ADR-0081 for `T-` and `E` rows; its other
bullets (states, Done with code, resolutions, fixVersion, correction, fuse) stay in force.

- **A `T-` row in state `done`** whose issue has a merged pull request into `develop` or `main`
  (the pull requests of issue N as ADR-0081 defines them): Ready for Deployment while the last
  of them is only on `develop`; Done (resolution Done) with the fixVersion once it is an ancestor
  of `main`; Done at once before the first `v*` tag. The row stands in for the closed issue: the
  issue may still be open (the release Task's issue closes only after the tag, ADR-0076). Every
  merged pull request counts, a docs-only one included; the bot reads no diff.
- **A `T-` row in state `done` without a merged pull request**, and a row without an issue:
  Done without code, as before.
- **An `E` row in state `done`**: Done when none of its items (the rows below it in its table)
  is in Ready for Deployment; otherwise Ready for Deployment. An Epic whose items are all Done is
  Done, as before.
- Unchanged: a Story's and a Bug's rule, `dropped`, `not_planned`, `duplicate`, intake tickets.
- **Tickets already Done stay Done.** Done is monotonic (ADR-0081): a ticket the bot set Done
  under the old rule is not moved back; it gets its fixVersion with the next run that computes
  Done with a version.

### Consequences
- Good: a Task or an Epic is Done only when its work is on `main`; the release Task and the
  minor release's Epic reach Done with the release merge and carry the release's fixVersion.
- Good: no new data, no new Jira state: `bootstrap` already requires the 10 states for every
  issue type (ADR-0081), so products need no change (not breaking under ADR-0074).
- Bad: a docs-only Task or a planning Task waits for the release like code does.
- Bad: after a patch release after a hotfix (ADR-0085) the release Task's release-prep pull
  request stays on `develop`, so its ticket waits for the next release and gets that release's
  fixVersion (accepted by the maintainer: no exception).
- Bad: tickets set Done under the old rule before the update keep Done while their work is
  unreleased; the difference ends with the next release.

### Confirmation
- `scripts/tests/` for `compute()`: a `T-` row `done` with its last merged pull request only on
  `develop` → Ready for Deployment, on `main` → Done with the version, without one → Done, before
  the first tag → Done, with an open issue; an `E` row `done` with an item in Ready for
  Deployment → Ready for Deployment; a ticket registered Done stays Done.
- Review axis `spec` against spec 491.

## Pros and Cons of the Options

### 1. A merged pull request decides, the Epic waits
- Good: one meaning of Done; the release Task and the Epic follow the release.
- Good: no diff reading; the rule is the existing "Done with code".
- Bad: docs-only and planning work waits for the release.

### 2. Docs-only counts as no code
- Good: a documentation Task is Done at its merge.
- Bad: needs the pull request's files (another GitHub call per pull request) and a rule for
  what "docs-only" is in a product; core's documents reach products only with a release tag too.

### 3. Keep ADR-0081
- Good: no change.
- Bad: a Done Task tells the product owner that unreleased work is live; Stories and Tasks of
  one release disagree.

## More Information
- Refines ADR-0081 (replaces its "Done without code" for `T-` and `E` rows).
- Related: FR-49, ADR-0060, ADR-0065, ADR-0074, ADR-0076; spec 429 FR-006; roadmap E8 (T-72, #491).
