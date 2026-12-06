# Implementation Plan: Release versioning

**Branch**: `feat/198-release-versioning` | **Date**: 2026-12-06 | **Spec**: [spec.md](spec.md)

## Summary

Add git-cliff 2.14.2 with `cliff.toml`, a standard-library release script with four steps
(prepare, pr-body, publish, notes), a release pull request template, the root `CHANGELOG.md`
with `[0.1.0]`, the lean path for the root `CHANGELOG.md` (NFR-10) and the documents that
describe the release path, as ADR-0060 decides.

## Technical Context

Python 3 standard library (like the other `scripts/`), git, `gh` 2.103 and `uv` (git-cliff
from PyPI, `uv tool run --from git-cliff==2.14.2 git-cliff`, the same as `uvx`). Tests:
`unittest` on throwaway repositories with a local bare remote and a fake `gh`; the version and
section tests run the real git-cliff. CI `Sources` runs `scripts/tests`, so it gets `setup-uv`
and a full checkout with the tags, and in CI these tests never skip.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path; this pull request amends principle I (MINOR 1.3.0, ADR-0060) |
| II. `docs/` living state | Pass – `docs/tech.md`, `docs/structure.md`, runbook, register, roadmap in this pull request |
| III. Stable IDs | Pass – NFR-08 → `deprecated (→ NFR-10)`, its citations outside `docs/` and `specs/` move |
| VI. Guardrails are checks | Pass – NFR-10 enforced by CI `Spec artefacts` |
| VII. Decisions recorded | Pass – ADR-0060 accepted; no new decision |
| VIII. English, attributed | Pass – the maintainer's Polish words quoted as data |

## Design

1. **`cliff.toml`** (root): `conventional_commits`, `filter_unconventional`,
   `protect_breaking_commits`, `tag_pattern = "^v[0-9]+\.[0-9]+\.[0-9]+$"`, oldest first.
   Two first-line preprocessors turn `feat: #12 add x (#34)` into `feat: add x (#12, #34)` and
   `fix: #12 add x` into `fix: add x (#12)`. Parsers: breaking → Changed (marked
   **Breaking:**), `feat` → Added, `perf`/`refactor` → Changed, `fix` → Fixed, the rest
   skipped. The body template renders only the section `## [X.Y.Z] - <date>` (no header, no
   footer); the script owns the file's header and link references. `[bump]`:
   `features_always_bump_minor = true`, `breaking_always_bump_major = false`. Checked in this
   session on throwaway repositories: fix → 0.1.1, `fix!` → 0.2.0, feat → 0.2.0, only `docs`
   → no bump.
2. **`scripts/release.py`** (standard library), the release tooling of ADR-0060:
   - `prepare --issue N [--version X.Y.Z] [--remote origin]`: refuses a dirty tree; fetches
     `main`, `develop` and tags; the last tag is the newest `v*` reachable from `<remote>/main`
     (`git describe --abbrev=0 --match 'v[0-9]*'`); the range is `<tag>..<remote>/develop`
     because the release merge commit is not on `develop`; computes the version with
     `git-cliff --bumped-version <range>`; no bump → next patch with a warning about an empty
     section. A requested version lower than computed, not `X.Y.Z`, or `>= 1.0.0` is refused.
     Refuses an existing tag, branch or section. Switches to
     `chore/<issue>-release-vX.Y.Z` from `<remote>/develop`, renders the section with
     `git-cliff <range> --tag vX.Y.Z`, inserts it above the newest section of `CHANGELOG.md`,
     adds the compare link, and commits `chore(release): #N vX.Y.Z`. No push.
   - `pr-body --issue N --version X.Y.Z [--ref <remote>/develop]`: prints
     `.github/PULL_REQUEST_TEMPLATE/release.md` with `{{issue}}`, `{{version}}`, `{{previous}}`
     and `{{notes}}` filled from `CHANGELOG.md` at the ref.
   - `publish --version X.Y.Z [--asset FILE]... [--yes] [--remote origin]`: the target is the
     tip of `<remote>/main` after a fetch and must be a merge commit with the subject
     `chore(release): #N vX.Y.Z (#PR)`; notes = the section of `CHANGELOG.md` at that commit.
     Refuses an existing local or remote tag or an existing Release. Without `--yes` it asks on
     a terminal and refuses without one (like `merge-pr.sh`). Missing asset files stop it
     before anything is created. Then: `gh release create vX.Y.Z --draft --target <sha>
     --title vX.Y.Z --notes-file <notes> <assets>`; the digests from the REST API
     (`releases/<id>/assets`, `digest = sha256:<hex>`) must equal the local SHA-256 and the
     asset names must be exactly the listed ones; `git tag -a --cleanup=verbatim` (git strips
     `#` lines by default) with `vX.Y.Z`, a blank line and the notes; `git push <remote>
     refs/tags/vX.Y.Z`; `gh release edit vX.Y.Z --draft=false --verify-tag`. A failure before
     the push deletes the draft (`gh api -X DELETE releases/<id>`) and the local tag; a failed
     publication keeps both and names `docs/runbooks/release.md`.
   - `notes --version X.Y.Z [--yes]`: sets the notes of the existing Release from the section
     on `<remote>/main` (`gh release edit --notes-file`); the tag is not touched (v0.1.0).
   - Exit codes: 0 done, 1 refused (nothing created), 2 step failed after cleanup, 3 publish
     failed (tag and draft kept), 64 usage.
