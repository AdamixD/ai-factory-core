# Implementation Plan: One source of process rules, hotfix through the merge train, sync branch name

**Branch**: `feat/203-process-rules` | **Date**: 2026-12-07 | **Spec**: [spec.md](spec.md)

## Summary

A standard-library module `scripts/ci/process_rules.py` becomes the one definition of the
process rules; the checks, the review summary and the router import it, and tests pin the
three copies that must stay outside it (the catalogue check, the sync exemption helper, the
bash branch script). A new CI check compares the issue's type with the branch type. The merge
train gets `--hotfix` for a hotfix's second pull request into `main`; the router and the
process skills lead there. The sync branch name `sync/<N>-core-vX.Y.Z` (ADR-0064) replaces the
old one where it survives. The review comment names a hotfix into `main`. ADR-0065
(`proposed`) records the hotfix route and the review comment of a pull request into `main`.

## Technical Context

Python 3 standard library for scripts and `unittest` tests in `scripts/tests/` (CI `Sources`
runs `python3 -m unittest discover -s scripts/tests`); bash with a fake `gh` for the merge
train (CI `Shell scripts` lists each test). GitHub Actions workflows pinned by SHA as today.
Skills are edited in `skills/` and policies in `policies/`; `uv run generator/factory_sync.py`
regenerates `.claude/skills/af-*` and `.claude/rules/af-git.md` (CI `Generated files`). The
Spec Kit extension is edited in `speckit/extensions/ai-factory/` and reinstalled into
`.specify/extensions/ai-factory/` (`docs/tech.md`, "Work branches"; drift test). No unknowns
remain.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path, this spec |
| II. `docs/` living state | Pass – `docs/tech.md`, `docs/structure.md`, `docs/GLOSSARY.md`, ADR index in this pull request |
| III. Stable IDs | Pass – new ADR-0065; no FR change; GR-GIT-003 keeps its ID |
| IV. No fork of Spec Kit | Pass – only core's own extension script |
| V. One source, two agents | Pass – skills edited in `skills/`, regenerated |
| VI. Guardrails are checks | Pass – issue type and hotfix route become checks; drift tests for copies |
| VII. Decisions recorded | Pass – ADR-0065 (`proposed`); ADR-0006 and ADR-0041 bodies untouched |
| VIII. English, attributed | Pass |

Post-design re-check: unchanged; D5's two branches are the maintainer's decision, recorded in
the new ADR, not a silent change.

## Project Structure

```text
specs/203-process-rules/                       spec.md, plan.md, tasks.md
scripts/ci/process_rules.py                    new: the rules (D1)
scripts/ci/check_issue_type.py                 new: issue type vs branch type (D3)
scripts/ci/check_spec_artifacts.py             imports the module
scripts/ci/check_review_record.py              imports the module
scripts/ci/review_summary.py                   imports the module; hotfix line (D6)
scripts/ci/check_commits.py                    branch rules from the module
scripts/ci/check_catalogue_changes.py          standalone; docstring names the exception
scripts/ci/sync_exemption.py                   standalone SYNC_BRANCH; docstring names the exception
scripts/factory_status.py                      imports the module; branch.target; hotfix steps (D4)
scripts/merge-pr.sh                            --hotfix (D5)
speckit/extensions/ai-factory/scripts/bash/create-feature-branch.sh   comment points to the module
.specify/extensions/ai-factory/                reinstalled copy
.github/workflows/ci.yml, review.yml           Issue type job; --head-branch for the summary
stacks/common/managed/ci.yml, review.yml, stack.yaml   the same for products; module copied
policies/git/POLICY.md                         GR-GIT-003 names the sync form
skills/af-pr, af-code-review, af-merge, af-triage, af-factory   (+ regenerated .claude/ copies)
.specify/memory/constitution.md                Branching and Delivery: the hotfix route
docs/GLOSSARY.md, docs/tech.md, docs/structure.md
docs/adr/ADR-0065-….md, docs/adr/README.md     new ADR (D7)
specs/001-merge-train/contracts/merge-pr-cli.md is history (constitution II): not edited; docs/tech.md carries the option
scripts/tests/test_process_rules.py            new
scripts/tests/test_check_issue_type.py         new
scripts/tests/test_merge_pr_hotfix.sh          new
scripts/tests/test_factory_status.py, test_review_summary.py, test_check_catalogue_changes.py,
test_check_commits.sh, test_check_review_record.py, test_check_spec_artifacts.sh   extended
(the drift tests of create-feature-branch.sh and sync_exemption.py are in test_process_rules.py)
dashboard/src/domain/dashboard.ts             specKitPosition maps hotfix-develop and hotfix-main
```

