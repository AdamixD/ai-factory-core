# Research: Merge train and branch protection by convention

## R1 – Spec Kit without the git extension
- **Decision**: create the branch by hand (`chore/<issue>-<slug>`) and force the
  spec directory from the issue number (`specs/001-merge-train`); ignore
  `.specify/feature.json`.
- **Rationale**: Spec Kit 1.4.5 creates branches only through the `before_specify`
  hook of the git extension, which is not installed. Without it, `specify` numbers
  directories sequentially from `specs/` (independent of issue numbers, which GitHub
  shares with pull requests) and writes `.specify/feature.json`, which `plan`/`tasks`
  read. A committed `feature.json` would conflict between parallel branches.
  `setup-plan.sh` reports `BRANCH` as the directory name (`001-merge-train`), not the
  git branch.
- **Alternatives**: install the git extension (decided in F1.3 together with
  `branch_template`); sequential numbering (diverges from issues at the first PR).

## R2 – Where the `base-is-current` check must look
- **Decision**: check out `github.event.pull_request.head.sha` with full history and
  test `git merge-base --is-ancestor origin/<base> HEAD`.
- **Rationale**: the default checkout for `pull_request` is `refs/pull/N/merge`, a
  merge of the head with the current base; the base tip is always its ancestor, so
  the check would always pass.
- **Limit**: workflows do not re-run when the base moves; a green result can go
  stale. The merge train re-checks right before merging.

## R3 – Waiting for checks after `gh pr update-branch`
- **Decision**: poll check runs of the exact head SHA via `gh api`.
- **Rationale**: right after a server-side update, `gh pr checks --watch` can see no
  checks for the new head yet and exit early; polling by SHA also makes it
  impossible to accept results of an older head.
- **Alternatives**: `gh pr checks --watch` with a sleep (racy).

## R4 – Merging only what was tested
- **Decision**: `gh pr merge --match-head-commit <sha>`; re-read the base tip just
  before merging and start a new round if it moved.
- **Residual risk**: a base change in the seconds between the re-read and the merge,
  or two trains at once. Accepted for one maintainer; native merge queue removes it
  (requires an organisation on GitHub Enterprise Cloud for private repositories).

## R5 – Agent deny rules
- **Decision**: commit `.claude/settings.json` with deny rules for pushes to
  `main`/`develop` and force pushes.
- **Rationale/limit**: Claude Code matches Bash rules by command prefix, so forms
  such as a bare `git push` while on `develop` are not caught. The `pre-push` hook,
  which also runs for an agent's `git push`, is the effective local block.

## R6 – Why the first push did not trigger CI
- **Evidence (GitHub API, 2026-11-29)**: repository created 2026-11-28T18:22:45Z,
  pushed 18:23:53Z, workflow `ci` registered 18:23:54Z; Actions enabled
  (`allowed_actions: all`); no `[skip ci]` in the commit; the only run is
  `workflow_dispatch` 46175663635.
- **Hypothesis**: the push that created the repository's branches also introduced the
  workflow; GitHub processed the push event before the workflow was registered.
- **Verification (PR #2, 2026-11-29)**: pushing `chore/1-merge-train` created no
  `push` run, as expected from the `branches: [develop, main]` filter. Opening the
  pull request started a `pull_request` run automatically (46235199519, failed only
  on ShellCheck; after the fix 46235259589 passed all five jobs), so the workflow is
  registered and its triggers work for events that arrive after registration. This
  supports the hypothesis. The remaining check – a `push` run on `develop` for the
  merge commit of this pull request – happens after the merge and is recorded in
  the pull request discussion, not in this file.
