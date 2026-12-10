# Data model: state document schema 2 (#509)

The full definition stays in `skills/af-factory/references/status.md`; this file lists what schema 2 adds.

## `sync`

| Field | Value |
|---|---|
| `fetch` | `{"result", "reason"}`: `done`, `skipped` (offline, no remote `origin`, not run by this reader) or `failed` (the error's first line, or the timeout) |
| `fast_forward` | `{"result", "reason"}`: `done`, `up-to-date`, `skipped` (not on `develop`, uncommitted changes, no `origin/develop`, the fetch did not run) or `failed` (diverged, the merge failed) |
| `develop` | `{"ahead", "behind"}` of the local `develop` against `origin/develop` after the sync; `null` when either is missing |

State transitions of `develop`: behind → (fast-forward `done`) → equal. Ahead, diverged, dirty or off
`develop` → unchanged.

## `work`

| Field | Value |
|---|---|
| `worktrees` | list, `git worktree list` order: `path` (relative to the main worktree, `.` for it: the same in every clone and on a CI runner), `branch` (`null` detached), `head` (short SHA), `uncommitted` (lines of `git status --porcelain`, `null` when the directory is missing), `current` (this checkout), `locked`, `prunable` |
| `branches` | local branches except `develop` and `main`, sorted: `name`, `base` (the ref counted against), `ahead`, `behind` (`null` without a base), `gone` (upstream gone), `worktree` (path or `null`), `pull_request` (the open pull request's number or `null`) |
| `pull_requests` | open pull requests, newest first: `number`, `title`, `head`, `base`, `draft`, `checks` (`success` \| `failure` \| `pending` \| `none`), `behind` (the head's `behind` when it is a local branch, else `null`); `null` when GitHub was not read |
| `cleanup` | worktrees and local branches whose pull request ended, by `clean_merged.py`'s rules: `branch`, `worktree` (path or `null`), `pull_request`, `state` (`merged` \| `closed`); `null` when GitHub was not read |
| `reason` | why `branches`, `pull_requests` or `cleanup` is `null` (the local branches unreadable, GitHub not read – offline or the `gh` error), the causes joined by `; `, else `null`; `branches` is `null` when the local branches could not be read, and the open pull requests stay |

## `github.develop`

`sha` (short), `checks` (`success` \| `failure` \| `pending` \| `none`, `null` with `reason` when unread), `failed`
(workflow names); `null` when GitHub is unavailable. Read from `gh run list --branch develop --event push`.

## `schema`

`2`.