## Design

### D1. `scripts/ci/process_rules.py`

Standard library only, no side effects at import, `sys.dont_write_bytecode` as its importers.
Public names:

| Name | Value / behaviour |
|---|---|
| `INTEGRATION`, `PRODUCTION` | `"develop"`, `"main"` |
| `RELEASE_HEAD` | `"develop"` (head of the release pull request into `main`) |
| `BRANCH_TYPES` | `("feat", "fix", "chore", "docs", "refactor", "spike", "hotfix", "sync")` |
| `CREATED_TYPES` | `BRANCH_TYPES` without `sync` (made by `create-feature-branch.sh`; sync branches come from product sync) |
| `SEGMENT`, `BRANCH` | `SEGMENT` of `check_commits.py` moved here; `BRANCH = ^(<types>)/([1-9][0-9]*)-(SEGMENT(-SEGMENT)*)$` with groups type, issue, slug |
| `SYNC_BRANCH` | `^sync/([1-9][0-9]*)-core-v(\d+\.\d+\.\d+)$` (ADR-0064) |
| `parse_branch(name)` | `(type, issue)` or `None` |
| `branch_base(type)` | the branch it is made from: `main` for `hotfix`, else `develop` |
| `ALLOWED_TYPES` | moved from `factory_status.py` unchanged |
| `existing_spec_dirs(rev)`, `new_spec_dirs(changed, existing)` | `specs/<name>` directories of the changed paths (a path with at least `specs/<name>/<file>`) not on the merge base; `classify` and `check_review_record.new_spec_dirs` call it |
| `skip_reason(base, head, target, head_branch)` | `"target <t>"` when `target != INTEGRATION`; `"sync pull request from core, ADR-0064"` when `sync_exemption` is importable and finds the pull request exempt; else `None` |

The `sync_exemption` import with its `ImportError` fallback moves into this module; the
three importers drop theirs. `check_spec_artifacts.py`, `check_review_record.py` and
`review_summary.py` print the reason with their own prefix, so their output does not change.

Decision on `sync_exemption.py`: it keeps its own `SYNC_BRANCH`. Product CI copies it from
the merge base into a directory next to checks copied from the head; importing the module from
there would read the head's module (the pull request could change the rule for itself) or
fail when the merge base predates the module. `test_process_rules.py` asserts
`sync_exemption.SYNC_BRANCH.pattern == process_rules.SYNC_BRANCH.pattern`. The module does not
import `SYNC_BRANCH` from the helper either: the helper may be absent.

`check_catalogue_changes.py` keeps `RELEASE_HEAD`, `SYNC_TARGET` and its own predicate
(release `develop` → `main` skipped; a hotfix into `main` checked; exempt sync into `develop`
skipped). The test asserts `RELEASE_HEAD == process_rules.RELEASE_HEAD` and `SYNC_TARGET ==
process_rules.INTEGRATION`, and runs both predicates on a table of (target, head) pairs. Its
docstring names the exception (product CI runs it from the merge base, ADR-0064).

