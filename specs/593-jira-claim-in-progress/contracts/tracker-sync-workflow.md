# Contract: the managed workflow `tracker-sync` (events and the relay)

`stacks/common/managed/tracker-sync.yml` → `.github/workflows/tracker-sync.yml` (products by sync, core
by `factory sync` through `managed-copies:`).

## Triggers

| Event | Types | Jobs that run | Mode |
|---|---|---|---|
| `push` | branches `develop`, `main` | profile, jira | `project` |
| `issues` | opened, assigned, unassigned, closed, reopened | profile, jira | `project` |
| `pull_request` | opened, reopened, ready_for_review, closed | relay only | dispatches `project` on `develop` |
| `schedule` | `17 6-16 * * 1-5` | profile, jira | `full` |
| `workflow_dispatch` | inputs `mode`, `dry-run` | profile, jira | the input |

No `pull_request_target`.

## Jobs

| Job | `if` | Permissions | Secrets / Environment | Concurrency |
|---|---|---|---|---|
| `profile` | `github.event_name != 'pull_request'` | workflow default (`contents: read`) | none | none |
| `jira` | `needs.profile.outputs.tracker == 'jira' && github.event_name != 'pull_request'` | `contents: read`, `issues: write`, `pull-requests: read` | `JIRA_TOKEN`, `JIRA_USER`; Environment `jira` | `group: tracker-sync`, `cancel-in-progress: false` |
| `relay` | `github.event_name == 'pull_request' && github.event.pull_request.head.repo.full_name == github.repository && github.actor != 'dependabot[bot]'` | `contents: read`, `actions: write` | none | none |

## Relay steps

1. `actions/checkout` (pinned) with `ref: develop`, `persist-credentials: false`.
2. Run, with `GH_TOKEN: ${{ github.token }}` and `REPOSITORY: ${{ github.repository }}` in `env` only:
   - `tracker="$(python3 scripts/tracker_sync.py --print-tracker)"`;
   - `jira`: `gh workflow run tracker-sync.yml --repo "$REPOSITORY" --ref develop -f mode=project -f dry-run=false`,
     and a line naming the dispatch;
   - otherwise: a line saying the overlay is off and nothing is dispatched.
