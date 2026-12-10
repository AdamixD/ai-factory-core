# Implementation Plan: The dashboard in products (#541)

**Branch**: `feat/541-dashboard-in-products` | **Date**: 2026-12-10 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/541-dashboard-in-products/spec.md`

## Summary

Each core release attaches the dashboard's static bundle as one deterministic archive
`ai-factory-dashboard-vX.Y.Z.tar.gz`, built by `scripts/release.py publish` from a clean worktree of
the commit it tags and checked by ADR-0060's digest check before the tag. Product sync adds the
archive's files to what core produces for the product (`Expected.files` under `.factory/dashboard/`),
so the existing manifest, conflict, removal and `--check` rules cover them unchanged; the lock gains
`assets.dashboard {name, sha256}`. Sync verifies the archive against GitHub's digest before writing;
`--check` downloads the archive of the lock's tag again (fail closed) so a `sync/` pull request
cannot change the bundle together with its manifest and lock. `factory init` installs it through the
same code; `scripts/factory_dashboard.py` becomes a managed file and serves `.factory/dashboard` in
products.

## Technical Context

**Language/Version**: Python 3.12 (standard library) for `scripts/release.py`,
`scripts/dashboard_bundle.py` and `scripts/factory_dashboard.py`; the generator under `uv` with its
pinned PyYAML; Node 26 only at release time (the dashboard build that exists today).

**Primary Dependencies**: `tarfile`, `gzip`, `hashlib`, `urllib.request` (stdlib); `gh` (already
required by release and sync); `npm` for the dashboard build at release.

**Storage**: files – the release asset, `.factory/dashboard/`, `.factory/manifest.json`,
`.factory/factory.lock`.

**Testing**: `unittest` – `scripts/tests/test_release.py` (fake `gh`, `node`, `npm` on `PATH`),
`scripts/tests/test_dashboard_bundle.py` (new), `generator/tests/test_product_sync.py` (fake `gh`,
an injected download function), `generator/tests/test_init.py`; the CI Init smoke unchanged
(an untagged core installs no bundle).

**Target Platform**: the maintainer's machine (release), GitHub Actions `ubuntu-latest` (Product
sync, product CI `Core sync`), developers' machines (products).

**Project Type**: CLI tools and generator of a process framework.

**Performance Goals**: the release build adds about one to two minutes (`npm ci` + build); a sync or
a `--check` downloads one archive of ≈ 0.6 MB.

**Constraints**: nothing written before the archive is verified; extraction refuses links, absolute
paths, `..`, duplicates, case collisions and archives over 64 MB unpacked; no network call in
`--unreleased` and for an untagged core; the bundle and the contract script come from one tag.

**Scale/Scope**: one asset per release; two products today (formula-maker, report-service).

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- I (spec-driven, built with itself): full path, spec 541, issue #541, roadmap US-17 – pass.
- II (`docs/` living state): `docs/tech.md` (release, product sync, dashboard sections),
  `docs/runbooks/release.md`, `docs/runbooks/product-sync.md`, `docs/structure.md` (the new
  sync-owned directory), `docs/GLOSSARY.md` and roadmap row US-17 change in the same pull request –
  pass.
- III (stable IDs): no new FR, NFR, ADR or roadmap ID; FR-33 and FR-34 unchanged – pass.
- IV (no fork of Spec Kit): nothing under `.specify/` except the ignored `feature.json` – pass.
- V (one source, two agents): no policy, skill or agent source changes; `factory sync --check`
  stays green – pass.
- VI (guardrails are checks): the digest checks, the extraction refusals and `--check`'s download
  are code with tests, including the tampered-bundle case – pass.
- VII (decisions recorded): ADR-0062 and ADR-0060 decide the distribution; the spec's
  Clarifications hold the grilling and the clarify answer – pass.
- VIII (English, attributed, reviewable): artefacts in English; commits with `Co-Authored-By` –
  pass.

Post-design re-check: unchanged (see research R1–R9; no violation).

## Project Structure

### Documentation (this feature)

```text
specs/541-dashboard-in-products/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── dashboard-archive.md      # the archive format, the pack and read rules
│   └── factory-lock-assets.md    # the lock's assets entry and the sync/check behaviour
├── checklists/requirements.md
└── tasks.md                      # /speckit-tasks
```

### Source Code (repository root)

```text
scripts/
├── dashboard_bundle.py           # NEW, stdlib: asset_name(tag), pack(dist, out, mtime), read(bytes) -> {path: bytes}
├── release.py                    # publish: build_dashboard() in a temporary worktree, the archive first in the asset list
├── factory_dashboard.py          # only the --app default: dashboard/dist, else .factory/dashboard
└── tests/
    ├── test_dashboard_bundle.py  # NEW: determinism, refusals
    └── test_release.py           # fake node/npm; the asset first; no Node / failed build refuse before the draft

generator/
├── factory/
│   └── product.py                # Bundle, dashboard(): fetch + verify; Expected.files += bundle; lock assets; check
│                                 # download; stray files; report line; record() for init (init.py unchanged)
└── tests/
    └── test_product_sync.py      # install, conflict, removal, extra file, none-in-tag, digest mismatch, tampered
                                  # bundle + manifest + lock, init from a tag (with and without a refused bundle),
                                  # https_fetch, the managed script in a product

stacks/common/
├── stack.yaml                    # managed: scripts/factory_dashboard.py (one line)
└── gitattributes-block           # /.factory/dashboard/** linguist-generated=true

docs/tech.md, docs/runbooks/release.md, docs/runbooks/product-sync.md, docs/structure.md,
docs/GLOSSARY.md, docs/roadmap.md (row US-17)
```

**Structure Decision**: the archive rules live in one standard-library module,
`scripts/dashboard_bundle.py`, used by `release.py` (a sibling import) and by
`generator/factory/product.py` (loaded by path from the core checkout it runs from, without
importing the `factory` package's `__init__`, which another story owns). Sync treats the bundle as
more files core produces, not as a new mechanism.

## Complexity Tracking

No constitution violation; nothing to justify.
