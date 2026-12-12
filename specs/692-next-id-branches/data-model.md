# Data Model: next_id.py places and taken IDs (#692)

## Place

Where an ID was found.

| Field | Meaning |
|---|---|
| key | the branch name; `#N` for a cross-repository pull request; the base ref for the base |
| label | the key, `<branch> (#N)` when the branch has an open pull request, `working tree` for the current branch |
| heads | commits in the clone it was read at (none for a head read through GitHub) |

Sources and their keys: the base (`origin/develop`); the working tree (current branch); a local branch; another
worktree (its branch); an open pull request (its head branch); a remote branch. Places with the same key are one
place (a local branch, its pushed copy, its pull request and its worktree).

Skipped: `develop`, `main`, `HEAD`; branches merged into the base; local branches whose upstream is gone and their
worktrees; detached worktrees other than the current one; worktrees whose directory is missing or whose files cannot
be read (a warning). A worktree on `develop`, `main` or a branch at the base's tip counts with its files: the skips of
merged branches concern commits.

## Taken ID

| Field | Meaning |
|---|---|
| id | the label (`ADR-0119`, `CR-033`, `T-110`) |
| on | the labels of the places holding it, in reading order |
| clash | true when the places form more than one piece of work |

Only IDs above the base's highest of their kind are taken IDs. Two places are one piece of work when the commit they
share – the same head, or the merge base of a head of each – holds the ID.