3. **`.github/PULL_REQUEST_TEMPLATE/release.md`**: `Closes #<issue>`-free (the release issue
   closes with the tag), the notes and a checklist: base `main`, head `develop`, title
   `chore(release): #<issue> vX.Y.Z`, prep pull request merged, `CHANGELOG.md` section on
   `develop`, merge with `af-merge --release`, then the one yes for tag and Release.
4. **`scripts/ci/check_spec_artifacts.py`**: `LEAN_FILES = ("CHANGELOG.md",)` next to
   `LEAN_PREFIX`; `classify` skips them, the summary says "docs/ and the root CHANGELOG.md".
   `scripts/factory_status.py` uses `classify`, its lean step text follows.
   `scripts/tests/test_check_spec_artifacts.sh`: three cases (only `CHANGELOG.md`;
   `CHANGELOG.md` and code; `stacks/x/CHANGELOG.md`).
5. **Requirements**: NFR-08 `deprecated (→ NFR-10)`, NFR-10 and FR-32 `implemented`; FR-32
   "leave no new tag and no Release" → "create no tag and no Release" (R4-6); CR-006 Origin
   names ADR-0060 accepted (R4-1). Citations of NFR-08 outside `docs/` and `specs/` move to
   NFR-10: `AGENTS.md`, `scripts/ci/check_spec_artifacts.py`, `scripts/ci/check_review_record.py`,
   `scripts/tests/test_check_spec_artifacts.sh`, `skills/af-pr`, `skills/af-triage` (skill and
   `references/defect-spec.md`), `skills/af-factory/references/paths.md` (then
   `factory_sync`), and the two in `.github/workflows/ci.yml` after T-08 (#226) merged.
6. **Constitution** principle I: "only `docs/` or the root `CHANGELOG.md`"; 1.2.0 → 1.3.0,
   Last Amended 2026-12-06, Sync Impact Report (product constitution template unchanged: a
   product's lean path is its own).
7. **`CHANGELOG.md`**: Keep a Changelog header, `## [0.1.0] - 2026-12-05` rendered by
   git-cliff from the root commit to `v0.1.0`, link `[0.1.0]: …/releases/tag/v0.1.0`.
8. **Documents**: `docs/tech.md` (git-cliff pin with the PyPI wheel and tag commit, a section
   "Release versioning (FR-32, ADR-0060)", R4-2, lean path NFR-10), `docs/runbooks/release.md`
   (prep, release pull request, the yes, publishing a draft by hand, v0.1.0 notes),
   `docs/structure.md` (root files, script, template), `AGENTS.md` (lean path, release-prep
   branch, NFR-10), `skills/af-merge` (release: after the merge ask once, then
   `scripts/release.py publish`), `scripts/merge-pr.sh` (after a release merge, the last line
   names the next step).
9. **Roadmap**: T-19 done, US-12 in progress; US-12 names NFR-10 and the deprecation (R4-3);
   US-13 carries the stop on a draft Release (R4-4).
10. **Tests** `scripts/tests/test_release.py` (ADR-0060 Confirmation): 0.x versions (fix,
    breaking, feat, docs only, requested higher/lower/1.0.0), prepare writes one commit with
    only `CHANGELOG.md`, no tag without the yes, existing tag (local, remote) and Release
    refused, annotated tag, identical notes, assets with digests, empty list, missing file,
    mismatch (draft deleted, no tag, rerun from the start), failed push cleans up, failed
    publish keeps the tag, pr-body, notes. The git-cliff cases skip only without `uv`.
