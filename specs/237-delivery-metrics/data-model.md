# Data model: the `delivery` part of `dashboard.json` (spec 237)

`dashboard.json` schema **2** = schema 1 plus the required key `delivery` (ADR-0097). Every object is closed
(`additionalProperties: false`), as the rest of the contract. Times are UTC ISO 8601 with `Z` and whole seconds;
durations are whole seconds. `null` means unknown; a count is never `null` when its source was read.

```json
"delivery": {
  "sources": {
    "pull_requests": {"available": true, "reason": null, "truncated": false},
    "issues": {"available": true, "reason": null, "typed": true},
    "runs": {"available": false, "reason": "HTTP 403: Resource not accessible by integration", "oldest": null}
  },
  "pull_requests": ["<fact record>", "…"],
  "windows": ["<window release>", "<window 30>", "<window 90>"]
}
```

## Sources

| Key | Read from | Meaning |
|---|---|---|
| `pull_requests` | `gh api graphql`: the newest 300 pull requests into the integration branch, open and merged | `truncated` when there are more |
| `issues` | `gh issue list --state all --limit 1000 --json number,createdAt,issueType` (without `issueType` if the gh has no issue types: `typed: false`, so no Bug is known) | issue opening times, Bugs |
| `runs` | `gh run list --status <s> --limit 1000 --json headBranch,event,createdAt` for `failure`, `timed_out`, `startup_failure` | `oldest`: the oldest listed run when a list hit its limit, else `null` |

Offline, or when a read fails, `available` is `false` with the reason (`offline` offline); every measure that
needs that source is then `null` and carries the reason.

## Fact record (`delivery.pull_requests[]`, sorted by number)

| Field | Type | Rule |
|---|---|---|
| `number` | int | the pull request |
| `state` | `merged` \| `open` | merged: a squash commit `… (#n)` of the integration branch; open: `github.pull_requests` |
| `title` | string | the squash subject, or the open pull request's title |
| `type` | string \| null | the Conventional Commits type of the subject or title |
| `issue`, `item` | int \| null, string \| null | the subject's issue (open: the branch's) and the roadmap item naming it |
| `path` | `full` \| `lean` \| null | full when a spec directory belongs to it; lean when its squash body or description has a `Review:` line and no spec; else null |
| `spec` | string \| null | the spec directory it added (merged), or its `spec` (open) |
| `times` | object | `issue_opened`, `first_commit`, `opened`, `merged`: string \| null each (merged from git; the others from GitHub) |
| `merge_sha` | string \| null | short SHA of the squash commit |
| `size` | object \| null | `files`, `additions`, `deletions` (merged: `git --numstat` of the squash commit, binary files count as files only; open: GitHub) |
| `tasks` | object \| null | `done`, `total` of the spec's `tasks.md` |
| `review` | object | below |
| `failed_runs` | int \| null | failed runs before the merge (open: so far); null when `runs` is unavailable, the pull request merged more than 90 days before `generated.at`, or before `sources.runs.oldest` |
| `usage` | object | below |

### `review`

| Field | Rule |
|---|---|
| `source` | `record` (`review.md`), `line` (the last `Review:` line of the squash body, `LEAN_REVIEW` of `check_review_record.py`), `comment` (an open pull request's `af-review` comment) or `null` |
| `rounds` | the record's rounds (`number`, `date`, `verdict`, `findings` P0–P3) – the shape of `specs[].review`; `[]` otherwise |
| `last` | `{round, verdict}` of the last round, or `null` |
| `first_pass` | bool \| null: record – round 1's verdict is `pass` or `pass with remarks`; line or comment – the last round is 1 and passing; null without a round |
| `findings` | `{P0, P1, P2, P3}` \| null: distinct findings of the record (rows whose status is `carried: …` are repeats and not counted); null unless `source` is `record` |

### `usage`

| Field | Rule |
|---|---|
| `source` | `record` (a valid `specs/<spec>/usage.json`), `line` (a `Usage:` line with segments) or `null` |
| `reason` | why there is no data, when `source` is null: `no record`, `the record is invalid: <first problem>`, `Usage: unknown (<statuses>)`, … |
| `head`, `measured_at` | the record's head (short) and time; null for a line |
| `tools` | per measured tool (record: every tool) `{tool, status, models[], tokens, requests, active_seconds, waiting_seconds, unattributed_seconds}`; `tokens` is input + output + cache read + cache write of the attributed `totals.all`, null if any is null; `unattributed_seconds` is the unattributed part's active seconds, `0` when it has no session |
| `steps` | record: the six steps `{step, at, source, seconds}`; `seconds` runs from `at` to the next non-null `at`, the last one to the merge (open: to `measured_at`), null when `at` is null; a line: `null` |

A line's durations have minute precision (`2h10m` → 7800 s); `unknown` → null.

## Window (`delivery.windows[]`, in the order `release`, `30`, `90`)

| Field | Rule |
|---|---|
| `id` | `release` \| `30` \| `90` |
| `start`, `end` | `end` = `generated.at`; `start` = the latest release tag's date, or `end` − 30 / 90 days; `release` without a tag: `start` null and every count null |
| `seconds` | `end − start` (null without a start); the application derives "per week" |
| `merges` | merged pull requests with a merge time in (start, end] |
| `releases` | `v*` tags with a date in (start, end] |
| `lead_time` | `{median, n, reason}`: GitHub opened → merged over the window's merges with both times |
| `change_failure` | `{bugs, features, reason}`: Bugs opened in the window; `feat` merges in the window |
| `restore` | `{median, n, reason}`: Bug opened → the first `fix`/`hotfix` merge naming it, over those merged in the window |
| `review` | `{first_pass: {passed, n}, rounds: {total, n}, findings: {P0, P1, n}}` over the window's merges with a review (`findings` only `source: record`) |

`median`: the middle value of the sorted sample, or the floor of the mean of the two middle values; `null` when
`n` is 0. `reason` is the unavailable source's reason, else null.
