# Feature Specification: Product sync from core tags

**Feature Branch**: `feat/199-sync-pr`

**Created**: 2026-12-06

**Status**: Draft

**Input**: Issue #199 (type User Story, US-13 of core's roadmap, epic E3 #183). Product-mode
`factory sync` run from a core checkout at a release tag: managed files, the UI catalogue
and its lock, generated agent files and indexes, the generated `AGENTS.md` block, the Spec
Kit layers, `.factory/manifest.json` and `.factory/factory.lock`, local edits reported as
conflicts, the Release guard, the branch `sync/<N>-core-vX.Y.Z` and its pull request opened or
updated with `gh`; the product CI check by regeneration and the `sync/` exemption
(ADR-0064, proposed). Implements ADR-0005, ADR-0013, ADR-0020 (the deferred manifest and
`AGENTS.md` part), ADR-0021 (command, source revision, protection), ADR-0042 (the promised
exemption) and the sync guard of ADR-0060. The core workflow on a tag with the GitHub App
(the trigger of ADR-0021) is US-25 (#266); FR-07 becomes implemented only after US-25.

## Clarifications

### Session 2026-12-06 (maintainer, feature grilling of #199)

- Q: Split? → A: US-13 = product-mode `factory sync` run from a core checkout at a tag
  (managed files, UI catalogue + `ui.lock`, generated agent files and indexes, the generated
  `AGENTS.md` block, Spec Kit layers, `.factory/manifest.json`, `.factory/factory.lock`,
  local-edit conflicts, the Release guard, branch `sync/core-vX.Y.Z` and the pull request
  opened or updated with `gh`), the product CI check and the `sync/` exemption. New US-25
  (#266) = the core workflow on a tag (+ `workflow_dispatch`) with a GitHub App installation
  token over a product list kept in core, and the App registration runbook (the owner
  registers the App; ADR-0021 F3.6 confirmation). A personal account can register a GitHub
  App.
- Q: Product CI check? → A: regeneration: product CI reads the tag from
  `.factory/factory.lock`, checks out public core (ADR-0046) at that tag and runs
  `factory sync --check` against the product; differences, a forged manifest or a lock not
  naming that tag fail.
- Q: Spec Kit in sync? → A: yes, the same installer as init (core's `speckit.lock` pin,
  extensions, presets, bundles), from the local core checkout. The check reinstalls Spec Kit
  at the pin into a temporary directory and compares (like core's `check_speckit_drift.py`);
  `.specify/memory/constitution.md` and `.specify/templates/overrides/` are product-owned
  and never touched.
- Q: Exemption (ADR-0042 requires its own ADR)? → A: ADR-0064 proposed: a pull request from
  `sync/core-vX.Y.Z` whose diff is limited to manifest files, the manifest, `factory.lock`
  and Spec Kit-installed files and that passes the regeneration check skips `Spec
  artefacts`, `Review record` and `Catalogue` (and `Commit messages` accepts the sync commit
  title). Any other change on a `sync/` head is checked like `feat/`. (The `Commit messages`
  part was withdrawn on 2026-12-06: see the next session, NFR-07.)
- Q: Product without a manifest? → A: adoption: the first sync overwrites every managed file
  with the tag's version and lists them as adopted in the pull request body; init writes the
  manifest and `factory.lock` from now on.
- Q: Locally changed managed file (hash ≠ manifest)? → A: not overwritten; listed as a
  conflict in the pull request body; the check stays red until resolved (take core's
  version, or request the change in core). A managed file dropped by core and unchanged
  locally is removed; changed locally → conflict. `.factory/local/` is never touched
  (ADR-0013).
- Q: Release guard? → A: only an annotated tag `vX.Y.Z` reachable from `origin/main` with a
  published GitHub Release; a draft or a missing Release stops with a message naming it
  (ADR-0060). Core CI tries `develop` on a fixture product with an explicit unreleased mode
  that cannot open a pull request (ADR-0021).
- Q: Formats and names (decided in the grilling, feature-scoped)? → A: `factory.lock` = JSON
  `{schema: 1, core: {repository, tag, commit}}`, minimal so US-03 and US-17 extend it; the
  manifest = `{schema: 1, core: {tag, commit}, files: {path: sha256}}`; the `AGENTS.md` block
  between `<!-- AI-FACTORY:BEGIN -->` and `<!-- AI-FACTORY:END -->` from a core source,
  inserted when absent, text outside it untouched; the branch `sync/core-vX.Y.Z` per ADR-0021
  (T-11 may rename it; noted in the pull request); the commit
  `chore: sync ai-factory-core vX.Y.Z` (now `chore: #<N> sync ai-factory-core vX.Y.Z`, next
  session); the pull request into `develop`, force-with-lease on
  an existing sync branch.
- Q: Out of scope? → A: US-25 (workflow, App, product list, runbook); US-17 (release assets in
  `factory.lock`); US-03 (add a stack); rendering `.factory/local/` skills (ADR-0013) – only
  left untouched here; CODEOWNERS (ADR-0021 option 10 rejected).
- Q: FR-07? → A: becomes implemented only after US-25 (a tag opens the pull requests); its
  status stays as the maintainer sets it.

### Session 2026-12-06 (maintainer, answers to the plan's open questions)

- Q: `Core sync` in a product without `.factory/factory.lock` or with `tag: null` (plan Q1)?
  → A: it passes with a notice "not synced yet" until the first sync.
- Q: The first sync of a product created before US-13, whose merge-base `Catalogue` check has
  no helper yet (plan Q2)? → A: a one-time maintainer override: that check fails once; the
  runbook and the pull request body name that one red check; products created by init after
  the release have the helper from the start. No head-side workaround.
- Q: NFR-07 – does the sync title get an exception (plan Q3)? → A: no exception. With `--pr`
  the command creates, or reuses when one with exactly that title exists, an issue in the
  product titled `Sync ai-factory-core vX.Y.Z` (type Task when the owner has issue types,
  else none) and commits `chore: #<N> sync ai-factory-core vX.Y.Z`; the pull request body says
  `Closes #<N>`. `Commit messages` needs no change, so the exemption covers only `Spec
  artefacts`, `Review record` and `Catalogue`. US-25's GitHub App therefore also needs
  `issues: write`.
- Q: Hand-edited Spec Kit files (plan Q4)? → A: replaced by the reinstall, not reported as
  conflicts; local template changes go through `.specify/templates/overrides/`, which sync
  never touches.
- Q: The branch name, since `Commit messages` (GR-GIT-003) rejects `sync/core-vX.Y.Z` (plan
  Q5)? → A: the branch is `sync/<N>-core-vX.Y.Z`, N = the product's sync issue; ADR-0064
  records that it refines ADR-0021's branch name (T-11 #203 will note it); `Commit messages`
  and GR-GIT-003 stay unchanged. The tag in the branch name must equal the lock's tag.

### Session 2026-12-06 (maintainer, re-answer after review rounds 1 and 2)

- Q: The first sync of a product created before US-13 (plan Q2, re-answered: `Core sync` now
  runs as at the base branch and the exempting checks use the merge base's helper)? → A: the
  merge base has neither the helper nor `Core sync`, so `Spec artefacts`, `Review record` and
  `Catalogue` may fail once; the maintainer runs the local `--check` and overrides those checks
  once (the runbook and the pull request body name them). This replaces the earlier answer
  (one overridden `Catalogue` check).
- Design after review round 1 (coordinator, within ADR-0064): `Core sync` is its own managed
  workflow `.github/workflows/core-sync.yml` on `pull_request_target` (and `push` to
  `develop`), so GitHub runs the base branch's definition; the core repository is the constant
  `AdamixD/ai-factory-core`, not the lock's `repository`; the head is read as data only.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The maintainer syncs a product from a core release (Priority: P1)

From a core checkout at a published release tag, the maintainer runs product-mode sync
against a product clone; the product gets core's managed files, catalogue, generated files,
`AGENTS.md` block and Spec Kit layers of that tag, the manifest and the lock, on a branch
`sync/<N>-core-vX.Y.Z` with one commit and a pull request into `develop`.

**Why this priority**: the one update channel of ADR-0005 and ADR-0021; US-25 only automates
this command.

**Independent Test**: `generator/tests/test_product_sync.py` on a fixture product (init
`--skip-speckit`, a local bare remote as `origin`, a fake `gh`) and a tagged throwaway core.

**Acceptance Scenarios**:

1. **Given** a core checkout at an annotated tag `v0.2.0` reachable from `origin/main` with a
   published Release and a product made by init, **When** sync runs with `--pr`, **Then** the
   product issue `Sync ai-factory-core v0.2.0` exists (created, or reused by its exact title),
   the branch `sync/<N>-core-v0.2.0` from `origin/develop` holds one commit
   `chore: #<N> sync ai-factory-core v0.2.0`, is pushed with force-with-lease, and a pull request
   into `develop` is created whose body says `Closes #<N>`, lists the changed, adopted and
   conflicting files and links the Release.
2. **Given** an open pull request from `sync/<N>-core-v0.2.0`, **When** sync runs again with
   `--pr` from the same tag, **Then** the branch is reset and pushed with
   force-with-lease and the issue and the pull request are reused, not duplicated.
3. **Given** a product already synced to `v0.2.0`, **When** sync runs again, **Then** the
   working tree has no difference.
4. **Given** a local skill in `.factory/local/skills/x/` and text outside the `AGENTS.md`
   block, **When** sync runs, **Then** neither changes.
5. **Given** the written files, **Then** `.factory/manifest.json` lists every file sync
   wrote outside the Spec Kit paths with its SHA-256, and `.factory/factory.lock` names the
   core repository, the tag and the tag's commit.

---

### User Story 2 - Local edits and dropped files become conflicts (Priority: P1)

A managed file the product changed by hand is never overwritten: it is listed as a
conflict, and the check stays red until the product takes core's version or core changes.

**Why this priority**: ADR-0013 – product work is never overwritten silently.

**Independent Test**: `generator/tests/test_product_sync.py` (conflict cases).

**Acceptance Scenarios**:

1. **Given** a synced product and a hand edit of `.github/workflows/ci.yml`, **When**
   `--check` runs, **Then** it fails and names the file; **When** sync runs, **Then** the file
   keeps the edit, the old manifest hash stays for it, and the report and the pull request
   body list it as a conflict.
2. **Given** a managed file that core's new tag no longer has, unchanged locally, **When**
   sync runs, **Then** it is removed and listed; changed locally, **Then** it stays and is a
   conflict.
3. **Given** a product without `.factory/manifest.json` (made before this change), **When**
   sync runs, **Then** every manifest file is written with the tag's version and listed as
   adopted, and no conflict is reported.
4. **Given** a hand edit inside the `AGENTS.md` block, **Then** it is a conflict like a
   managed file; a hand edit outside the block is not.

---

### User Story 3 - Sync only from a published release (Priority: P1)

Sync refuses any core revision other than an annotated release tag on `main` whose GitHub
Release is published; core's own CI tries `develop` on a fixture product in an explicit
unreleased mode that cannot open a pull request.

**Why this priority**: ADR-0021 (source revision) and ADR-0060 (a draft's assets cannot be
fetched).

**Independent Test**: `generator/tests/test_product_sync.py` (guard cases) with a fake `gh`.

**Acceptance Scenarios**:

1. **Given** a core checkout whose HEAD is not an annotated tag `vX.Y.Z` (a branch, a
   lightweight tag, another name), **When** sync runs, **Then** it stops and names the
   reason; nothing is written.
2. **Given** a tag not reachable from `origin/main`, **Then** it stops and names the tag.
3. **Given** a tag whose Release is a draft, **Then** it stops and names the unpublished
   Release; **Given** no Release, **Then** it stops and names the missing Release.
4. **Given** `--unreleased`, **Then** the guard is skipped, `factory.lock` records the commit
   with `tag: null`, and `--unreleased --pr` is refused as a usage error.

---

### User Story 4 - Product CI checks the sync by regeneration (Priority: P1)

Every product pull request into `develop` and every push to `develop` runs `Core sync`, its
own managed workflow `.github/workflows/core-sync.yml` on `pull_request_target`, so the base
branch's definition runs: it reads the tag of the head's `.factory/factory.lock` (as data),
checks out public core – the constant `AdamixD/ai-factory-core` – at that tag and runs
product-mode `--check`.

**Why this priority**: the protection of ADR-0021 (option 9) and the condition of the
exemption.

**Independent Test**: `generator/tests/test_product_sync.py` (check cases);
`scripts/tests/test_core_sync_job.py` (the workflow `stacks/common/managed/core-sync.yml`:
triggers, permissions, the head read as data, the constant core, the lock step).

**Acceptance Scenarios**:

1. **Given** a synced product, **When** `--check` runs from core at the lock's tag, **Then**
   it passes.
2. **Given** a manifest file that differs from the tag's version, a forged manifest (a hash
   that is not the regenerated file's) or a lock naming another tag than the core checkout's,
   **Then** `--check` fails and names each difference.
3. **Given** a Spec Kit file that differs from a reinstall at the pin, **Then** `--check`
   fails and names it; **Given** `--skip-speckit`, **Then** Spec Kit is not compared.

---

### User Story 5 - The sync pull request is exempt, and nothing else is (Priority: P1)

A pull request from `sync/<N>-core-vX.Y.Z` whose diff stays within the sync's files skips
`Spec artefacts`, `Review record` and `Catalogue`; `Commit messages` checks it like any other
pull request (its title and commit carry the sync issue); any other change on a `sync/` head
is checked like a `feat/` head (ADR-0064).

**Why this priority**: without it every sync pull request needs a spec and a review round;
with a looser rule a branch name would switch checks off (ADR-0042).

**Independent Test**: `scripts/tests/test_sync_exemption.py`, the updated
`test_check_spec_artifacts.sh`, `test_check_review_record.py`,
`test_check_catalogue_changes.py`.

**Acceptance Scenarios**:

1. **Given** head `sync/<N>-core-v0.2.0` whose diff from the merge base touches only files listed
   in the head's or the base's manifest, the manifest, the lock (naming `v0.2.0`) and Spec Kit
   paths, **Then** the helper reports exempt, and `Spec artefacts`, `Review record` and
   `Catalogue` pass as skipped with the reason, and `Commit messages` passes on
   `chore: #<N> sync ai-factory-core v0.2.0` unchanged.
2. **Given** the same head with one extra file (for example `src/app.py`), **Then** it is not
   exempt: the three checks run as on a `feat/` head.
3. **Given** a head `sync/core-v0.2.0` (no issue), `sync/57-x` or `sync/57-core-abc123`, **Then** it is not exempt (the
   ADR-0042 tests stay and keep failing like `feat/`).
4. **Given** a head `sync/<N>-core-v0.2.0` whose lock names another tag than `v0.2.0`, **Then**
   it is not exempt.

### Edge Cases

- A dirty product working tree or a missing `origin/develop`: `--pr` stops before it switches
  branches.
- An existing remote `sync/<N>-core-vX.Y.Z` changed by someone else since the last fetch: the push
  with force-with-lease fails and sync names it.
- `gh` not authenticated or failing: sync stops after the push and names the failed step; a
  rerun edits or creates the pull request.
- Conflicts do not stop the pull request: it is opened with the conflicts listed, and its
  `Core sync` check stays red until they are resolved.
- The profile migration of ADR-0047 (a top-level `ui:` line in `.factory/factory.yaml`) still
  runs; the profile is product-owned and not in the manifest, so such a pull request is not
  exempt.
- The first sync of a product created before US-13 (re-answered Q2): the merge base has
  neither the helper nor `Core sync`, so `Spec artefacts`, `Review record` and `Catalogue` may
  fail once; the maintainer runs the local `--check` and overrides those checks once, and the
  runbook and the pull request body name them. Products created by init after the release
  have the helper and the workflow.
- A pull request that removes a released `.factory/factory.lock` or nulls its tag: `Core sync`
  fails (the merge base's lock is released).
- A sync pull request whose tag is older than the merge base lock's: not exempt (no downgrade).
- A product without `factory.lock`, or with `tag: null`: `Core sync` passes with a notice
  "not synced yet" until the first sync.
- Spec Kit-installed files edited by hand are replaced by the reinstall (constitution IV);
  they are not conflicts. Local template changes go through `.specify/templates/overrides/`.
- An issue titled exactly `Sync ai-factory-core vX.Y.Z` already exists (open or closed): it is
  reused, never duplicated.
- `.factory/speckit.lock.json` is written by sync (core's pin, with the stack presets and
  bundles) and listed in the manifest.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `uv run generator/factory_sync.py --root <core> --product <dir>` MUST re-apply,
  from the core checkout, init's `managed:` files of the common layer and of the product's
  stacks (from `.factory/factory.yaml`), each stack's catalogue with
  `.factory/ui.lock.json` (core commit = the tag's), `.factory/speckit.lock.json`, the
  generated outputs of `build()` and the `AGENTS.md` block; never a `template/`, `glue/` or
  `sections/` file, the constitution, `.specify/templates/overrides/` or `.factory/local/`.
- **FR-002**: Sync MUST install Spec Kit at core's pin with the extensions, presets and
  bundles init uses, into a temporary directory with init's installer, and replace the
  product's Spec Kit paths with that install (constitution and overrides excluded);
  `--skip-speckit` skips it.
- **FR-003**: Sync MUST write `.factory/manifest.json`
  `{schema: 1, core: {tag, commit}, files: {path: sha256}}` and `.factory/factory.lock`
  `{schema: 1, core: {repository, tag, commit}}`; `factory init` MUST write both too.
- **FR-004**: A file whose on-disk SHA-256 differs from the old manifest's hash MUST NOT be
  overwritten or removed; it is reported as a conflict, keeps its old manifest hash and makes
  `--check` fail. Without an old manifest every file is adopted.
- **FR-005**: Product mode MUST refuse a core HEAD that is not an annotated tag `vX.Y.Z`
  reachable from `origin/main` with a published Release (`gh release view`), naming the
  reason; `--unreleased` MUST skip the guard, record `tag: null` and refuse `--pr`.
- **FR-006**: `--pr` MUST create, or reuse by its exact title, the product issue
  `Sync ai-factory-core vX.Y.Z` (type Task when the owner has issue types), create or reset
  `sync/<N>-core-vX.Y.Z` from `origin/develop`, commit `chore: #<N> sync ai-factory-core vX.Y.Z`,
  push with force-with-lease to the product's `origin`
  and create or edit the pull request into `develop` with a body that says `Closes #<N>` and
  lists changed, adopted, removed and conflicting files and the Release link.
- **FR-007**: `--check` in product mode MUST compare every manifest file, the manifest and the
  lock with a fresh regeneration (the lock naming the core checkout's tag) and the Spec Kit
  paths with a reinstall at the pin unless `--skip-speckit`, writing nothing.
- **FR-008**: Products MUST have a managed workflow `Core sync` (`.github/workflows/core-sync.yml`,
  `pull_request_target` into `develop` and `push` to `develop`, `contents: read`, no secret)
  that reads the tag of the head's `.factory/factory.lock` as data, checks out the constant
  core repository `AdamixD/ai-factory-core` at that tag and runs product-mode `--check` without
  executing anything of the head; without a lock or with `tag: null` it passes with a notice
  "not synced yet", unless the merge base has a released lock.
- **FR-009**: A standard-library helper `scripts/ci/sync_exemption.py`, managed into products,
  MUST decide whether a pull request is an exempt sync pull request (ADR-0064), and `Spec
  artefacts`, `Review record` and `Catalogue` MUST use it as US5 says; the
  ADR-0042 tests MUST be kept and extended.
- **FR-010**: ADR-0064 (proposed), `docs/architecture.md`, `docs/tech.md`,
  `docs/structure.md`, the runbook `docs/runbooks/product-sync.md` (the local run is the
  recovery path, the one-time override of `Spec artefacts`, `Review record` and `Catalogue` with
  a local `--check` on a first sync, the `issues: write` need of
  US-25's App), the template `AGENTS.md` and `AGENTS.md` MUST describe product sync; FR-07 keeps its
  status.

### Key Entities

- **Manifest** (`.factory/manifest.json`): the files sync owns in a product outside the Spec
  Kit paths, with the SHA-256 of their content (for `AGENTS.md`, of the block); the base of
  conflict detection.
- **Core lock** (`.factory/factory.lock`): which core repository, tag and commit the product
  is synced to; `Core sync` reads its tag (the repository is a constant of the workflow).
- **Spec Kit paths**: `.specify/**` except `.specify/memory/constitution.md` and
  `.specify/templates/overrides/**`, and `.claude/skills/speckit-*/**`.
- **Sync report**: changed, adopted, removed and conflicting files; printed and used as the
  pull request body.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: the acceptance of US-13 passes in `generator/tests/test_product_sync.py`: a
  pull request on `sync/<N>-core-vX.Y.Z`, an empty diff on a repeated sync, an untouched local
  skill, a hand edit failing `--check` and becoming a conflict, a draft or missing Release
  stopping with its name (ADR-0013, ADR-0021 Confirmation).
- **SC-002**: `scripts/tests` cover the exemption: exempt sync pull request skipped by the
  three checks; one extra file makes it checked like `feat/`.
- **SC-003**: every check of `AGENTS.md` passes, including the init and template smokes.
- **SC-004**: the first real sync of a pilot product from `v0.2.0` (T-12) follows
  `docs/runbooks/product-sync.md` (checked there, not in this pull request).

## Assumptions

- Core is public (ADR-0046): product CI checks it out without a token.
- The pinned `gh` (2.103) reports `isDraft` in `gh release view --json`.
- Products made before this change have no manifest and no lock; their first sync is an
  adoption with a one-time override of the exempting checks and a local `--check`
  (re-answered Q2).
- The workflow that runs sync on every tag, the product list and the GitHub App are US-25
  (#266); this story runs locally and in tests.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| Maintainer | feature grilling of #199 and answers to the plan's Q1–Q5, 2026-12-06 | every clarification |
| #199, #266 | issues (US-13, US-25), roadmap rows in `docs/roadmap.md` | scope and the split |
| ADR-0005, ADR-0013, ADR-0020, ADR-0021 | `docs/adr/` | sync channel, layers, manifest, `AGENTS.md` block, source revision, protection |
| ADR-0042, ADR-0019, ADR-0031 | `docs/adr/` | the exemption the sync must bring and the rules it refines |
| ADR-0046, ADR-0060 | `docs/adr/` | public core; the Release guard |
| FR-07, FR-20, FR-23, NFR-07 | `docs/requirements/requirements.md` | the requirements touched |
| `generator/factory/__init__.py`, `generator/factory/init.py`, `generator/factory_sync.py` | `develop` at 4b2e77b | the sync and init code this extends |
| `scripts/ci/check_speckit_drift.py` | `develop` at 4b2e77b | the reinstall-and-compare approach |
| `scripts/ci/check_spec_artifacts.py`, `check_review_record.py`, `check_catalogue_changes.py`, `check_commits.py`, `stacks/common/managed/ci.yml`, `stacks/react/managed/ci.yml` | `develop` at 4b2e77b | the checks the exemption changes |
| GitHub CLI `gh release view` | https://cli.github.com/manual/gh_release_view (2.103, checked 2026-12-06) | the draft check |
