# Feature Specification: The dashboard in products (#541)

**Feature Branch**: `feat/541-dashboard-in-products`

**Created**: 2026-12-10

**Status**: Draft

**Input**: User Story #541, roadmap item US-17 of epic E7 (#379). Core's dashboard (FR-33, FR-34)
runs today only in core, where it is built with Node. ADR-0062 ("Distribution to products") ships it
to products as a static bundle attached to each core release, fetched by the product sync pull
request and pinned by its SHA-256 in `.factory/factory.lock`; ADR-0060 ("Release assets") gave the
release script an asset list with a digest check before the tag, empty until this item. A product
then runs `factory dashboard` without Node.

## Clarifications

### Session 2026-12-10 (feature grilling; the coordinator as the maintainer's proxy)

- Q: Where does the bundle live in a product? → A: committed: the sync pull request extracts it
  into `.factory/dashboard/`, a sync-owned directory whose every file is recorded in
  `.factory/manifest.json`, so a local edit is a conflict like an edit of a managed file. The
  product then runs the dashboard offline.
- Q: Who builds the bundle at release? → A: the release step itself (`release.py publish`, also
  `--hotfix`) builds it from a clean checkout of the commit it tags (Node 26 required; without it
  the step refuses and creates nothing), packs it and puts it first in the asset list; `--asset`
  stays for extra files. The maintainer cannot forget it or attach a bundle of another commit.
