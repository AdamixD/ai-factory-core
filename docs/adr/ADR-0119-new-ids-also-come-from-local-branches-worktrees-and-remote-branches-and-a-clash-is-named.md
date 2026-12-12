---
status: proposed
date: 2026-12-12
decision-date:
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0069
---
# ADR-0119 New IDs also come from local branches, worktrees and remote branches, and a clash is named

## Context and Problem Statement
ADR-0069 made `scripts/next_id.py` read `origin/develop`, the working tree and the heads of open pull requests,
and said a branch not pushed yet is invisible: with parallel sessions, the coordinator allocates its IDs. On
2026-12-12 sessions ran in sibling worktrees of one clone and took the same numbers twice (T-107 #692):
- US-55 (#622) committed ADR-0117 and CR-031 on its branch at 08:13 (`13b938c4`) and opened #680 at 09:40;
- Bug #673 took ADR-0117 and CR-031 at 08:33 (`fdad837e`) and had to renumber them at 08:38 (`ceaaa1a5`);
- ADR-0115 was taken by T-100 and by the Bug as well.

The first branch was readable in the clone the whole time: it lived in a worktree next to the second session's.
Which places count as taking an ID, and how does a session learn that its number is also taken elsewhere?

## Decision Drivers
- A clash is cheapest to avoid before the pull request (ADR-0069); CI `Document IDs` and union merge (ADR-0003)
  stay the last line.
- Parallel sessions run in worktrees of one clone (af-orchestrate, the desktop app), mostly before they push.
- The script stays read-only, usable offline and a managed file for products.
- Finished and abandoned branches must not hold numbers for ever: core's clone keeps dozens.

## Considered Options
1. Read every local branch, every other worktree (its files, committed or not) and the remote branches; list
   the IDs above the base with their places, and warn when separate work holds one ID.
2. Read the remote branches only (`git ls-remote`, or GitHub's branch list).
3. A reservation file or issue comment that a session writes when it takes an ID.
4. Keep ADR-0069: the coordinator allocates every ID of parallel sessions.

## Decision Outcome
Chosen option: "1", because it covers the case of 2026-12-12 with what the clone already holds, without a new
record to keep (the coordinator as PO proxy at the feature grilling of T-107, 2026-12-12, "yes" to all).

- **Sources.** Besides `origin/develop`, this working tree and open pull request heads, `next_id.py` reads every
  local branch, every other worktree of the clone (its files, uncommitted ones too) and every remote branch:
  GitHub's live list (`gh api …/branches`) online, the fetched `refs/remotes/origin/*` offline or when GitHub
  cannot be read. A branch counts the ADR files and register rows it changes against the base, read in the
  clone when its head is there and through GitHub otherwise.
- **Skips.** `develop`, `main`, branches merged into the base, local branches whose upstream is gone (their pull
  request ended) and their worktrees, and detached worktrees other than the current one. Any other worktree counts
  with its files, on whatever branch (a fresh session's branch sits at the `develop` tip); it is read only by its
  register paths, never locked or changed, and one that cannot be read is skipped with a warning.
- **Output.** Per kind, the next ID as before, then every ID above the base's highest with its places (the branch,
  `<branch> (#N)` when it has an open pull request, `working tree`). Places whose shared commit holds an ID (the
  same head, or their merge base: a branch made from another) are one piece of work; an ID held by separate work
  is a warning on stderr and a `clash:` line that opens the output: all but one renumber before merging. The exit
  code stays 0.
- **Allocation.** The skills that take IDs fetch with `--prune` first and act on a clash warning. The coordinator
  still allocates the IDs of sessions it starts at the same moment, because the window between running the script
  and writing the row stays open. A clone on another machine is visible once it pushes.

### Consequences
- Good: the case of 2026-12-12 gives a different number on the first try; a clash that still happens is named
  with its places before the pull request.
- Good: no new file or comment to keep in step; the script stays read-only and offline-capable.
- Bad: a branch abandoned without deleting it holds its numbers until it is deleted, merged or its upstream
  disappears; the output names it, so it can be cleaned up (`scripts/clean_merged.py`).
- Bad: offline, a remote branch deleted on GitHub but not pruned here still counts until `git fetch --prune`.
- Neutral: a run reads about one `git diff` per unmerged branch (1.7 s on core's clone).

### Confirmation
- `scripts/tests/test_next_id.py`: an unpushed local branch, another worktree's uncommitted file, live and fetched
  remote branches, an unreadable remote head, ended branches and detached worktrees skipped, the clash and the
  no-clash cases, a pull request head read in the clone.
- Spec 692 (`specs/692-next-id-branches/`), SC-001: the 2026-12-12 case replayed.

## Pros and Cons of the Options

### 1. Branches, worktrees and remote branches, with clashes named
- Good: covers committed and uncommitted work in the clone and pushed work elsewhere; needs no new record.
- Bad: stale branches hold numbers until cleaned up; the moment between reading and writing stays open.

### 2. Remote branches only
- Good: simple; one list.
- Bad: misses the case of 2026-12-12: the branch had not been pushed.

### 3. A reservation record
- Good: closes the window between reading and writing.
- Bad: a new shared record that every session must write and clean up, online only; a forgotten reservation
  holds a number as an abandoned branch does.

### 4. The coordinator allocates every ID
- Good: no code change.
- Bad: depends on every session asking; it did not prevent 2026-12-12, where a Bug session took its numbers itself.

## More Information
- Related: ADR-0069 (refined), ADR-0003 (union merge, CI `Document IDs`), ADR-0100 (workers and the lead's
  allocation), T-107 #692, spec 692.
