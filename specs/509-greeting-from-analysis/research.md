# Research: Greeting from an analysis (#509)

## R1 Where the sync runs

- Decision: `sync()` runs in `main()` before `collect()`; `collect(offline, github=None, sync=None)` prints
  the given result, or a `skipped` result with the reason "not run by this reader" when none is given.
- Rationale: the local dashboard calls `collect()` every minute (ADR-0062); it must never write (grilling Q3).
- Alternatives: a `--sync` flag (the router would have to remember it; ADR-0099 wants every run fresh);
  syncing in `collect()` with a dashboard opt-out (the default would write from a library call).

## R2 How the fast-forward is made

- Decision: after a successful `git fetch --prune --quiet origin` (20 s timeout, `GIT_TERMINAL_PROMPT=0`),
  on `develop` with an empty `git status --porcelain`, count `develop...origin/develop`; behind only →
  `git merge --ff-only --quiet origin/develop`; nothing behind → `up-to-date`; ahead and behind → `failed`
  (diverged). A failed or skipped fetch skips the fast-forward.
- Rationale: equals `git pull --ff-only` after the fetch, without a second network call and without the
  user's `pull.rebase` settings; untracked files count as dirty (nothing on a dirty tree, FR-60).
- Alternatives: `git pull --ff-only` (a second fetch, configuration-dependent); `git update-ref` (skips the
  working-tree update).

## R3 Open and ended pull requests

- Decision: `read_github` replaces its `pr list --state open --json number` call with one that also asks
  `title,headRefName,baseRefName,isDraft,statusCheckRollup` (limit 100), and adds one
  `pr list --state all --limit 200 --json number,state,headRefName,headRefOid` for the clean-up list. It
  returns them on a `dict` subclass attribute (not printed), so the dashboard's cache of `read_github` covers
  them and the dashboard still calls `gh` at most once a minute.
- Rationale: one extra `gh` call (ADR-0099 accepts the cost); the dashboard needs no change to its reader.
- Alternatives: per-branch `gh pr list --head` (N calls); printing the raw lists under `github` (duplicates
  `work`).

## R4 The clean-up list

- Decision: `clean_merged.plan()` with the ended pull requests, the local branches, no remote branches and
  the worktrees; the section lists `remove_worktree` and `delete_local` entries; nothing is executed.
- Rationale: one rule for the list and the deletion (`af-merge` runs `clean_merged.py --yes`); remote
  branches are not work in progress of this checkout.

## R5 Ahead and behind counts

- Decision: `git rev-list --left-right --count <base>...<branch>` per local branch, base `origin/develop`
  (else `develop`; `main` bases for `hotfix/`), `null` without a base.
- Rationale: works on every supported git (`%(ahead-behind)` needs git 2.41).

## R6 `--brief`

- Decision: a text of short lines built from the document: sync, alarms, work in progress, open pull
  requests, clean-up, bugs, deferred findings, decisions, closed gates, next; the stage only with a closed gate
  whose `blocks` is `stage`, the epic only with `issue-parent-mismatch` or `not-in-roadmap`.
- Rationale: grilling Q2; US-44 formats it for the hooks.

## R7 The policy's levels

- Decision: five `SHOULD` rules; the intro says 001, 004 and 006 become `MUST` once a deterministic check
  exists. The parser allows only the intro before the rules, so that sentence sits in the intro.
- Rationale: ADR-0058 and grilling Q1; `MUST coverage` needs no new check.
