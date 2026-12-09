# Implementation Plan: Document IDs on merged specs

**Branch**: `fix/388-doc-ids-merged-specs` | **Date**: 2026-12-09 | **Spec**: [spec.md](spec.md)

## Summary

`check_specs()` of `scripts/ci/check_doc_ids.py` (#354) judges the Sources IDs of every
`specs/*/spec.md`. A product whose merged spec cites a core ID the product lacks
(`ADR-0037 (ai-factory-core)`) fails every pull request, and the spec is immutable. The check now
takes `--base`: it judges only the specs new or changed against the merge base, and it reads
`<ID> (ai-factory-core)` as another repository's ID. Core CI and the managed product CI pass the
base.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (`scripts/`, `stacks/`, `.github/`) |
| II. `docs/` living state | Pass – `docs/tech.md`, the register's note; a Bug has no roadmap row |
| III. Stable IDs | Pass – no new ID |
| VI. `MUST` rules have checks | Pass – the unit tests cover each scenario |

## Design

- `scripts/ci/check_doc_ids.py`:
  - `main` parses `[root] [--base REV]` with argparse (root defaults to `.`, as before).
  - `changed_specs(root, base)`: `None` (every spec) when `base` is empty or all zeros; otherwise
    the merge base of `base` and `HEAD`, then the `spec.md` paths of
    `git diff --name-only --no-renames <merge base> -- specs/` (the working tree against the merge
    base: committed and uncommitted) and of `git ls-files --others --exclude-standard -- specs/`
    (untracked). Git runs in `root` through `process_rules.git_paths` (quoted names refused,
    #203 E-3), imported in the function so that the importers of `register_rows`
    (`check_roadmap.py`, the router) import nothing new.
  - `check_specs(root, only=None)` skips a spec not in `only` when `only` is given.
  - The skip of another repository's ID also accepts ` (ai-factory-core)` right after the ID
    (`SUFFIXED`).
  - A `subprocess.CalledProcessError` exits 2 with the git command and its stderr;
    `process_rules.QuotedPath` exits 2 too.
  - The docstring names `--base`, the rule and the suffix.
- `.github/workflows/ci.yml` and `stacks/common/managed/ci.yml`, job `doc-ids`: `fetch-depth: 0`
  and `--base "$base"`, where `base` is `origin/<base ref>` for a pull request whose head is not
  `develop`, and `HEAD` otherwise (the release pull request, a push, a dispatch: no spec judged).
- `.github/workflows/ci.yml`, `Init smoke`: the product also runs `check_doc_ids.py --base develop`,
  so the managed copy is proved beside the product's `process_rules.py`.
- `AGENTS.md`, `docs/tech.md` (local setup), the template's `AGENTS.md` and `docs/tech.md`: the
  local line passes `--base origin/develop`, as CI does.
- `docs/tech.md` ("Sources section") and `docs/requirements/requirements.md` (the CI note): which
  specs are judged, and the suffix.

## Breaking change (ADR-0074)

Not breaking. No managed path, skill, agent or capability goes (S2–S4) and no expected DDL changes
(S1). The managed `ci.yml` and `check_doc_ids.py` change (W1): the job fetches the full history and
the check judges fewer specs and accepts one more notation, so a pull request that passed before
still passes. A product needs no change; the sync pull request brings both files together.

## Tests

- Red: the new cases of `scripts/tests/test_check_doc_ids.py` (a temporary git repository with a
  merged spec citing `ADR-0037`, a new or changed spec citing an unknown ID, untracked and
  uncommitted specs, an empty, all-zero and unknown base, and spec 038's line with the suffix) fail
  on `develop` (`7ce7c7c`).
- Green: the same cases after the fix; formula-maker's spec 038 copied into a temporary product
  passes; every check of `AGENTS.md`.
