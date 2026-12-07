# Feature Specification: A release leaves develop green

**Feature Branch**: `fix/290-release-merge-subject`

**Created**: 2026-12-07

**Status**: Draft

**Input**: Bug #290 (release `v0.2.0`, PR #289; core ADR-0002, ADR-0003, ADR-0021, ADR-0060, GR-GIT-004) and the failed first product sync of `v0.2.0` (run 47802075419).

## Clarifications

### Session 2026-12-07

- Q: How does the release train treat `main` ahead of `develop`? → A: it never updates `develop`
  (no `gh pr update-branch`, no push). It merges `main` and `develop` locally with
  `git merge-tree`; when the result is `develop`'s tree (the release merge commits, hotfixes
  already on `develop`) it merges the release pull request as it is; otherwise it refuses and
  names the back-merge pull request into `develop`. Chosen by the maintainer over a back-merge
  pull request after every release and a GR-GIT-004 exception (ADR-0066, proposed).
- Q: GR-GIT-005 (the head contains the base tip) and CI `Base is current` would fail every
  release pull request after the first? → A: the rule is restated by its purpose, the checked
  tree is the tree that lands: the release pull request `develop → main` may hold the base
  tip's content instead of its commit. One script, `scripts/ci/check_base_is_current.py`,
  decides for the train and for CI (core and products). Kept over a back-merge pull request
  after every release (merge commits on `develop`, process-check exemptions) after a second
  look at the model; a branch model without `main` (releases as tags only) is a separate
  decision, not this fix.
- Q: How does `main` 66db350 reach `develop`? → A: this branch merges `origin/main`; the pull
  request carries it into `develop`. Its tree adds nothing `develop` lacks.
- Q: `scripts/release.py publish` after a release pull request merged with GitHub's default
  subject (`Merge pull request #289 from …`)? → A: it accepts that subject as the release merge
  commit too, besides the train's subject.
- Q: The product sync's App token? → A: it also requests `workflows: write`; a sync that changes
  a file in the product's `.github/workflows/` cannot be pushed without it (the App has the
  permission since 2026-12-07).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The release train never pushes to develop (Priority: P1)

**Why this priority**: the `v0.2.0` release turned `develop` red and stopped every merge.

**Independent Test**: `bash scripts/tests/test_merge_pr_release.sh` passes.

**Acceptance Scenarios**:

1. **Given** `main` ahead of `develop` only by its release merge commit, **When** the train runs `--release`, **Then** it merges the release pull request with a merge commit at the checked head and never runs `gh pr update-branch`.
2. **Given** `main` with a change `develop` lacks, **When** the train runs `--release`, **Then** it refuses (exit 1), merges nothing and names the back-merge pull request.

### User Story 2 - A release is published after GitHub's default merge (Priority: P2)

**Independent Test**: `python3 -m unittest scripts/tests/test_release.py` passes.

### User Story 3 - A sync that changes product workflows is pushed (Priority: P1)

**Independent Test**: `python3 -m unittest scripts/tests/test_product_sync_workflow.py` passes.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `scripts/merge-pr.sh --release` never updates the head (`develop`); with `main` ahead it merges only when `main` adds nothing `develop` lacks, and otherwise refuses with the way out.
- **FR-002**: `scripts/release.py publish` accepts GitHub's default merge subject of the release pull request as the release merge commit.
- **FR-003**: the product sync's App token requests contents, pull requests, issues and workflows write.
- **FR-005**: CI `Base is current` (core and products) passes the release pull request `develop → main` when merging `main` into `develop` gives `develop`'s tree, through the same script as the train; its failure never suggests "Update branch" for the release pull request.
- **FR-004**: `docs/runbooks/release.md` describes the back-merge; `docs/runbooks/sync-app.md` lists the Workflows permission.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: `scripts/tests/test_merge_pr_release.sh` passes; `test_merge_pr_body.sh`, `test_merge_pr_core_sync.sh`, `test_merge_pr_hotfix.sh` and `test_checks_state.sh` still pass.
- **SC-002**: `scripts/tests/test_check_base_is_current.py`, `scripts/tests/test_release.py` and `scripts/tests/test_product_sync_workflow.py` pass.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| Issue #290 | body, 2026-12-07 (develop c642478, PR #289, main 66db350) | the failure and the expected outcome |
| Product sync run 47802075419 | 2026-12-07, push of `sync/56-core-v0.2.0` to formula-maker refused (workflow file changed) | the missing token permission |
| git | [`git merge-tree --write-tree`](https://git-scm.com/docs/git-merge-tree) (git 2.38+), checked 2026-12-07 | the content check without a worktree |
