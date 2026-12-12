# Data model: Plan shows the live state of each item (#622)

## Phase (`scripts/item_state.py`, `dashboard/src/domain/state.ts`)

| Field | Values | Rule |
|---|---|---|
| `name` | `done`, `ready-for-deployment`, `in-review`, `in-progress`, null | the rule's result; null: the default applies |
| `resolution` | `Done`, `Won't Do`, `Duplicate`, null | set with `done` |
| `reason` | text or null | where a Done comes from (`roadmap row done`, `GitHub state_reason …`) |
| `version` | tag or null | the release of a Done with code (the bot only) |

### The rule, in order (FR-001; ADR-0081, ADR-0094, ADR-0109)

1. **Row Done rules**:
   - a `dropped` row → done, Won't Do;
   - a `T-` or `E` row `done` → the Task's merged work: ready for deployment, or done with its version; otherwise
     done without code.
2. **Closed issue**:
   - `state_reason` `not_planned` or `duplicate` → done, with that resolution;
   - otherwise the issue's merged work, as in 1, or done.
3. **Open issue**:
   - an open pull request linked by its head `<type>/<N>-…` or by a closing keyword (a draft too) → in review;
   - else a work branch `<type>/<N>-…` (local or origin) or a claim (an assignee, not on an intake issue) → in
     progress;
   - else null.
4. **Row default** (null): the row's state. A `done` row whose issue is still open gives in-progress.
5. **Epic roll-up**:
   - an epic that is not done, whose items are all done → done ("every item of the Epic done");
   - an epic row `done` with an item ready for deployment → ready for deployment.

## Board word (`item_state.board`, `state.ts` `boardState`)

| Phase | Board word |
|---|---|
| done, Won't Do or Duplicate | `dropped` |
| done (Done), ready-for-deployment | `done` |
| in-review | `in-review` |
| in-progress | `in-progress` |
| null | the default: the row's state; `ready` for an issue as its own item |

Jira's state maps to the board column as follows: Approved Backlog → planned, To Do → ready, In Progress →
in-progress, In Review → in-review, Ready for Deployment and Done → done. The column of a board word is
`boardColumn`: `needs-clarification` and `deferred` → planned, `dropped` → done.

## Contract (`dashboard.json`, schema 2, additive)

### `items[]` (changed)

| Field | Change |
|---|---|
| `state` | **now computed**: the board word of the row's phase (the row's state when no rule applies, or without GitHub) |
| `row_state` | **new**: the State cell of the row on `develop` |

### `issues[]` (spec 620; new fields)

| Field | Type | Rule |
|---|---|---|
| `state` | board word or null | the issue as an item of its own (the Bug rule, default `ready`); null for an intake issue or when GitHub was not read |
| `signals` | Signals | why it is in its state |

**Signals** (closed object):

| Field | Type | Rule |
|---|---|---|
| `claim` | string[] | the assignee logins in GitHub's order; `[]` for an intake issue |
| `branch` | string or null | the first work branch `<type>/<N>-…` (sorted, origin's name without `origin/`) |
| `pull_requests` | integer[] | the open pull requests linked to the issue (head or closing keyword), ascending |
| `stale_claim` | boolean | the status document has a `stale-claim` warning for `#N` |
| `session` | `"running"` or null | local only: a worktree brief names the issue and has no report |

### `github.pull_requests[]` (new field)

| Field | Type | Rule |
|---|---|---|
| `closes` | integer[] | issues named by `Closes/Fixes/Resolves #N` in the body, ascending; `[]` without a body |

## Live overlay (app only)

`Overlay.issues`: `{ open: { number, assignees: string[], intake: boolean }[]; cut: boolean } | null`. A full page
(100 entries, pull requests included) is cut.

`applyOverlay` recomputes `items[].state`, `issues[].state` and `issues[].signals.{claim, pull_requests}` from:
- the snapshot's facts;
- the live open pull requests (`issueOfBranch(branch)` ∪ `closes`);
- the live claims.

An issue that the snapshot shows open (`state` not `done`/`dropped`) but an uncut live list does not hold
becomes closed (Done). `branch`, `stale_claim` and `session` stay as in the snapshot.

## Plan cards (app only)

- **Row card**: every `items[]` entry that is not an epic, in its horizon, in the column of its `state`. Its
  signals are those of `issues[]` for its `issue`.
- **Issue card**: every `issues[]` entry with type `Bug` or `Task` whose number is no row's issue and whose `state`
  is open (not `done`/`dropped`/null). Its horizon is the horizon of the row of `epic.id`, or Now.
- **Current epics**: the `items[]` epics with `state == "in-progress"`, in document order. When there is none, the
  first Now epic.
