# Contract: the managed workflow `tracker-sync` per event (#619)

Source `stacks/common/managed/tracker-sync.yml`; core's copy `.github/workflows/tracker-sync.yml` is generated.

| Event | Job `profile` | Job `jira` (group `tracker-sync`, token) | Job `relay` (no secret) | Counted by the merge train |
|---|---|---|---|---|
| `push` to `develop` or `main` | skipped | skipped | checks out the pushed commit, reads its profile; `jira` → dispatch mode `project` on the pushed branch | yes |
| `pull_request` (opened, reopened, ready_for_review, closed), from the repository, not Dependabot | skipped | skipped | checks out `develop`, reads its profile; `jira` → dispatch mode `project` on `develop` | yes (on the pull request's head) |
| `pull_request` from a fork or Dependabot | skipped | skipped | skipped | yes |
| `issues` (opened, assigned, unassigned, closed, reopened) | runs | `jira` → mode `project` | skipped | no |
| `schedule` | runs | `jira` → mode `full` | skipped | no |
| `workflow_dispatch` | runs | `jira` → its `mode`, `dry-run` | skipped | only on a commit without push runs (spec 327) |

Relay dispatch step (both events):

- Input (env only): `GH_TOKEN` (`github.token`), `REPOSITORY`, `TARGET` (`develop` for a pull request, else
  `github.ref_name`).
- Overlay off (`--print-tracker` ≠ `jira`): prints `external-tracker: <value> on <TARGET> – the overlay is off,
  nothing is dispatched`, exit 0, no `gh` call.
- Overlay on: `gh workflow run tracker-sync.yml --repo <REPOSITORY> --ref <TARGET> -f mode=project -f dry-run=false`
  up to 3 times; after a failure that is not the last: `::warning` and `sleep 10`; success prints `dispatched
  tracker-sync in mode project on <TARGET>`, exit 0; three failures: `::error`, exit 1.

Invariants: exactly one `concurrency:` (job `jira`, `cancel-in-progress: false`); exactly one `secrets.` and one
`environment:` (job `jira`); writes only `issues` (job `jira`) and `actions` (job `relay`); no
`pull_request_target`.
