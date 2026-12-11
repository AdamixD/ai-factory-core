# Data model: A tracker-sync push run only relays (#619)

No stored data changes. The feature classifies workflow runs of `tracker-sync`:

| Run kind | Events | Jobs that run | Report artifact | Joins group `tracker-sync` | Merge train counts it |
|---|---|---|---|---|---|
| Relay run | `push`, `pull_request` | `relay` | none | never | yes |
| Bot run | `issues`, `schedule`, `workflow_dispatch` | `profile`, `jira` (with the overlay) | `tracker-sync-report` | job `jira` | no (dispatch: only on a commit with no push runs) |

State of a bot run in the group: queued → pending (at most one; a newer run cancels it: conclusion `cancelled`, no
report) → in progress (never cancelled by the group) → completed (`success`, or `failure` with an alarm or an
error; a report either way).

Rule for the reader (`tracker_read.read_report`): the newest completed bot run whose conclusion is not
`cancelled`.
