---
status: accepted
date: 2026-12-09
decision-date: 2026-12-09
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0041, ADR-0044, ADR-0056, ADR-0060
---
# ADR-0076 The plan and the records stay in step with merged work through pull request checks, a consistency check and the release gate

## Context and Problem Statement
Core's plan (`docs/roadmap.md`, ADR-0044), its registers, its issues and its branches are kept by
hand. The coordinator's check of 2026-12-08 (develop `d74f41a`, after #365–#371) found drift that
no check caught while every CI check was green: nine roadmap rows not `done` though merged pull
requests had closed their issues; ADR-0073, ADR-0074 (with NFR-12 and CR-013) and ADR-0075 merged
and still `proposed`; FR rows left `accepted` after their items were done; epic E3 #183 open
after `v0.2.0`; no release Task for `v0.3.0`; an open issue (#295) without a row; review findings
left `open` without an issue; branches and worktrees of merged work; and a `fix/` branch pushed for
a Task issue, which CI caught only after the push and whose rename closed the pull request
(#366 → #367). Each was fixed by hand (T-40, #372). Issue #373 asks for checks and steps that
refuse or fix each class, in core and – as the maintainer decided – in products.

## Decision Drivers
- A pull request fails only for what it changed, never for drift it did not cause.
- GitHub is read where the answer is needed (the router, the release), and a GitHub failure never
  blocks a push or the router.
- One rule, one place: the roadmap check, the review record check and one consistency script are
  shared by CI, the router and the release (ADR-0065's principle).
- Nothing is deleted without a yes; no repository setting changes without the maintainer.
- Products get the same guard through managed files (ADR-0021, ADR-0064).

## Considered Options
1. Each pull request carries its own row and status (checked offline in CI); one consistency
   script compares the repository with GitHub for the router and the release gate; the release
   writes and closes its rows and issues; a pre-push hook checks a new branch; a clean-up command.
2. The merge train writes the `done` row before it merges, and CI compares everything with GitHub
   on every pull request.
3. A bot pull request after each merge moves the rows; checks only at the release.

## Decision Outcome
Chosen option: "1", decided by the maintainer on 2026-12-09 in the feature grilling of #373
(Q1–Q12) and its clarify (NFR in the gate):

1. **The pull request moves its row.** A pull request into `develop` whose description closes
   an issue that a roadmap row names (`Closes`, `Fixes` or `Resolves #<issue>`, GitHub's keywords,
   anywhere in the description: the branch's own issue, or another item's, as #381 closed #246
   with "fix #246's type") carries that row as `done`; `Refs #<issue>` marks partial work (a
   release prep, a hotfix into `main`). CI `Roadmap` fails it otherwise (rule 12 of
   `scripts/ci/check_roadmap.py`).
2. **Requirement statuses follow their items.** An `accepted` FR whose items are all `done` or
   `dropped`, one `done`, is `implemented`; CI `Roadmap` fails it otherwise (rule 13). A
   `proposed` FR waits for the maintainer.
3. **No finding stays open.** The last review round holds no `open` finding: a P3 is fixed,
   overridden (outside a narrow round) or deferred to the deferred-findings issue with the P2
   findings. This refines ADR-0041 and ADR-0056, which let a P3 stay open ("knowingly
   dropped"). CI `Review record` checks it.
4. **One consistency check.** `scripts/ci/check_consistency.py` lists drift with its fix: a row
   behind its closed issue; an ended row with an open issue; an open Task or User Story without a
   row (deferred-findings issues excepted, ADR-0054); a `proposed` ADR, FR, NFR or CR that no row
   that is not `done` or `dropped` cites (a decision for later work is **parked** by the row of
   that work and may stay `proposed` through any number of releases); a repository that does not
   delete merged head branches. It does not run on pull requests.
5. **The router's gate.** `scripts/factory_status.py` reports the gate `consistency`, blocking
   `stage` (the value `af-roadmap` honours), when the check finds drift; unknown (GitHub
   unavailable) blocks nothing.
6. **The release gate.** `scripts/release.py prepare` refuses, leaving no branch, while the check
   finds drift or cannot read GitHub, while the release issue is not open or has no row, and – on
   a minor release, which closes the current epic – while an item of Now other than the release
   is not `done`, `dropped` or `deferred`. Then it sets the release Task's row, and on a minor
   release the epic's, `done` in the changelog commit: the one write to the roadmap outside
   `af-roadmap` (refines ADR-0044). `publish` closes the release issue and, on a minor release,
   the epics' issues; the check tolerates those `done` rows with open issues until the tag exists
   (refines ADR-0060).
7. **The branch before its first push.** The managed pre-push hook runs the rule of CI
   `Issue type` on the first push of a work branch to a GitHub remote; without `gh` or an answer it
   warns and the push goes on.
8. **Clean-up.** The repository setting "Automatically delete head branches" removes the branch
   of a merged pull request (core has it; the product bootstrap turns it on; the check reports it
   off). `scripts/clean_merged.py` lists, and with the maintainer's yes (`af-merge`) deletes,
   remote branches of closed pull requests, local branches of ended pull requests at or behind
   their head, and their worktrees without changes.

### Consequences
- Good: each class of 2026-12-08 is refused by a check or reported by the gate, with its fix.
- Good: pull request CI stays offline and fails only for the pull request's own item, record and
  statuses.
- Good: a decision for later work may stay `proposed`; only a decision on merged work blocks.
- Bad: the router reads every issue of the repository on each run (a few paginated calls).
- Bad: the release gate needs GitHub; a release cannot be prepared offline.
- Bad: the change is breaking for products (ADR-0074, category 5): CI `Roadmap` and
  `Review record` get stricter, and the pre-push hook refuses a wrong branch type.

### Confirmation
- `scripts/tests/test_check_roadmap.py` (rules 12 and 13), `test_check_review_record.py` (no open
  P3), `test_check_consistency.py` (every kind, parking, the release window, no issue types),
  `test_factory_status.py` (the gate), `test_release.py` (the gate, the rows, the closes),
  `test_pre_push.sh` and `test_check_issue_type.py` (the hook), `test_clean_merged.py`.
- CI `Roadmap` passes the head branch and the description in core and in the managed `ci.yml`.
- Running the consistency check after a merge wave and after a release finds no drift that it
  does not report (#373 Acceptance).

## Pros and Cons of the Options

### 1. Pull request checks, a consistency check, the release gate, a hook and a clean-up
- Good: each guard sits where the drift starts; nothing writes to `develop` outside a pull request.
- Bad: five pieces to keep in step; the docs name each.

### 2. The merge train writes the row, CI compares with GitHub on every pull request
- Good: no author step for the row.
- Bad: a commit after green CI needs another CI round and no review sees it; every pull request
  depends on GitHub and fails for others' drift.

### 3. A bot pull request after each merge, checks only at the release
- Good: authors do nothing.
- Bad: one more pull request per item, a window in which `develop` is wrong, and drift grows
  through the whole stage as on 2026-12-08.

## More Information
- Related: FR-31, FR-32, FR-46, FR-47, FR-48, CR-014, ADR-0002, ADR-0021, ADR-0040, ADR-0043,
  ADR-0054, ADR-0059, ADR-0064, ADR-0065, ADR-0072, ADR-0074; spec `specs/373-consistency-guard/`.
- Merged as `proposed` in #398 and accepted by the maintainer on 2026-12-09 (#420).
