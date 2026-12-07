# Implementation Plan: Product sync from core tags

**Branch**: `feat/199-sync-pr` | **Date**: 2026-12-06 | **Spec**: [spec.md](spec.md)

## Summary

Give `generator/factory_sync.py` a product mode that re-applies, from a core checkout at a
published release tag, everything init copies until sync owns it (managed files, catalogue
and `ui.lock`, the Spec Kit pin and layers) plus the generated outputs and the `AGENTS.md`
block; it records the manifest and `factory.lock`, keeps local edits as conflicts and opens
or updates the sync pull request. Product CI gets the job `Core sync` (regeneration from
public core at the lock's tag), and a managed helper decides the `sync/` exemption of
ADR-0064 for `Spec artefacts`, `Review record` and `Catalogue`; the sync commit carries a
product issue, so `Commit messages` is unchanged. The work
splits into three parts with disjoint files: A generator, B CI, C documents.

## Technical Context

Generator: Python 3.11+, PyYAML 6.0.4 and skills-ref 0.1.1 through `uv run` (ADR-0020); git,
`gh` 2.103 and `uvx` (Spec Kit) as subprocesses. CI scripts: Python 3 standard library.
Tests: `unittest` in `generator/tests/` (throwaway core with an annotated tag on `main`, a
fixture product from `init --skip-speckit`, a local bare remote, a fake `gh` on `PATH`, a
fake Spec Kit runner injected like `init`'s `Runner`) and in `scripts/tests/` (throwaway
repositories). No network in unit tests; the Spec Kit reinstall runs for real only in the
`Init smoke` step of core CI.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path, this spec |
| II. `docs/` living state | Pass – architecture, tech, structure, runbook in this pull request (Part C) |
| III. Stable IDs | Pass – ADR-0064 appended; FR-07 and NFR-07 unchanged (the sync commit carries an issue) |
| IV. No fork of Spec Kit | Pass – sync reinstalls at the pin with the init installer; never edits installed files |
| V. One source, two agents | Pass – the `AGENTS.md` block has one core source |
| VI. Guardrails are checks | Pass – the exemption is decided by a script, not by a branch name alone, and needs the `Core sync` check |
| VII. Decisions recorded | Pass – ADR-0064 proposed; the formats were decided in the grilling (spec Clarifications) |
| VIII. English, attributed | Pass |

## Project Structure

```text
specs/199-sync-pr/            spec.md, plan.md, tasks.md (review.md at review)
generator/factory_sync.py     CLI: product mode                                  (Part A)
generator/factory/product.py  new: product sync, manifest, lock, conflicts, guard, pull request (Part A)
generator/factory/speckit.py  new: Spec Kit paths, temp install, compare         (Part A)
generator/factory/init.py     plan split for re-use; init writes manifest, lock, block (Part A)
generator/factory/__init__.py unchanged API (build/compare/sync); product mode calls build() (Part A)
generator/tests/test_product_sync.py  new                                         (Part A)
stacks/common/agents-block.md new: the core source of the AGENTS.md block         (Part A)
stacks/common/template/AGENTS.md      text about the block                        (Part A)
scripts/ci/sync_exemption.py  new helper, managed                                 (Part B)
scripts/ci/check_spec_artifacts.py, check_review_record.py, check_catalogue_changes.py, check_commits.py (Part B)
scripts/ci/review_summary.py, scripts/factory_status.py  the sync head            (Part B)
stacks/common/stack.yaml      one managed entry (the helper)                      (Part B)
stacks/common/managed/ci.yml, stacks/react/managed/ci.yml                       (Part B)
.github/workflows/ci.yml      Init smoke: product-mode --check on the smoke product (Part B)
scripts/tests/…               new and updated tests                               (Part B)
docs/adr/ADR-0064-…, docs/adr/README.md   (this pull request's specify step)
docs/architecture.md, docs/tech.md, docs/structure.md, docs/runbooks/product-sync.md,
AGENTS.md, policies/git/POLICY.md (+ regenerated .claude/rules/af-git.md)       (Part C)
```

## Fixed interfaces (shared by the parts)

### I1. CLI of `generator/factory_sync.py` (Part A implements, B and C use)

```text
uv run generator/factory_sync.py [--check] [--root <core>]                       core mode, unchanged
uv run generator/factory_sync.py [--check] [--root <core>] --target <dir>        generated files only, unchanged (init, tests)
uv run generator/factory_sync.py --root <core> --product <dir> [--check] [--pr] [--unreleased] [--skip-speckit]
```

- `--product` and `--target` are mutually exclusive; `--pr` with `--check` or with
  `--unreleased` is a usage error (exit 64).
- Exit codes in product mode: `0` done / no difference; `1` invalid sources, differences
  (`--check`) or conflicts (sync writes everything else and, with `--pr`, still pushes and opens
  or edits the pull request, then exits 1); `2` refused before
  writing (source guard, dirty product tree for `--pr`, missing `origin/develop`, failed push
  or `gh`); `64` usage.
- Output: one line per file `  changed|adopted|removed|conflict <path>` and a summary
  `[ok] product sync vX.Y.Z (N change(s), M conflict(s))` or `[FAIL] …`; `--check` prints
  `  <path>: differs|missing|not regenerated|conflict` lines and
  `[ok] product matches ai-factory-core vX.Y.Z`.

### I2. Files and formats (Part A writes, Part B reads)

- `.factory/factory.lock`, JSON, 2-space indent, trailing newline:
  `{"schema": 1, "core": {"repository": "<owner>/<name>", "tag": "vX.Y.Z" | null, "commit": "<40 hex>"}}`.
  `repository` is parsed from the core checkout's `origin` URL (GitHub HTTPS or SSH);
  `--unreleased` and init from an untagged HEAD write `tag: null`.
- `.factory/manifest.json`, JSON, sorted keys inside `files`:
  `{"schema": 1, "core": {"tag": …, "commit": …}, "files": {"<path>": "<sha256 hex>"}}`.
  `files` holds every path sync writes outside the Spec Kit paths: managed targets, catalogue
  files, `web/src/components/ui/README.md`-style indexes, `.factory/ui.lock.json`,
  `.factory/speckit.lock.json`, the generated outputs of `build()` except the profile
  migration, and `AGENTS.md`, whose hash is of the block from `<!-- AI-FACTORY:BEGIN -->` to
  `<!-- AI-FACTORY:END -->` inclusive. The manifest and the lock are not listed in it.
- Spec Kit paths (one definition, constant `SPECKIT_PATHS` in both
  `generator/factory/speckit.py` and `scripts/ci/sync_exemption.py`, a generator test keeps
  them equal): included `.specify/**`, `.claude/skills/speckit-*/**`; excluded
  `.specify/memory/constitution.md`, `.specify/templates/overrides/**`.
- `AGENTS.md` block: the text of `stacks/common/agents-block.md` between the two markers on
  their own lines; when the markers are absent, the block is appended after one blank line at
  the end of the file; text outside is never changed.

### I3. Helper `scripts/ci/sync_exemption.py` (Part B implements, A reads its constant in a test)

```text
python3 scripts/ci/sync_exemption.py --base REV [--head REV] --head-branch NAME
  stdout: exempt=true|false
          reason=<one line>
  exit 0 (decided), 2 (git error)
```

```python
SYNC_BRANCH = re.compile(r"^sync/([1-9][0-9]*)-core-v(\d+\.\d+\.\d+)$")   # issue, version
def exemption(base: str, head: str, head_branch: str) -> tuple[bool, str]
```

Exempt iff (1) `head_branch` matches `SYNC_BRANCH`; (2) `.factory/manifest.json` and
`.factory/factory.lock` exist at `head` and the lock's `core.tag` equals `v<version>` of the
branch name, not older than the merge base lock's tag; (3) every path of `git diff --name-only
--no-renames <merge base> <head>` is a key of the manifest at `head`, a key of the merge-base
manifest that the head deletes, the manifest, the lock or a Spec Kit path that `--check`
compares (no `.cache` component, not machine-local, not excluded from drift by the pin);
(4) `AGENTS.md` keeps its text outside the block as at the merge base (review rounds 1–2). The
helper does not run the regeneration: `Core sync` does, as a separate required workflow, and
the exemption is only safe together with it (ADR-0064). The three checks import it as a
sibling module (`sys.path` gets the script's own directory); product CI always copies the
merge base's helper next to the check in `$RUNNER_TEMP`, and without one nothing is exempt.

### I4. Product workflow `Core sync` (Part B, `stacks/common/managed/core-sync.yml`)

Revised after review round 1 (ADR-0064): its own managed workflow
`.github/workflows/core-sync.yml` on `pull_request_target` (into `develop`; opened,
synchronize, reopened) and `push` to `develop`, so GitHub runs the base branch's definition;
`permissions: contents: read`, no secret. Check out the head by SHA into `product/` with
`persist-credentials: false` and read it as data only; read the tag of
`product/.factory/factory.lock` with `python3 -I -c` (must be `vX.Y.Z`, never echoed); check
out the constant `AdamixD/ai-factory-core` at `refs/tags/<tag>` into `core/` (public, no token,
ADR-0046); `astral-sh/setup-uv`; run
`uv run --no-project core/generator/factory_sync.py --root core --product product --check`.
A missing lock or `tag: null`: the job passes with the notice "not synced yet" (Q1 answered),
unless the merge base has a released lock (review round 2).

## Design

### Part A – generator

1. **Re-use init's plan.** Split `init.plan()` into `layers(core, request) -> Plan` (every file
   with its `layer`, no empty-target check) and `plan()` (the target check + `layers`). Product
   mode reads `product` and `stacks` from the product's `.factory/factory.yaml`
   (`load_profile`) and keeps from `layers()` only the files whose layer starts with
   `managed `, `catalogue ` or is `Spec Kit pin`; `layer {COMMON}`, `stack <name>`, `glue …`,
   sections and the constitution are skipped. The catalogue lock is rendered with the tag's
   commit.
2. **Generated outputs**: `build(core, product)` as today (rules, skills, agents, `CLAUDE.md`,
   policies index, `capabilities.json`, `file-classes.json`); its orphans are removed like
   other manifest files (conflict rule applies). The profile migration is written but not
   listed in the manifest.
3. **`generator/factory/product.py`**: `ProductSync(core, product, unreleased, skip_speckit)`
   with `expected() -> dict[path, bytes]`, `apply() -> Report`, `check() -> Report`, and
   `open_pull_request(report)`. Conflict rule per path: `old = old_manifest.get(path)`,
   `disk = sha256(on disk)`; no old manifest → adopt (write, listed adopted); `disk == old` or
   file absent → write (changed when content differs); `disk != old` → conflict (keep file,
   keep `old` in the new manifest). Paths in the old manifest but not expected: `disk == old`
   → remove, else conflict. The `AGENTS.md` entry hashes the block only.
4. **Source guard** (`guard(core) -> (tag, commit, repository)`): `git describe --exact-match
   --tags HEAD` matching `^v\d+\.\d+\.\d+$`, `git cat-file -t <tag>` = `tag`,
   `git merge-base --is-ancestor HEAD origin/main` (after `git fetch origin main --tags`),
   `gh release view <tag> --repo <repository> --json isDraft,url`: missing → "no GitHub
   Release <tag>"; `isDraft` → "Release <tag> is a draft (unpublished, ADR-0060)". Not run in
   `--check` or `--unreleased`; `--check` instead requires the core HEAD to carry the lock's tag
   (`git tag --points-at HEAD`), or, with `--unreleased`, a lock with `tag: null` and the
   HEAD commit.
5. **`generator/factory/speckit.py`**: `SPECKIT_PATHS`, `owned(root) -> set[str]`,
   `fresh(core, stacks, run) -> Path` (temp dir, `init.install_speckit` with the layers of
   `init.speckit_layers`), `apply(product, fresh)` (copy the fresh owned files, remove owned
   files the fresh install lacks), `compare(product, fresh) -> list[str]` with
   `check_speckit_drift`'s rule (JSON keys `installed_at`, `updated_at` ignored). The runner is
   injectable for tests.
6. **Pull request** (`--pr`): refuse a dirty tree; `git fetch origin develop`; the issue: `gh
   issue list --search '"Sync ai-factory-core vX.Y.Z" in:title' --state all --json
   number,title` filtered to the exact title → reuse its number, else `gh issue create --title
   "Sync ai-factory-core vX.Y.Z" --body <Release link>` with the type Task when the owner has
   issue types (else none; `docs/runbooks/issue-types.md`); `git switch -C
   sync/<N>-core-vX.Y.Z origin/develop`; apply; `git add -A` on the written and removed paths
   only; commit `chore: #<N> sync ai-factory-core vX.Y.Z` with an empty-diff guard (no commit and no
   pull request when the result equals `origin/develop`); `git push --force-with-lease origin <branch>`; `gh pr
   list --head <branch> --state open --json number` → `gh pr edit <n> --body-file` or `gh pr
   create --base develop --head <branch> --title <subject> --body-file`. Body: `Closes #<N>`,
   the Release link, changed / adopted / removed / conflicting files, "Branch name per ADR-0021 (T-11 may
   rename it)", how to resolve a conflict (`docs/runbooks/product-sync.md`), and, when the
   product's merge base has `scripts/ci/check_catalogue_changes.py` but no
   `scripts/ci/sync_exemption.py`, a line naming the red `Spec artefacts`, `Review record` and
   `Catalogue` checks the maintainer overrides once after a local `--check` (Q2 re-answered).
