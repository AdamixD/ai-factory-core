---
status: accepted
date: 2026-12-02
decision-date: 2026-12-02
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0002, ADR-0019, ADR-0031
---
# ADR-0042 No `sync/` exemption before product sync, and one bootstrap push

## Context and Problem Statement
The PoC-readiness review of core (issue #96) found two rules that fail a new
product before the formula-maker pilot starts:

- **`sync/` exemption.** ADR-0019 (Enforcement, Confirmation) skips `Spec artefacts`
  for sync pull requests, and ADR-0031 skips `Catalogue` for a `sync/` head. The
  checks, and `Review record` after them, recognise a sync pull request only by its
  branch name, and the branch script offers the type `sync` to anyone. Product sync
  (F2.3, ADR-0021) does not exist yet, so no real sync pull request exists: today the
  exemption only lets a branch name switch off the full path and the catalogue
  protection (FR-20, FR-23).
- **First push.** `factory init` enables the `pre-push` hook, which refuses every
  push to `develop` and `main` (ADR-0002), and GR-GIT-004 requires that changes reach
  them only through a merged pull request. A new repository has no base for a pull
  request, so every bootstrap breaks the rule, by hand and without a record.

## Decision Drivers
- A branch name alone must not turn a check off (constitution VI).
- The first session of a pilot must not end in infrastructure or in an unrecorded
  bypass.
- `main` and `develop` stay protected after the first push.

## Considered Options
1. No `sync/` exemption until F2.3; one recorded bootstrap push that creates `develop`
   and `main`.
2. Keep the exemption; only stop the branch script from creating `sync/` branches.
3. Exempt `sync/` heads now only for a diff limited to managed files.
4. Bootstrap with a one-time `git -c core.hooksPath=/dev/null push`.

## Decision Outcome
Chosen option: 1, by the maintainer on 2026-12-02 (issue #96).

- **No `sync/` exemption until product sync.** `Spec artefacts`, `Review record` and
  `Catalogue` check a `sync/` head like any other head into `develop`; the core
  extension's branch script no longer offers the type `sync`. F2.3 brings an
  exemption back only for a pull request that product sync opens and whose diff is
  limited to managed files, and records it in its own ADR. The exemption of release
  pull requests (`develop → main`) does not change. This refines the Enforcement and
  Confirmation of ADR-0019 and the `Catalogue` rule of ADR-0031.
- **Bootstrap push.** The only direct change to `develop` and `main` is their
  creation: the `pre-push` hook lets a push create either branch on a remote that
  does not have it yet, and still refuses every update and deletion. The product
  runbook `docs/runbooks/bootstrap.md` (common template) orders the steps: the
  GitHub repository, a bootstrap issue, the first commit with that issue's number,
  `main` from the same commit, one push of both branches, the default branch
  `develop`. GR-GIT-004 names this exception. This refines ADR-0002.

### Consequences
- Good: no branch name exempts a pull request from the full path or the catalogue
  protection; the bootstrap is one documented step with a commit that follows
  GR-GIT-001.
- Bad: until F2.3 a hand-made sync of managed files takes the full path, with a
  spec; there is no such pull request today.
- Bad: a remote branch `develop` or `main` that someone deleted on GitHub can be
  recreated by a push; deletion through the hook is still refused, and the merge
  train refuses a base whose last CI run failed.

### Confirmation
- Tests of the three checks: a `sync/` head is checked and fails like a `feat/`
  head; the branch script refuses `--type sync`.
- `scripts/tests/test_pre_push.sh`: creating `develop` and `main` on an empty remote
  passes; every later push to them is refused.
- `generator/tests/test_init.py`: `factory init` writes `docs/runbooks/bootstrap.md`
  and names it in its final message; `scripts/tests/test_factory_status.py`: the
  router reports step `bootstrap` until a product has a commit and the remote
  `origin`.

## Pros and Cons of the Options

### 1. No exemption until F2.3; one bootstrap push
- Good: the checks match today's reality; the exception is narrow and tested.
- Bad: F2.3 must design its exemption.

### 2. Only the branch script
- Good: smallest change; ADR-0019 and ADR-0031 unchanged.
- Bad: `git switch -c sync/x` still switches three checks off.

### 3. Managed-files exemption now
- Good: the final rule.
- Bad: products have no list of managed files until the manifest of product sync
  (ADR-0020); cost before the pilot.

### 4. One-time bypass of the hook
- Good: the hook stays unchanged.
- Bad: the procedure teaches bypassing the hook, and the exception to GR-GIT-004
  stays unrecorded.

## More Information
- Issue #96, spec `specs/096-poc-readiness-fixes/` (vault task F1.19, findings E-1,
  C-3 and E-2 of the PoC-readiness review F1.15).
- Refines ADR-0002, ADR-0019 and ADR-0031; does not supersede them.
- Related: ADR-0021 (product sync), GR-GIT-001, GR-GIT-004. FR-20 and FR-23 keep
  their wording: they require the checks to fail outside a `sync/` branch, which
  still holds; F2.3 states what a sync pull request may change.
- Accepted by the maintainer on 2026-12-02 ("Akceptuję ADR-0042") after the
  decision merged as `proposed` in #97 (issue #96); acceptance recorded in issue #99.