- Q: Which format and name? → A: one archive `ai-factory-dashboard-vX.Y.Z.tar.gz`, packed
  deterministically (sorted names, owner 0, modification time = the tagged commit's time, gzip
  time 0, regular files only, the build's internal `.vite/` directory left out); the product
  extracts it refusing links, absolute paths and `..`.
- Q: What does the lock record? → A: `factory.lock` stays `schema: 1` and gains
  `"assets": {"dashboard": {"name": "<archive name>", "sha256": "<hex>"}}`, absent when no bundle is
  installed. Sync checks the downloaded archive's SHA-256 against GitHub's digest of the asset
  before it writes anything. (How `--check` proves the bundle: see the clarify session below.)
- Q: What happens on a tag without the asset? → A: no bundle and no lock entry, not an error; the
  sync report and the sync pull request body say "dashboard: none in <tag>". A bundle installed by
  an earlier sync is removed like any path core no longer produces (a conflict when edited).
- Q: How does a product run it? → A: `scripts/factory_dashboard.py` becomes a managed file of the
  common layer; its application directory defaults to `dashboard/dist` when that exists (core),
  otherwise `.factory/dashboard` (products); without either it names the sync.
- Q: Is the product's CI snapshot on Pages part of this item? → A: no: a new item filed by the
  coordinator (a product copy of the dashboard workflow and the Pages setting).
- Q: Does `factory init` from a release tag install the bundle? → A: yes, through the same code as
  sync.
- Q: New ADR? → A: no: ADR-0062 and ADR-0060 decided the distribution; the details go to this spec,
  `docs/tech.md` and the runbooks.
- Q: Breaking (ADR-0074)? → A: no: a product green before the sync stays green without a change of
  its own – it gains a managed script, a sync-owned bundle and a lock key readers ignore.

### Session 2026-12-10 (clarify; the coordinator as the maintainer's proxy)

- Q: Should product CI's `factory sync --check` download the bundle to prove it came from the
  release? → A: yes, fail closed. When the lock has `assets.dashboard`, `--check` downloads the
  archive the lock names from core's Release of the lock's tag over plain HTTPS (core is public: no
  token, no API quota), requires its SHA-256 to equal the lock's, and compares every file under
  `.factory/dashboard/` with the archive's members (a missing, extra or different file fails); a
  failed download fails the check and names the cause. This overrides the grilling's "offline
  `--check`" for security: the exemption of a `sync/` pull request (ADR-0064) is safe only because
  `Core sync` regenerates every file sync owns from core, so a bundle checked only against its own
  manifest and lock could be changed together with them and pass unreviewed.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A release carries the dashboard bundle (Priority: P1)

The maintainer publishes a core release as today. The release step builds the dashboard from the
commit it tags, packs it into one archive, attaches it to the GitHub Release and checks that
GitHub's digest of the attached archive equals its own SHA-256 before it creates the tag.

**Why this priority**: every product gets its bundle from a release; without the asset nothing
else in this item can work.

**Independent Test**: run the publish step against a stubbed GitHub and a fixture core: the draft
Release receives the archive first in its asset list, the digest check covers it, and a missing
Node or a failed build stops the step before anything is created.

**Acceptance Scenarios**:

1. **Given** the release merge commit at the tip of `main` and Node 26, **When** the maintainer
   runs the publish step with the yes, **Then** the Release `vX.Y.Z` holds
   `ai-factory-dashboard-vX.Y.Z.tar.gz` built from that commit, its digest equals the local
   SHA-256, and the tag is created only after that check.
2. **Given** no Node 26 on the machine, **When** the publish step runs, **Then** it refuses before
   creating a draft or a tag and names what is missing.
3. **Given** the same commit built twice, **When** the archive is packed, **Then** both archives
   are byte-identical when the built files are identical (packing adds no time or owner of its own).
4. **Given** `--asset extra.txt`, **When** the step runs, **Then** the dashboard archive comes first
   and `extra.txt` is attached and checked as before.

---

### User Story 2 - The sync pull request installs and pins the bundle (Priority: P1)

A product is synced to a core release (the Product sync workflow or a local `factory sync`). Sync
downloads the release's dashboard archive, checks its SHA-256 against GitHub's digest, extracts it
into `.factory/dashboard/`, records its files in the manifest and its name and SHA-256 in
`factory.lock`, and the sync pull request carries the change. Product CI's `--check` passes on it
only when the installed files equal the archive downloaded from the Release the lock names.

**Why this priority**: this is the delivery path ADR-0062 decided; the product needs no Node.

**Independent Test**: sync a fixture product against a fixture core whose stubbed Release holds a
known archive: the bundle files, the manifest entries and the lock entry appear; `--check` passes;
a tampered archive or a digest mismatch writes nothing.

**Acceptance Scenarios**:

1. **Given** a Release with the asset, **When** sync runs, **Then** `.factory/dashboard/` holds
   exactly the archive's files, each in the manifest, and the lock has
   `assets.dashboard = {name, sha256}` equal to the archive's SHA-256 and GitHub's digest.
2. **Given** the downloaded archive's SHA-256 differs from GitHub's digest, **When** sync runs,
   **Then** it refuses, names the asset and both values, and writes nothing in the product.
3. **Given** an archive member that is a link, an absolute path or contains `..`, **When** sync
   extracts it, **Then** it refuses and writes nothing.
4. **Given** a product synced with a bundle, **When** product CI runs `factory sync --check`,
   **Then** it downloads the archive the lock names, finds its SHA-256 equal to the lock's and every
   installed file equal to its member, and passes; **Given** a bundle file edited locally,
   **Then** `--check` reports it as a conflict and a later sync keeps it as a conflict.
5. **Given** a `sync/` pull request that changes a bundle file, its manifest hash and the lock's
   SHA-256 together (a tampered bundle), **When** `--check` runs, **Then** it fails: the archive of
   the Release does not have the lock's SHA-256, or the file differs from its member.
6. **Given** the archive cannot be downloaded during `--check`, **Then** the check fails and names
   the cause; it never passes without the comparison.
7. **Given** a later release with a new bundle, **When** sync runs, **Then** the old bundle's files
   that the new one lacks are removed, the rest are replaced, and the lock names the new archive.

---

### User Story 3 - A developer runs the dashboard in a product without Node (Priority: P2)

In a synced product, `python3 scripts/factory_dashboard.py` serves the installed bundle with the
product's live `dashboard.json`.

**Why this priority**: it is what the product's developers see; it depends on stories 1 and 2.

**Independent Test**: in a fixture product with an installed bundle and no `dashboard/dist`, start
the local server: it serves the bundle's `index.html` and the product's `dashboard.json`.

**Acceptance Scenarios**:

1. **Given** a product with `.factory/dashboard/` and no `dashboard/dist`, **When** the developer
   runs `python3 scripts/factory_dashboard.py`, **Then** it serves `.factory/dashboard`.
2. **Given** core, **When** the same command runs, **Then** it still serves `dashboard/dist`.
3. **Given** neither directory, **When** the command runs, **Then** it exits 2 and names both the
   core build command and the product sync.
4. **Given** a product synced from a release, **Then** `scripts/factory_dashboard.py` is one of its
   managed files, and the scripts it imports are already managed.

---

### User Story 4 - A tag without the asset, and init (Priority: P3)

Syncs from a tag that has no dashboard asset (a release before the first one that ships it, the
v0.3.x line, `--unreleased` for fixture products) keep working; `factory init` from a release tag
installs the bundle like sync.

**Why this priority**: compatibility and the first-day experience of a new product.

**Independent Test**: sync and init a fixture product from a core whose stubbed Release has no
asset and from an untagged core: no bundle, no lock entry, a report line; then from one with the
asset: init installs it.

**Acceptance Scenarios**:

1. **Given** a Release without the asset, **When** sync runs, **Then** it installs no bundle,
   writes no lock entry, and the report and the pull request body say "dashboard: none in <tag>".
2. **Given** a product that has a bundle from an earlier sync and a tag without the asset,
   **When** sync runs, **Then** the unchanged bundle files are removed; an edited one is a
   conflict.
3. **Given** `--unreleased` or init from an untagged core, **Then** no download is attempted and
   no bundle is installed.
4. **Given** `factory init` from a release tag whose Release holds the asset, **When** init runs,
   **Then** the new product has the bundle, its manifest entries and the lock entry, and
   `factory sync --check` passes on it.

### Edge Cases

- The Release's asset list has the archive under another name than the tag's (renamed by hand):
  treated as no asset; the archive name is derived from the tag.
- The download fails (network, 404 on the asset after the listing, `gh` missing): sync refuses and
  names the cause; it never installs a partial bundle.
- The archive is empty, lacks `index.html`, or holds a member that is not a plain relative path
  (no top directory is written): refused as malformed.
- A product's `.factory/local/` or other product files are never touched by the bundle install.
- An archive member whose name differs only by case from another, or a duplicate member: refused.
- A product lock written by an older core (no `assets` key) is read as "no bundle installed".
- `--check` on a product whose lock names a bundle but whose manifest lacks the files: reported as
  "not regenerated" / "missing" like any other managed file.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The release publish step (normal and hotfix) MUST build the dashboard from a clean
  checkout of the commit it tags, pack it into `ai-factory-dashboard-vX.Y.Z.tar.gz` and attach it as
  the first asset, before the digest check that precedes the tag (ADR-0060).
- **FR-002**: The publish step MUST refuse, before creating a draft, a local tag or a push, when
  Node 26 is not available or the build fails, and name the cause.
- **FR-003**: Packing MUST be deterministic: sorted member names, owner and group 0, the tagged
  commit's time as every member's modification time, a gzip header without a time, regular files
  only, and the build's internal `.vite/` directory left out.
- **FR-004**: Product sync on a release tag MUST download the dashboard archive of that tag from
  core's GitHub Release and verify its SHA-256 against GitHub's digest of the asset before writing
  anything in the product; a mismatch or a failed download refuses the sync.
- **FR-005**: Extraction MUST refuse a member that is not a regular file or directory, an absolute
  path, a path with `..`, a duplicate or case-colliding name, and an empty archive.
- **FR-006**: Sync MUST install the bundle's files under `.factory/dashboard/`, record each in
  `.factory/manifest.json` and apply the existing conflict rule to them (a locally edited file is a
  conflict; a file of an earlier bundle that the new one lacks is removed when unchanged).
- **FR-007**: Sync MUST record `assets.dashboard = {name, sha256}` in `.factory/factory.lock` when a
  bundle is installed and omit the key otherwise; the lock stays `schema: 1`.
- **FR-008**: With a release tag, `factory sync --check` MUST download the tag's archive from core's
  Release over plain HTTPS (an answer 404 means no bundle is expected), require the lock's
  `assets.dashboard` to name it with its SHA-256 (or to be absent without an archive), and compare
  every file under `.factory/dashboard/` and its manifest entry with the archive's members
  (missing, extra or different fails); any other failed download MUST fail the check and name the
  cause. Without an archive, `.factory/dashboard/` MUST hold no file.
- **FR-009**: A tag without the asset, `--unreleased` and init from an untagged core MUST install no
  bundle, write no lock entry and say so in the report (and in the sync pull request body).
- **FR-010**: `factory init` from a release tag MUST install the bundle through the same code as
  sync.
- **FR-011**: `scripts/factory_dashboard.py` MUST be a managed file of the common layer, and its
  application directory MUST default to `dashboard/dist` when it exists, otherwise
  `.factory/dashboard`; without either it exits 2 naming both the build and the sync.
- **FR-012**: The release runbook, the product sync runbook and `docs/tech.md` MUST describe the
  asset, the lock entry and the product's local dashboard; the roadmap row US-17 becomes `done` in
  the pull request that closes #541.

### Key Entities

- **Dashboard archive**: one release asset per tag, `ai-factory-dashboard-vX.Y.Z.tar.gz`; its
  SHA-256 is its identity.
- **Lock entry**: `assets.dashboard` in `.factory/factory.lock` – the archive's name and SHA-256 the
  product's bundle came from.
- **Installed bundle**: the files under `.factory/dashboard/`, each with its hash in the manifest;
  owned by sync.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: After a sync to a release that ships the asset, a product runs its dashboard with no
  Node installed, in one command.
- **SC-002**: 100% of installed bundles have a lock SHA-256 equal to GitHub's digest of the asset
  they came from; a mismatch never reaches a product's working tree.
- **SC-003**: Product CI's sync check refuses 100% of bundles that differ from the archive of the
  Release the lock names, including a bundle changed together with its manifest and lock.
- **SC-004**: Syncs to tags without the asset (the v0.3.x line, fixtures) succeed as before, with
  one report line about the missing bundle.
- **SC-005**: Packing the same build twice gives byte-identical archives.

## Assumptions

- Core is public, so its release assets download without a token; a private product needs no new
  secret. The sync uses `gh`, which it already requires for the Release check; `--check` uses plain
  HTTPS, since product CI's `Core sync` job already reaches GitHub to check out core.
- The maintainer's machine has Node 26 at release time (the dashboard build already needs it).
- The bundle (≈ 1.7 MB of files, ≈ 0.6 MB compressed) is an acceptable addition to a product's
  history per release.
- The bundle and `scripts/factory_dashboard.py` come from the same tag, so the contract schema
  always matches; no extra version check is needed.
- Out of scope: the product's CI snapshot on Pages (a new item filed by the coordinator) and the
  aggregated AI Factory view (US-18).
- No new ADR, FR or NFR: ADR-0062 and ADR-0060 decided the distribution; FR-33 and FR-34 cover the
  dashboard.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #541 | issue body, 2026-12-10 | scope and acceptance of US-17 |
| US-17 | `docs/roadmap.md`, E7 (#379) | roadmap item |
| ADR-0062 | "Distribution to products" (accepted) | the bundle as a release asset, SHA-256 in the lock, no Node in products |
| ADR-0060 | "Release assets" (accepted) | the asset list and the digest check before the tag |
| ADR-0021 | accepted | product sync from core release tags |
| ADR-0064 | accepted | the sync pull request and its exemption |
| ADR-0074 | accepted | the change is not breaking |
| FR-33 | `docs/requirements/requirements.md` | the dashboard, live locally |
| FR-34 | `docs/requirements/requirements.md` | the knowledge graph in the bundle |
| Feature grilling | 2026-12-10, the coordinator as the maintainer's proxy | the ten decisions under Clarifications |
