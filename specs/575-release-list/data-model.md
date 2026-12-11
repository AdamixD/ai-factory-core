# Data model: Every change since the latest release on Overview (#575)

## `release` in `dashboard.json` (schema 2)

| Field | Type | Meaning | Change |
|---|---|---|---|
| `latest` | object or null | the newest `v*` tag: `tag`, `date`, `sha` | unchanged |
| `since` | array of `change` | the changes of the integration branch the tag does not contain (with no tag: every change), newest first, at most 1,000 with a tag and 100 without one | the cap with a tag rises from 100 to 1,000 |
| `since_total` | integer ≥ 0 | the number of those changes, whatever the cap | **new**, required |

Rules:
- `len(since) == min(since_total, cap)`, where cap is 1,000 with a tag and 100 without one.
- `since_total == 0` exactly when `since` is empty.
- An integration branch that does not resolve: `latest: null`, `since: []`, `since_total: 0`.

`change` is unchanged: `date`, `issue`, `pull_request`, `sha`, `subject`, `type`.

## Overview's release row (application only)

| Field | From | Note |
|---|---|---|
| `id` | `change.sha`, or `<sha>-<index>` when an earlier row has that short SHA | row id: unique even when two 7-character SHAs of up to 1,000 changes collide |
| `subject` | `change.subject` | naming column, searched |
| `type` | `change.type ?? "-"` | `-` is "No type" |
| `pull_request` | `change.pull_request` | link or "–" |
| `date` | `change.date` | ISO date, sortable |