Product CI (`stacks/common/managed/ci.yml` job `Spec artefacts`, `review.yml` jobs `Review
record` and `Review summary`) copies `scripts/ci/process_rules.py` from the checkout next to the
check it already copies from the checkout; `sync_exemption.py` still comes from the merge base.
`stacks/common/stack.yaml` manages `process_rules.py` and `check_issue_type.py`.
- `develop_pull_request(issue, state="merged")`: `(number, head)` of the first pull request
  into `develop` in that state whose head is a work branch of the issue (`gh pr list --base
  develop --json number,headRefName --limit 200`, filtered with `parse_branch`); a `gh`
  failure raises `RuntimeError` with the reason. Its CLI `process_rules.py develop-pr --issue <N>
  [--state merged|open]` serves `merge-pr.sh --hotfix`; the router imports the function (round 1,
  R1-4).

### D2. Consumers

- `check_commits.py`: `BRANCH_TYPES`, `SEGMENT`, `BRANCH`, `RELEASE_HEAD` from the module;
  `TYPES` (commit types) stays (not a branch rule). Messages unchanged.
- `check_spec_artifacts.py`, `check_review_record.py`: `CHECKED_TARGET` becomes
  `process_rules.INTEGRATION`; the skip goes through `skip_reason`; spec directories through
  `new_spec_dirs`.
- `factory_status.py`: `BRANCH`, `ALLOWED_TYPES`, `branch_base` from the module; a sync branch
  is recognised by `process_rules.BRANCH` (type `sync`), so `chore/204-release-v0.2.0` and
  `sync/57-core-v0.2.0` are work branches. `sync_exemption` is no longer imported by the
  router.
- `create-feature-branch.sh`: keeps `TYPES` (bash cannot import Python); its comment names the
  module. `test_process_rules.py` reads the script and asserts `TYPES` equals `CREATED_TYPES`
  and that the `hotfix` → `main` line matches `branch_base`.

### D3. `scripts/ci/check_issue_type.py`

```text
check_issue_type.py --head-branch NAME [--repo OWNER/NAME]
```
- Head `develop` (release) or a name `parse_branch` rejects: prints "not applicable", exit 0
  (`Commit messages` owns the name).
- Otherwise `gh api repos/<repo>/issues/<N> --jq '.type.name // ""'` (`GH_TOKEN` from the
  job). Non-zero exit, timeout or unparsable output: exit 1 naming the error (the check fails,
  maintainer decision). Empty type: exit 0, "issue #N has no type (ADR-0043)". A type in
  `ALLOWED_TYPES[type]`: exit 0. Else exit 1 with the router's wording of
  `issue-type-mismatch` (issue, type, allowed types, `gh issue edit N --type …`).
- Exit 2 on usage errors. Tests inject a fake `gh` on `PATH`.
- CI: new job `Issue type` in `.github/workflows/ci.yml` and `stacks/common/managed/ci.yml`,
  `if: github.event_name == 'pull_request'`, job permissions `contents: read`, `issues: read`,
  head ref through `env`, `GH_TOKEN: ${{ github.token }}`, `--repo ${{ github.repository }}`
  through `env`. The router's gate keeps its id and wording.

### D4. Router (`factory_status.py`, `af-factory`)

- `branch.base` stays the branch the work is made from (`main` for `hotfix`), used for the
  merge base and the path.
- New `branch.target`: the base of the branch's next or open pull request. `develop` for every
  merged type; `null` for `spike`; for `hotfix`: `main` when GitHub shows a merged pull request
  into `develop` for the same issue N (`process_rules.develop_pull_request(N)`, the one helper
  the train also uses, see D1 and D5), else `develop` (also offline), reached through
  `fix/<N>-<slug>`. Additive key; schema stays 1.
