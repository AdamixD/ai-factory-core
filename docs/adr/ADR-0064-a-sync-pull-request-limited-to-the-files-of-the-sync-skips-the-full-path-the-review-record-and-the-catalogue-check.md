---
status: accepted
date: 2026-12-06
decision-date: 2026-12-07
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0019, ADR-0021, ADR-0031, ADR-0042
---
# ADR-0064 A sync pull request limited to the files of the sync skips the full path, the review record and the catalogue check

## Context and Problem Statement
Product sync (US-13, issue #199, ADR-0021) opens a pull request from
`sync/<N>-core-vX.Y.Z` into a product's `develop` with core's managed files, catalogue,
generated files, the `AGENTS.md` block and the Spec Kit layers of a release tag. Product
CI checks every pull request into `develop` with `Spec artefacts` (a new spec directory,
ADR-0019), `Review record` (a review round, ADR-0030), `Catalogue` (no change to the
catalogue, the tokens or their lock, ADR-0031) and `Commit messages` (an issue number in
every subject, NFR-07, GR-GIT-001). A sync pull request would fail the first three: it has
no spec, no review in the product, and it changes the catalogue by design. `Commit messages`
needs no exception: product sync opens an issue `Sync ai-factory-core vX.Y.Z` in the product
and commits `chore: #<N> sync ai-factory-core vX.Y.Z`.

ADR-0042 removed the old exemption by branch name and asked product sync to bring one back
in its own ADR, only for a pull request that sync opens and whose diff is limited to
managed files. Product sync now records those files in `.factory/manifest.json` and checks
them in product CI by regeneration (job `Core sync`: core checked out at the tag of
`.factory/factory.lock`, `factory sync --check`; ADR-0021 option 9).

Which sync pull requests skip which checks, and how is that decided?

## Decision Drivers
- A branch name alone must not turn a check off (constitution VI, ADR-0042).
- What a sync pull request changes was decided and reviewed in core; reviewing it again in
  every product adds no information.
- FR-20 and FR-23: a product never changes the catalogue, the tokens or the UX standard
  itself.
- The decision must be made by a script that products receive from core, with tests.

## Considered Options
1. Exempt a pull request whose head is `sync/<N>-core-vX.Y.Z`, whose diff is limited to the
   files of the manifest (at the head or the merge base), the manifest, `factory.lock` and
   the Spec Kit-installed paths, and whose lock names that version; the regeneration check
   `Core sync` stays required.
2. No exemption: every sync pull request takes the full path with a spec and a review.
3. Exempt every `sync/` head (the rule before ADR-0042).
4. Exempt pull requests opened by the sync GitHub App (US-25), by author.

## Decision Outcome
Chosen option: 1, proposed after the feature grilling of #199 on 2026-12-06.

- **Who is exempt.** A pull request into `develop` whose head matches
  `sync/<N>-core-v<X.Y.Z>`, whose `.factory/factory.lock` at the head names the same tag `v<X.Y.Z>` as the branch, and
  whose every changed path (`git diff --name-only --no-renames <merge base> <head>`) is one of:
  a key of `.factory/manifest.json` at the head, a key of the manifest at the merge base that
  the head deletes (a file core dropped), the manifest, the lock, or a Spec Kit path
  (`.specify/**` except `.specify/memory/constitution.md` and
  `.specify/templates/overrides/**`, and `.claude/skills/speckit-*/**`) other than the
  files `--check` does not compare (a path with a `.cache` component, the machine-local
  `.specify/init-options.json` and `.specify/feature.json`, the pin's
  `owned_files_excluded_from_drift`); the lock's tag is not older than the merge base lock's
  (a sync never downgrades core). `AGENTS.md`, whose manifest entry covers only the generated block, is exempt only
  when its text outside `<!-- AI-FACTORY:BEGIN -->` … `<!-- AI-FACTORY:END -->` equals the merge
  base's.
- **What it skips.** `Spec artefacts`, `Review record` and `Catalogue` pass as skipped and
  name this ADR; `Review summary` writes one line instead of a review table. `Commit
  messages` is not exempt (NFR-07 has no exception): the sync's issue gives the title and the
  commit their number.
- **What it does not skip.** Every other check, and `Core sync`, which proves that each of
  those files is exactly the tag's version (a forged manifest or a hand-edited file fails
  it). The exemption is safe only together with `Core sync`: the helper does not regenerate.
- **Everything else on a `sync/` head is checked like `feat/`.** One file outside the list,
  a lock naming another version, or another `sync/` name (`sync/core-v0.2.0`, `sync/57-x`) loses the exemption
  as a whole; the ADR-0042 tests stay.
- **One decision, one script.** `scripts/ci/sync_exemption.py` (standard library, managed
  into products) decides it; the three checks import it as a sibling, and product CI always
  puts the merge base's copy next to them, so a pull request cannot change the rule for
  itself. Without a helper at the merge base nothing is exempt.
