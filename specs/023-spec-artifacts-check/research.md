# Research: Spec artefacts check

## R1 Which paths does a pull request change?

- Decision: `git diff --name-only --no-renames <merge-base> <head>`, with the
  merge base taken from `git merge-base <base> <head>`.
- Rationale: the merge base excludes commits that landed on the base after the
  branch started, so only the pull request's own changes count. `--no-renames`
  lists a rename as a deletion plus an addition, so both the old and the new
  path count (spec, edge cases). The merge train's update merges bring in base
  commits that are already in the merge base, so they add nothing.
- Alternatives: `base..head` log of files (counts base changes after a merge);
  the GitHub API list of files (network, token, 3000-file limit).

## R2 Which spec directories exist on the base?

- Decision: `git ls-tree -d --name-only <merge-base> specs/`; a changed path
  `specs/<name>/...` whose `<name>` is in that list is an edit of history (FR-003).
  A changed path directly in `specs/` (a file, not in a directory) fails as
  "not in a spec directory".
- Alternatives: comparing with the base tip instead of the merge base would fail
  a branch that started before a spec directory of the same name landed, which
  cannot happen with issue-numbered names (NFR-06).

## R3 Is a new directory complete?

- Decision: `git cat-file -e <head>:specs/<name>/<file>` for `spec.md`,
  `plan.md`, `tasks.md`.
- Rationale: reads the committed head, not the working tree, so local runs with
  uncommitted files give the CI result.

## R4 Skip rules

- Decision: arguments `--target-branch` (default `develop`) and `--head-branch`.
  The check exits 0 with a "skipped" line when the target is not `develop` or
  the head branch starts with `sync/`. CI passes
  `github.event.pull_request.base.ref` and `head.ref`, and the job runs on
  `pull_request` events only.
- Alternatives: reading `GITHUB_*` variables in the script (hidden coupling;
  local runs need the same values).

## R5 Historical validation (SC-003)

- `--base 1047f07 --head 3a70cee` (PR #22, `docs/` only) → lean, exit 0.
- `--base 2094d1f --head 8f94bba` (PR #18 squash, `specs/016-*` without
  `plan.md`) → exit 1, missing `plan.md`.