7. **`factory init`**: after its `sync()`, inserts the `AGENTS.md` block and writes the
   manifest and the lock through the same functions (tag from `git describe --exact-match`
   or `null`); documented as the starting point US-03 extends.
8. **Tests first** (`generator/tests/test_product_sync.py`): every acceptance scenario of US1
   to US4 and the guard cases; the fixture follows `test_init.py` (fake `gh` script on `PATH`
   that answers `release view`, `issue list`, `issue create`, `pr list`, `pr create`, `pr edit`
   and logs its calls; cases: issue created, issue reused by exact title, no type without
   issue types).

### Part B – CI

1. **Helper** per I3, with `scripts/tests/test_sync_exemption.py` (exempt; extra file; wrong
   branch forms `sync/core-v0.2.0` (no issue), `sync/57-x`, `sync/57-core-abc123`; lock tag mismatch; no manifest; a file
   removed by the sync listed only in the base manifest; Spec Kit path; constitution change
   not exempt).
2. **`check_spec_artifacts.py`, `check_review_record.py`**: when the target is `develop`
   and `exemption(base, head, head_branch)` is true, print `<prefix> skipped (sync pull request
   from core, ADR-0064)` and exit 0. Docstrings drop "until product sync defines its
   exception" and cite ADR-0064.