- **`Core sync` runs as on the base branch.** It is its own managed workflow
  (`.github/workflows/core-sync.yml`) triggered by `pull_request_target` into `develop`
  (opened, synchronize, reopened) and `push` to `develop`, so GitHub runs the base branch's
  definition and a pull request cannot neuter it. The core repository is a constant of that
  workflow (`AdamixD/ai-factory-core`), never read from a lock; only the tag comes from the
  head's lock and must match `^v\d+\.\d+\.\d+$`. Without a lock or with `tag: null` the job
  passes with the notice "not synced yet", unless the merge base has a released lock, which a
  pull request cannot remove. Because the product's `ci.yml`, `review.yml`,
  `core-sync.yml` and `scripts/ci/*` are manifest keys, a sync pull request that weakens any of
  them fails `Core sync`.
  `pull_request_target` is safe here because the job executes no code of the head: it checks
  the head out by SHA with `persist-credentials: false` into a subdirectory and reads it as
  data (the lock with `python3 -I -c`; `uv run --no-project` runs core's script from outside the
  product, so no project, configuration or hook of the head is loaded), the token has only
  `contents: read`, and the workflow uses no secret. Residual risk: a defect in core's
  `factory_sync.py --check` that interprets product content as code would run with that
  read-only token; core keeps `--check` a pure comparison. A product made before this change
  gets the workflow with its first sync, whose pull request therefore has no base `Core sync`
  either.
- **Names.** The issue `Sync ai-factory-core vX.Y.Z` (created, or reused by its exact title,
  type Task when the owner has issue types), the commit and title
  `chore: #<N> sync ai-factory-core vX.Y.Z`, `Closes #<N>` in the body. The branch is
  `sync/<N>-core-vX.Y.Z`, N = the sync issue: this refines ADR-0021's `sync/core-vX.Y.Z`
  (which `Commit messages` would reject, GR-GIT-003; T-11 #203 notes it) and meets GR-GIT-003 as
  it is; `Commit messages` and GR-GIT-003 do not change.
- **First sync of an older product.** A product created before this change has no helper at
  the merge base and no `Core sync` there: `Spec artefacts`, `Review record` and `Catalogue`
  may fail once on its first sync pull request; the maintainer runs the local `--check` and
  overrides those checks once (spec Clarifications, Q2 re-answered 2026-12-06). The runbook
  and the pull request body name them. No head-side workaround. Products created by init after the
  release have the helper and the workflow from the start.

This refines ADR-0042 (it is the exemption ADR-0042 asked for), the branch name of ADR-0021, the Enforcement of ADR-0019
and the `Catalogue` rule of ADR-0031; it does not supersede them. The exemption of release
pull requests (`develop → main`) does not change.

### Consequences
- Good: a core release reaches a product as one pull request that is green without a spec,
  a review round or a catalogue override, and that cannot carry product changes.
- Good: the rule is decided by a tested script from core, not by the branch name.
- Bad: a sync pull request that also needs a product change (for example a code fix after a
  breaking change in core) loses the exemption; the fix goes into a separate `feat/` or
  `fix/` pull request after it.
- Bad: the exemption depends on `Core sync` being a required check; while branch protection
  is not enforced (ADR-0002), the merge train's rule that every check passes carries it. The
  train also refuses when the base has `core-sync.yml` and the head's `Core sync` check run is
  missing or not from a `pull_request_target` run of that file, or another check run of that
  name comes from another workflow or app (added with US-25, #266; #268 R4-1).
- Bad: a product created before this change fails its first sync pull request's exempting
  checks once (no helper at the merge base, no base `Core sync`); the maintainer overrides them.
- Bad: `pull_request_target` runs with the base repository's token; the job must keep checking
  out the head as data only (a test reads the workflow for it).
- Bad: every sync adds an issue to each product, and the sync GitHub App of US-25 needs
  `issues: write` besides `contents: write` and `pull_requests: write` (a requirement for
  US-25, beyond ADR-0021's list).

### Confirmation
- `scripts/tests/test_sync_exemption.py`: exempt for a diff within the manifest, the lock
  and Spec Kit paths; not exempt for one extra file, a lock naming another version, no
  manifest, `sync/core-v0.2.0`, `sync/57-x` or `sync/57-core-abc123`, a change of the
  constitution or of the machine-local Spec Kit files, `AGENTS.md` changed outside its block,
  a base-only manifest path kept and edited at the head.
- `scripts/tests/test_core_sync_job.py`: `Core sync` runs on `pull_request_target` and `push`,
  `contents: read`, no secret, the head checked out by SHA without credentials and never
  executed, the constant core repository, the tag validated and never echoed; the three
  exempting checks take the helper from the merge base only.
- The tests of `Spec artefacts`, `Review record` and `Catalogue`: the exempt pull request
  is skipped; the ADR-0042 case ("a `sync/` head
  is checked like `feat/`") still fails with one extra file.
- `generator/tests/test_product_sync.py`: `--check` fails a forged manifest and a hand edit.
- `scripts/tests/test_merge_pr_core_sync.sh`: the merge train merges with `Core sync` from the
  base's `pull_request_target` run and refuses a same-named job of a head-run workflow, another
  app's check run, or none.

## Pros and Cons of the Options

### 1. Exemption by branch, diff and lock, with `Core sync`
- Good: narrow; every exempted file is proven equal to core's tag.
- Bad: the helper and the checks change in every product.

### 2. No exemption
- Good: no new rule.
- Bad: a spec, a review round and a catalogue override for every core release in every
  product; the catalogue check would need an override for its own updates.

### 3. Every `sync/` head
- Good: simplest.
- Bad: a branch name switches checks off (rejected by ADR-0042).

### 4. By author (the App)
- Good: no diff analysis.
- Bad: the local run, which is the recovery path (ADR-0021), would not be exempt, and an
  author says nothing about what the diff contains.

## More Information
- Issue #199 (US-13), spec `specs/199-sync-pr/`; the core workflow and the App are US-25
  (#266).
- Refines ADR-0042, ADR-0019 and ADR-0031. Related: ADR-0013, ADR-0020, ADR-0021, ADR-0046,
  ADR-0060, FR-07, FR-20, FR-23, NFR-07, GR-GIT-001, GR-GIT-003.
