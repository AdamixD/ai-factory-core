---

description: "Tasks of the dashboard in products (#541)"
---

# Tasks: The dashboard in products

**Input**: Design documents from `/specs/541-dashboard-in-products/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/dashboard-archive.md,
contracts/factory-lock-assets.md, quickstart.md

**Tests**: requested by the spec (each story's Independent Test; the clarify answer asks for a test of
a tampered bundle + manifest + lock): `unittest` in `scripts/tests/` and `generator/tests/`.

**Organization**: tasks are grouped by the spec's user stories (US1–US4). The archive module is the
foundation of US1, US2 and US4; US3 is independent of it.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can run in parallel (different files, no dependencies)
- **[Story]**: the spec's user story (US1–US4)

---

## Phase 1: Setup

**Purpose**: confirm the baseline; nothing to install (standard library; Node 26 and `uv` exist).

- [X] T001 Confirm the baseline: run `python3 -m unittest discover -s scripts/tests -p 'test_release.py'` and the generator tests `generator/tests/test_product_sync.py` and `generator/tests/test_init.py`, and note they are green before any change

---

## Phase 2: Foundational (blocking prerequisites)

**Purpose**: the archive rules every story uses (contracts/dashboard-archive.md; data-model.md "Dashboard archive").

- [X] T002 Write `scripts/tests/test_dashboard_bundle.py`: `asset_name` (valid tag, refused non-`vX.Y.Z`); `pack` twice on the same files and `mtime` gives equal bytes and the returned SHA-256; `.vite/` left out; symbolic link, empty dist and missing `index.html` refused; `read` refuses a symlink member, a directory-only archive, an absolute path, `..`, `.`/empty components, a backslash, a duplicate, a case collision, too many members, too many bytes, non-gzip bytes and no `index.html` (archives crafted with `tarfile` in the test); the CLI `pack`/`read` exit codes 0/1/64
- [X] T003 Implement `scripts/dashboard_bundle.py` (standard library only): `asset_name(tag)` (data-model.md `Dashboard archive.name`), `sha256(data)`, `pack(dist, out, mtime)` per research R2 (USTAR, `GzipFile(mtime=0, filename="")`, sorted regular files, owner 0, mode 0644), `read(data)` per research R3 and data-model.md `Dashboard archive.members` (limits 2,000 members and 64 MB as module constants), and the CLI `pack --dist --out --mtime` / `read <file>`; make T002 pass

**Checkpoint**: the archive format is fixed and tested.

---

## Phase 3: User Story 1 – A release carries the dashboard bundle (Priority: P1) 🎯 MVP

**Goal**: `release.py publish` (normal and hotfix) builds, packs and attaches the archive first, covered by the digest check before the tag (spec FR-001–FR-003).

**Independent Test**: publish against the fake `gh`, `node` and `npm` in a throwaway repository: the draft holds the archive first with a matching digest; no Node 26 or a failed build refuses with no draft and no tag.

- [X] T004 [US1] Extend the fixtures of `scripts/tests/test_release.py`: a fake `node` (prints `$FAKE_NODE_VERSION`, default `v26.13.0`; absent when `FAKE_NO_NODE` is set) and a fake `npm` (logs its calls; `run build` writes `dist/index.html`, `dist/assets/app.js` and `dist/.vite/manifest.json` under its `--prefix`; fails when `FAKE_NPM_FAIL` is set) in the test's `bin`; the `Repo` fixture commits `dashboard/package.json`
- [X] T005 [US1] Add publish tests in `scripts/tests/test_release.py`: the Release's first asset is `ai-factory-dashboard-vX.Y.Z.tar.gz`, its digest equals the archive's SHA-256, `dashboard_bundle.read` of it has no `.vite/` member; `--asset extra.txt` comes after it; a `--asset` named like the archive is refused; `node` v25 or missing, a missing `dashboard/package.json` at the tagged commit and a failed `npm` each exit 1 (refused) with the cause and leave no draft, no local tag and no pushed tag; `npm` ran with `--prefix` inside a worktree of the tagged commit (not the working tree) and no worktree is left registered; the hotfix publish attaches the archive too
- [X] T006 [US1] Implement `build_dashboard(target, tag, tmp) -> Path` in `scripts/release.py` per research R1 (Node check, `git worktree add --detach`, `npm ci`, `npm run build`, `dashboard_bundle.pack` with the commit time, `git worktree remove --force` in `finally`), call it in `publish` before the yes, put the archive (named per data-model.md `Dashboard archive.name`) first in the asset list, log its SHA-256 and the commit, keep the temporary directory until the digest check is done; update the module docstring; make T005 and the existing publish tests pass

**Checkpoint**: a release carries a verified dashboard archive.

---

## Phase 4: User Story 2 – The sync pull request installs and pins the bundle (Priority: P1)

**Goal**: sync verifies, installs and records the bundle; `--check` proves it against the Release (spec FR-004–FR-008; contracts/factory-lock-assets.md).

**Independent Test**: in `generator/tests/test_product_sync.py`, a fixture Release with a known archive: sync installs `.factory/dashboard/`, the manifest and the lock entry; `--check` passes; a digest mismatch, an unsafe member or a failed download writes nothing; a bundle changed together with its manifest and lock fails `--check`.

- [X] T007 [US2] Extend the fake `gh` of `generator/tests/test_product_sync.py` to answer `api repos/<core>/releases/tags/<tag> --jq …` from an `assets` list in `releases.json` (name and digest), and add a test helper that builds an archive with `dashboard_bundle.pack` and an injected `fetch` that serves it by URL (404 → `None`, a flag → raise)
- [X] T008 [US2] Add sync tests in `generator/tests/test_product_sync.py`: install (files under `.factory/dashboard/` with the members' bytes, each in the manifest, lock `assets.dashboard` = data-model.md `Lock entry.name` and `Lock entry.sha256`); the report and the PR body line `Dashboard: <name> (sha256 …)`; a later release with a new archive replaces changed files and removes a dropped one; a locally edited bundle file is a conflict kept by sync; digest mismatch, empty digest, a failed `gh api` listing, failed download and an archive with `..` each refuse with exit 2 and leave the product unchanged
- [X] T009 [US2] Add `--check` tests in `generator/tests/test_product_sync.py`: passes on a synced product (the download happened, no `gh` call); a bundle file + its manifest hash + the lock's `sha256` changed together fails (lock "differs", file "differs"); a missing bundle file fails; a download error fails naming the URL and the cause; a 404 with a lock that has `assets` fails; a Release archive with a lock without `assets` fails (lock "differs"); `--unreleased` makes no request
- [X] T010 [US2] Implement in `generator/factory/product.py`: load `scripts/dashboard_bundle.py` by path from the core checkout this module runs from; `Fetch` type and `https_fetch(url)` (urllib, 60 s, 64 MB cap, `None` on 404); `Bundle(name, sha256, files)`; `ProductSync.dashboard(source, verify: bool)` per research R4 and R6 (`<core>` from `repository()` of the core checkout); add the bundle's files to the expected files as `Wanted(content, 0o644)` at data-model.md `Installed bundle.Path` in `apply` (before anything is written) and in `check`; `render_core_lock(source, bundle)` writes `assets` only with a bundle, with data-model.md `Lock entry.name` and `Lock entry.sha256`; `Report.dashboard` (data-model.md "Report additions") printed by `print_report` and written by `body`; a `fetch` parameter on `ProductSync` and `run`; update the module docstring (the lock shape, US-17); make T008 and T009 pass
- [X] T011 [US2] Add `/.factory/dashboard/** linguist-generated=true` with a comment line to `stacks/common/gitattributes-block` (research R9) and update the block's expected text wherever a generator test pins it

**Checkpoint**: a product syncs to a release with the bundle installed and pinned; tampering fails `Core sync`.

---

## Phase 5: User Story 3 – A developer runs the dashboard in a product without Node (Priority: P2)

**Goal**: `scripts/factory_dashboard.py` is managed into products and serves `.factory/dashboard` there (spec FR-011).

**Independent Test**: the script's default application directory is `.factory/dashboard` when only that exists; the managed list of the common layer contains the script.

- [X] T012 [P] [US3] In `scripts/factory_dashboard.py` change only the `--app` default (research R8: first existing of `dashboard/dist`, `.factory/dashboard`, else `dashboard/dist`) and the "no built application" message to name the core build and product sync; add a test in `scripts/tests/test_factory_dashboard.py` for the default choice and the message
- [X] T013 [P] [US3] Add `{from: scripts/factory_dashboard.py, to: scripts/factory_dashboard.py}` to the `managed:` list of `stacks/common/stack.yaml` (one line, sorted place next to `scripts/factory_status.py`) and run `uv run generator/factory_sync.py` so `.factory/file-classes.json` and other generated files follow; check that every module the script imports is already managed

**Checkpoint**: a synced product runs `python3 scripts/factory_dashboard.py` on its bundle.

---

## Phase 6: User Story 4 – A tag without the asset, and init (Priority: P3)

**Goal**: syncs from tags without the asset keep working; init from a release tag installs the bundle (spec FR-009, FR-010).

**Independent Test**: sync and init fixture products from a Release without the asset and from an untagged core; init from a Release with the asset.

- [X] T014 [US4] Add tests in `generator/tests/test_product_sync.py`: a Release without the asset installs nothing, writes no `assets`, prints `Dashboard: none in <tag>` (also in the PR body); a product with a bundle from an earlier sync synced to such a tag loses its unchanged bundle files and keeps an edited one as a conflict; `--unreleased` prints `Dashboard: none (unreleased)` and calls neither `gh api` nor `fetch`
- [X] T015 [US4] Add tests (done in `generator/tests/test_product_sync.py` class `Dashboard`, whose fixture has a tagged core and the fake `gh`; `generator/tests/test_init.py` keeps the untagged case, whose lock it already pins without `assets`): init from an untagged core makes no call and writes no `assets`; init from an annotated release tag whose fake Release holds the asset installs the bundle, its manifest entries and the lock entry, and `factory sync --check` with the same `fetch` passes on the result
- [X] T016 [US4] Implement in `generator/factory/product.py` `record(core, product, shell, fetch)` installing the bundle through `ProductSync.dashboard` when core's HEAD is at an annotated release tag on a GitHub origin (research R7); `generator/factory/init.py` needs no change: `record`'s defaults resolve the real `gh` and download at call time; make T014 and T015 pass

**Checkpoint**: every story works independently.

---

## Phase 7: Polish & cross-cutting concerns

- [X] T017 [P] Update `docs/tech.md`: the release section (the dashboard archive, built in a worktree, first in the asset list; the "empty until US-17" sentences), the product sync section (the bundle, the lock's `assets`, `--check`'s download, fail closed), the dashboard section ("Products receive a prebuilt bundle with US-17" → how they run it)
- [X] T018 [P] Update `docs/runbooks/release.md` (Assets: the dashboard archive and Node 26; the build step and its refusals) and `docs/runbooks/product-sync.md` (the bundle in the sync pull request, the conflict rule for it, `Dashboard: none in <tag>`, `Core sync` downloading the archive)
- [X] T019 [P] Update `docs/structure.md` (`.factory/dashboard/` in products, sync-owned; `scripts/dashboard_bundle.py`) and append "Dashboard bundle" to `docs/GLOSSARY.md`
- [X] T020 Set roadmap row US-17 in `docs/roadmap.md` to `done` with Issue `#541` and a Notes line (feature grilling and clarify 2026-12-10, spec 541; the product CI snapshot on Pages is a separate item)
- [ ] T021 Run the `Checks` block of `AGENTS.md` that this change touches: `check_doc_ids.py --base origin/develop`, `factory_sync.py --check`, `check_must_coverage.py --list`, `check_sources.py`, the scripts and generator test suites, the react init smoke, `check_spec_artifacts.py`; run quickstart.md scenario 1 with the real dashboard build

---

## Dependencies & execution order

- Phase 1 → Phase 2 (T002 → T003) → US1 (T004 → T005 → T006) and US2 (T007 → T008, T009 → T010 → T011); US2 needs only T003, not US1.
- US3 (T012, T013) depends on nothing above and can run any time.
- US4 (T014–T016) depends on US2's `ProductSync.dashboard` (T010).
- Polish after the stories; T020 last but one, T021 last.

## Parallel opportunities

- T012 and T013 (different files) in parallel with Phases 3–4.
- T017, T018 and T019 in parallel.
- US1 and US2 touch different files (`scripts/release.py` vs `generator/factory/product.py`) and can run in parallel after T003.

## Implementation strategy

MVP = Phase 2 + US1 (a release carries the archive), then US2 (products install it) – together the
delivery path ADR-0062 decided; US3 makes it usable, US4 keeps old tags and init working. One pull
request closes #541, so all phases land together.