3. **`check_catalogue_changes.py`**: the same skip; the docstring's "no branch name exempts"
   sentence becomes the ADR-0064 rule. `stacks/react/managed/ci.yml` copies
   `sync_exemption.py` from the merge base next to the check, as `ci.yml` and `review.yml` do
   for theirs; without one nothing is exempt. No head-side workaround for a base without the
   helper: that first sync's exempting checks are overridden once (Q2 re-answered).
4. **`check_commits.py`**: no change (Q3, Q5 answered): the title and the commits carry the
   sync issue, and `sync/<N>-core-vX.Y.Z` already meets GR-GIT-003 (`test_check_commits.sh`
   accepts `sync/57-core-v0.2.0`; keep that case).
5. **`review_summary.py`**: an exempt sync pull request gets one line "sync pull request from
   core, review not required (ADR-0064)" like a release. **`factory_status.py`**: `BRANCH`
   recognises `sync/<N>-core-vX.Y.Z` (a slug with a version's dots, which its `BRANCH` rejects today) as type `sync` (step `sync`, unchanged text).
6. **`stacks/common/managed/core-sync.yml`**: workflow `Core sync` per I4.
   **`stacks/common/stack.yaml`**: managed entries `scripts/ci/sync_exemption.py` and
   `stacks/common/managed/core-sync.yml`. **`.github/workflows/ci.yml`** (core):
   `Init smoke` runs product-mode `--check --unreleased` on the smoke product after init.
7. **Tests updated, not dropped** (ADR-0042 Confirmation): `test_check_spec_artifacts.sh`
   ("sync/ head is checked" stays, plus exempt and extra-file cases), `test_check_review_record.py`,
   `test_check_catalogue_changes.py`, `test_factory_status.py`, `test_poc_readiness_texts.py` if its
   texts change; new `test_core_sync_job.py` reads the managed workflow `core-sync.yml` and runs
   its lock step.

### Part C – documents

1. ADR-0064 (written in this step).
2. `docs/architecture.md`: §3 the generator is no longer "planned", the product's lock and
   manifest, `Core sync`; §4 managed and local layers with conflicts and the exemption.
3. `docs/tech.md`: a section "Product sync (FR-07, ADR-0021, ADR-0064)" – CLI, formats, guard,
   conflicts, Spec Kit, exit codes; "Not in v0" and the `Spec artefacts`/`Review
   record`/`Catalogue` paragraphs updated; the commands list.
4. `docs/structure.md`: `.factory/manifest.json` and `.factory/factory.lock` no longer planned,
   `generator/` line, `stacks/common/agents-block.md`, `scripts/ci/sync_exemption.py`, the
   runbook.
5. `docs/runbooks/product-sync.md`: the local run (the recovery path, ADR-0014 and ADR-0021),
   the guard messages, the sync issue, resolving a conflict, the first sync of a product
   without a manifest (adoption, a local `--check` and the one-time override of its red
   `Spec artefacts`, `Review record` and `Catalogue` checks),
   `Core sync`'s notice "not synced yet", and that US-25's App needs `issues: write` besides
   `contents: write` and `pull_requests: write`.
6. `AGENTS.md` (core): the header sentence about the generated part. No change to
   `policies/git/POLICY.md` (GR-GIT-001 and GR-GIT-003 stay as they are).

## Answered questions (maintainer, 2026-12-06; spec Clarifications)

- **Q1** `Core sync` without a lock or with `tag: null` passes with the notice "not synced yet".
- **Q2** (re-answered 2026-12-06) The first sync of a product created before US-13: the merge
  base has neither the helper nor `Core sync`, so `Spec artefacts`, `Review record` and
  `Catalogue` may fail once; the maintainer runs the local `--check` and overrides them once,
  named in the runbook and the pull request body; no head-side workaround.
- **Q3** No NFR-07 exception: `--pr` creates or reuses the issue `Sync ai-factory-core vX.Y.Z`
  and commits `chore: #<N> sync ai-factory-core vX.Y.Z`; `Closes #<N>`; US-25's App needs
  `issues: write`.
- **Q4** Hand-edited Spec Kit files are replaced; overrides go through
  `.specify/templates/overrides/`.

- **Q5** The branch is `sync/<N>-core-vX.Y.Z` (N = the product's sync issue); ADR-0064 refines
  ADR-0021's branch name (T-11 #203 notes it); `Commit messages` and GR-GIT-003 unchanged; the
  tag in the branch name must equal the lock's tag.

## Open questions

None.