- `github.pull_request` gains `base`. Steps for a `hotfix/` branch, after the review passes
  (the review gates stay as for any full-path branch):
  - target `develop`: step `hotfix-develop`, next `git switch -c fix/<N>-<slug> &&
    git merge origin/develop` ("the hotfix's pull request into develop comes from fix/; the
    hotfix branch never takes develop") and `af-pr` (on `fix/<N>-<slug>`);
  - target `main` and no open pull request into `main`: step `hotfix-main`, next `af-pr` (into
    `main`, title `fix: #N …`) and `af-merge` (`--hotfix`); with one open, `af-merge`;
  - after the merge into `main`: step `done`.
- A `fix/<N>-<slug>` branch is an ordinary `fix/` branch: its new spec directory and record
  come from the hotfix branch; the merge of `develop` after the last round needs no new round
  (merge commits are exempt, ADR-0041), so `covers_head` holds.
- `references/status.md`: `target`, `pull_request.base`, steps `hotfix-develop` and
  `hotfix-main`.
- The dashboard (ADR-0062) places `hotfix-develop` and `hotfix-main` at the Spec Kit step
  Merge, like `pr` (review round 1, R1-1). It does not show `branch.target` or
  `pull_request.base`: the "My branch" page already shows the step and its `next` entries,
  which name the target branch and the pull request; a new field there would change the page's
  visual baselines for a fact the next step already states. `references/paths.md` row hotfix: the route of D5.

### D5. Merge train `--hotfix`

```text
scripts/merge-pr.sh <pr> [--release | --hotfix] [--dry-run] [--yes] [--max-rounds N]
```
Validation, before step 2:
1. `--release` with `--hotfix`: usage error (64).
2. head matches `^hotfix/([1-9][0-9]*)-` and base is `main`, else exit 1.
3. title matches `^fix(\([a-z0-9][a-z0-9-]*\))?!?: #<N> \S` with the head's `N`, else exit 1.
4. `python3 scripts/ci/process_rules.py develop-pr --issue <N>` (the CLI of `develop_pull_request`,
   D1) names a merged pull request into `develop` whose head is `<type>/<N>-<slug>` for the
   same N (any slug; normally `fix/<N>-<slug>`); none → exit 1 ("merge fix/<N>-<slug> into develop first (ADR-0006,
   ADR-0065)").
5. In the local clone (the train already needs one, with the remote that points at the
   repository): `git fetch <remote> main develop <head>`; when
   `git rev-list <head_sha> ^<remote>/main` and `git rev-list <remote>/develop ^<remote>/main`
   share a commit, refuse with exit 1 ("hotfix/<N>-<slug> contains develop; develop belongs on
   fix/<N>-<slug> (ADR-0065)").
Then as a pull request into `develop`: local update with `main` (`update-pr-branch.sh`),
checks, squash, squash body from the description and trailers. The `Core sync` rule
(ADR-0064) does not apply (into `main`). Without an option, a pull request into `main` is
refused naming `--release` (develop → main) and `--hotfix` (hotfix/<N>-<slug> → main). The
usage text and `docs/tech.md` describe it; the contract file of spec 001 is history and is not
edited.

The two branches (`af-pr`, `af-triage`, `paths.md`):
- `hotfix/<N>-<slug>` from `main` holds the work, the spec directory, `review.md` and every
  review round; it never merges `develop`. The train updates it only with `main`.
- `fix/<N>-<slug>` = `git switch -c fix/<N>-<slug> hotfix/<N>-<slug>` then
  `git merge origin/develop` (conflicts resolved in that merge commit). Its pull request into
  `develop` (title `fix: #N …`, `Closes #N`: `develop` is the default branch, so the issue
  closes here; the router finds the second step by the merged pull request, not the issue's
  state) meets GR-GIT-005 and passes `Spec artefacts` and `Review record` with the
  hotfix's spec directory and record; it merges first through the normal train (squash).
- Then the pull request `hotfix/<N>-<slug>` → `main` (title `fix: #N …`, `Refs #N`, naming the
  merged `develop` pull request) merges with `--hotfix`. Its CI: `Spec artefacts`, `Review
  record` skip (target `main`); `Catalogue` (hotfix into `main`), `Issue type` and the rest run.
- No history is rewritten and nothing depends on "delete branch on merge".

### D6. Review summary (#231 R2-2)

`render`: target `main` and `head_branch` starting `hotfix/` → `HOTFIX_LINE` "Hotfix pull
request into main: no review round; the change was reviewed in its pull request into
develop."; any other head into `main` keeps `RELEASE_LINE` byte for byte. Core's `review.yml`
passes `--head-branch "$HEAD_REF"` (the managed one already does). Docstring updated.

### D7. ADR-0065

Title: "A hotfix reaches main through the merge train after its pull request into develop, and
a pull request into main gets no gate line". `supersedes:` empty (the
repository marks partial changes in the text, as ADR-0034 does for ADR-0006): "Replaces in
ADR-0041 ('Review comment') the item 'the result of Review record' for pull requests into
`main`; the rest of ADR-0041 stands. Refines ADR-0006 (how the hotfix's second pull request is
made and merged) and ADR-0002 (the train merges into `main` a release or a hotfix)." Options:
(1) two branches – `hotfix/` into `main` through `--hotfix`, `fix/` (hotfix plus a merge of
`develop`) into `develop` first (chosen, maintainer 2026-12-07); (2) one branch as it is
(carries develop into main, GR-GIT-005); (3) re-create the hotfix branch on `main` with
cherry-picks after the develop merge (rewrites history: the record's round SHAs leave the
branch, and it depends on "delete branch on merge"); (4) `main` first, then a back-merge into
`develop` (changes ADR-0006's order); (5) exempt hotfix heads from GR-GIT-005 (weakens a
MUST). Confirmation: `test_merge_pr_hotfix.sh`, `test_review_summary.py`,
`test_factory_status.py`, and ADR-0006's confirmation at the first real hotfix. Index row
`proposed`; `check_doc_ids.py` passes.

### D8. Sync name and wording

- `docs/GLOSSARY.md:13` → `sync/<N>-core-vX.Y.Z` (ADR-0064).
- GR-GIT-003: one sentence "a sync branch is `sync/<issue>-core-vX.Y.Z` (core ADR-0064)"; its
  example list unchanged; regenerate `.claude/rules/af-git.md`.
- `check_commits.py` docstring names the sync form; `test_check_commits.sh` accepts
  `sync/57-core-v0.2.0`.
- `test_check_catalogue_changes.py::test_sync_branch_is_checked` uses `sync/12-core-v0.2.0`
  without a sync commit (not exempt: no lock), so it still tests "a name alone exempts nothing".
- Constitution "Branching and Delivery": "Hotfixes branch from `main`; a `fix/` branch (the
  hotfix plus a merge of `develop`) lands the change in `develop` first, then the hotfix branch
  lands in `main` through the merge train's `--hotfix` (core ADR-0065)." PATCH version bump
  and Sync Impact Report line.
