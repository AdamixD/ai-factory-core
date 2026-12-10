# Research: The dashboard in products (#541)

All grilling and clarify decisions are in the spec's Clarifications; this file records the
technical choices behind the plan. No `NEEDS CLARIFICATION` remains.

## R1 – Where the release builds the bundle

- **Decision**: `publish` adds a detached `git worktree` of the commit it tags in a temporary
  directory, runs `npm --prefix <wt>/dashboard ci` and `npm --prefix <wt>/dashboard run build`,
  packs `<wt>/dashboard/dist`, and removes the worktree in `finally`. It runs before the yes, so the
  confirmation shows the archive's SHA-256. Node is checked first: `node --version` must be `v26.*`
  (the `engines` range of `dashboard/package.json`); a missing Node, a missing
  `dashboard/package.json` at the commit or a failed command refuses (exit 1, `REFUSED`) before any draft, tag
  or push.
- **Rationale**: the maintainer's working tree may be dirty or on another branch; a worktree at the
  exact commit makes the bundle the tagged code. `npm ci` uses the committed lock file.
- **Alternatives**: building in the current checkout (wrong commit possible); a CI artefact
  downloaded by `publish` (expires, adds a dependency on a run) – rejected in the grilling (Q2).

## R2 – Deterministic packing

- **Decision**: `tarfile` in USTAR format into a `gzip.GzipFile(mtime=0, filename="")`; members are
  the regular files under `dist/` except `.vite/`, relative POSIX paths without a top directory,
  sorted, `uid=gid=0`, `uname=gname=""`, `mode=0o644`, `mtime` = the tagged commit's committer time
  (`git log -1 --format=%ct`); no directory members. A name that USTAR cannot hold is an error.
- **Rationale**: identical files give a byte-identical archive (SC-005); USTAR adds no PAX headers
  with times; files only keeps the reader's rules simple.
- **Alternatives**: zip (timestamps per entry with 2-second resolution and local-time semantics) –
  rejected (Q3).

## R3 – Reading the archive safely

- **Decision**: `dashboard_bundle.read(data)` opens the bytes in memory and returns
  `{path: bytes}`; it refuses (ValueError naming the member) a member that is not a regular file, an
  absolute path, a path with an empty, `.` or `..` component or a backslash, a duplicate, two names
  equal ignoring case, more than 2,000 members or 64 MB unpacked, and an archive without
  `index.html`. Nothing is extracted by `tarfile`; sync writes the bytes itself under
  `.factory/dashboard/`.
- **Rationale**: no path ever leaves the target directory; a case collision would break on macOS
  and Windows checkouts; the caps stop a decompression bomb.
- **Alternatives**: `tarfile.extractall(filter="data")` – safe for paths but writes before sync's
  conflict rule runs, and does not catch case collisions.

## R4 – How sync gets and verifies the archive

- **Decision**: name = `asset_name(tag)`; digest from `gh api repos/<core>/releases/tags/<tag>
  --jq '.assets[] | [.name, (.digest // "")] | @tsv'` (the call `release.py` already makes for the
  draft); bytes from `https://github.com/<core>/releases/download/<tag>/<name>` through an
  injectable `fetch(url) -> bytes | None` (`urllib.request`, 60 s timeout, 64 MB cap, `None` on 404,
  an exception otherwise). `<core>` is the `owner/name` of the core checkout's origin, never the
  product's lock. No asset of that name in the Release → no bundle. A listed asset whose digest is
  empty, a download that fails or bytes whose SHA-256 differs from the digest refuse the sync
  before anything is written.
- **Rationale**: `gh` is authenticated in the Product sync workflow (the App token reads public core)
  and locally; the download URL of a public Release needs no token and no API quota.
- **Alternatives**: `gh release download` (writes files, needs a temp dir; same trust) – the plain
  download keeps one mechanism for sync and `--check`.

## R5 – How the bundle joins sync's existing rules

- **Decision**: `ProductSync` adds the archive's files to `Expected.files` as
  `Wanted(content, 0o644)` under `.factory/dashboard/<path>`. The manifest, the conflict rule, the
  removal of a path core no longer produces, `--check`'s per-file comparison and the sync exemption
  (every changed path is a manifest key) then apply unchanged. `render_core_lock(source, bundle)`
  adds `assets.dashboard` when there is a bundle.
- **Rationale**: no second ownership mechanism; tested paths reused.
- **Alternatives**: a separate "bundle" ownership with its own hash list – duplicates the conflict
  rule.

## R6 – `--check` (clarify answer A)

- **Decision**: with a release tag, `--check` fetches `asset_name(tag)` from core's Release of the
  tag (the same `fetch`, no `gh`): 404 → no bundle expected; bytes → read and add to the expected
  files, and the expected lock carries their SHA-256. The lock is byte-compared with that expected
  lock (as today), so a lock whose `assets` differ from the Release's archive is "differs"; every
  bundle file is compared with its member ("differs", "missing", "not regenerated", "conflict" as
  for any file). A download error fails the check: `[FAIL] … cannot download <url>: <cause>`.
  `--unreleased` makes no request and expects no bundle.
- **Rationale**: the sync exemption trusts `Core sync` to regenerate every file sync owns; the
  release archive is the only source of truth for the bundle. Without the GitHub digest call,
  product CI needs no token and no quota; equality with the downloaded bytes is enough, since the
  bytes come from core's Release.
- **Alternatives**: offline check (grilling Q4) – overridden by clarify for security.

## R7 – Init

- **Decision**: `record(core, product, shell, fetch)` builds the source as today; when core's HEAD
  is at an annotated release tag and origin is on GitHub, it gets the bundle through the same
  function as sync (digest by `gh`, bytes by `fetch`) and writes it before the manifest and the lock.
  An untagged core (CI Init smoke, tests) makes no call. `init.py` passes nothing new: `record`'s
  defaults are the real `gh` and `fetch`.
- **Rationale**: a new product sees its dashboard on day one (Q8).

## R8 – Running the dashboard in a product

- **Decision**: `APP` in `scripts/factory_dashboard.py` becomes the first existing of
  `<repo>/dashboard/dist` and `<repo>/.factory/dashboard` (`<repo>` = the script's parent's
  parent), else `dashboard/dist`; the "no built application" message names both the core build and
  product sync. `stacks/common/stack.yaml` adds the managed line; everything the script imports is
  already managed.
- **Rationale**: one script for core and products (Q6).

## R9 – Review view of the sync pull request

- **Decision**: the `.gitattributes` block gains `/.factory/dashboard/** linguist-generated=true`,
  so GitHub collapses the minified files in the sync pull request; the PR body and the report name
  the bundle (`Dashboard: ai-factory-dashboard-vX.Y.Z.tar.gz, sha256 …` or
  `Dashboard: none in vX.Y.Z`).
- **Rationale**: a reviewer reads the report, not minified JavaScript; the content is proven by
  `Core sync`.

## Breaking change (ADR-0074)

Not breaking: products gain a managed file, sync-owned files and a lock key; no `factory.yaml` key,
no stricter check of a product's own files; `Core sync` stays green on a product synced by this
core. The description carries `Not breaking: …`.
