# Data model: Jira In Progress from the GitHub claim (#593)

No stored data changes: the register, the ticket property and the report schema of `tracker-sync`
stay as they are. The entities below are read from GitHub.

## Claim

- **Source**: an issue's `assignees` (GitHub REST `GET /issues`, field `assignees[].login`).
- **Holds when**: the issue is open and has at least one assignee; an issue labelled `intake` holds an
  intake claim instead (ADR-0080), which the state rule ignores.
- **Set by**: `create-feature-branch.sh` (`gh issue edit N --add-assignee @me`).
- **Ended by**: closing the issue; `withdraw.py --yes` (assignees removed from the issues it closes); an
  abandonment (`gh issue edit N --remove-assignee @me`). A pause keeps it.
- **Time**: the `created_at` of the latest `assigned` event (`GET /issues/{n}/events`) whose
  `assignee.login` is a current assignee.

## Computed state of an open issue (row issue or Bug issue)

Evaluated in order; the first match wins (ADR-0081, ADR-0094, ADR-0109):

| # | Condition | State |
|---|---|---|
| 1 | the row is `dropped`; a `T-`/`E` row is `done` (its Done rule) | Done / Ready for Deployment |
| 2 | an open pull request of the issue (a draft included) | In Review |
| 3 | a work branch `<type>/<N>-…` on `origin`, or an assignee (not `intake`) | In Progress |
| 4 | a `done` row | In Progress |
| 5 | otherwise | the row's state (`ready` → To Do, `planned`, `deferred`, `needs-clarification` → Approved Backlog, `in-progress` → In Progress); a Bug: To Do |

A closed issue follows the unchanged closed rules (state reason, merged work, tags).

## Drift warning `stale-claim`

| Field | Value |
|---|---|
| `kind` | `stale-claim` |
| `subject` | `#N` |
| `problem` | `assigned to @a[, @b] for <d> working days with no work branch on origin and no pull request` |
| `fix` | `remove the assignee (gh issue edit N --remove-assignee @a) or start the work (core ADR-0109)` |

Listed in `warnings`, never in `drift`. Candidates: open, assigned, not `intake`, not type Epic, not
the issue of an `E` row. Threshold: 5 working days (Monday to Friday dates in UTC after the claim's
date, up to today).