- `af-pr`: base from `factory_status --json` (`branch.target`, or the open pull request's
  base); on a `hotfix/` branch with target `develop` it creates `fix/<N>-<slug>` (D5) and opens
  that pull request; with target `main` the pull request from the hotfix branch; titles
  `fix: #N …`. `af-code-review`: base = the pull request's base, else `branch.base` (the review
  of a hotfix runs on the hotfix branch against `main`). `af-merge`: `--hotfix` beside
  `--release`. `af-triage` and `references/defect-spec.md`: the two branches and two pull
  requests, `develop` first (ADR-0006, ADR-0065). `af-triage/evals/evals.json` expectation
  keeps ADR-0006 and names the two branches and `--hotfix`. `af-factory` `references/paths.md`
  row hotfix the same.
- `docs/tech.md` (merge train, Commit messages, Spec artefacts, Review comment),
  `docs/structure.md` (new files).

## Risks and checks

- Two hotfixes between releases: the second `fix/` branch merges `develop`, which already has
  the first, so its diff against `develop` is its own change (spec Edge Cases); the first real
  case confirms it.
- `Review record` must accept the `fix/` branch: the record's last round names a hotfix commit
  and only a merge of `develop` follows it (`commits_after` skips merge commits); T016 tests it.
- `gh pr list --base` and `.type.name` behave as documented (checked 2026-12-07); the fake
  `gh` in tests follows that shape.
- Generator tests that list managed files: run `uv run --with pytest pytest generator/tests -q`
  after `stack.yaml` changes; a failure there is reported, not fixed (generator out of scope).
