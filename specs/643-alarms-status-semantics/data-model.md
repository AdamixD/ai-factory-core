# Data model: Alarms and status semantics (#643)

All additions are in `dashboard.json`, schema 2 (ADR-0062, ADR-0097, ADR-0115 proposed). Field shapes are in
[contracts/dashboard-delivery.md](contracts/dashboard-delivery.md).

## Previous window (`delivery.windows[].previous`)

| Field | Type | Rule |
|---|---|---|
| `start` | UTC time | the window's `start` − the window's `seconds` |
| `end` | UTC time | the window's `start` |
| `seconds` | integer | the window's `seconds` |
| `merges`, `releases` | integer or `null` | as a window, over `(start, end]` |
| `lead_time`, `restore` | `Timed` | as a window (`median`, `n`, `reason`) |
| `change_failure` | as a window | as a window |
| `review` | as a window | as a window |

- `previous` is `null` when the window's `start` is `null` (no release tag). It has no `id`, `release` or `cost`.
- A previous window that reaches before the data keeps the same `null`/`n` rules: a median without a sample is
  `null` with `n = 0`; an unavailable source carries its reason.
- A previous window that starts before the history's first merge (the history does not cover all of it) has
  `merges`, `releases` and every part of `review` `null` (no data, never 0 or a partial count); its medians keep their
  own `n`.

## Measure direction (page, `src/domain/delivery.ts`)

| Measure | Better |
|---|---|
| merges, releases, first-round pass | up |
| lead time, change failure, time to restore, mean rounds, P0/P1 per pull request | down |

Comparison result: `{ kind: "better" | "worse" | "same", change, previous }` or `{ kind: "none", reason, of }`, where
`reason` is one of `no-previous`, `unknown`, `no-sample`, `unavailable` and `of` says whose value is missing
(`current` or `previous`), so the tile names it.

## Severity counts (`github.deferred[].findings`)

| Field | Type | Rule |
|---|---|---|
| `P0`, `P1`, `P2`, `P3` | integer ≥ 0 | rows of the issue body's findings table whose Severity cell is that value |

`findings` is `null` when no row counts; it is absent on `github.bugs` entries and in documents of an older
collector (read as `null`).

## Blocker (page, Overview)

| Field | Values |
|---|---|
| kind | `gate`, `failing`, `collision`, `decisions` |
| tone | `destructive` (gates except `clarification-due`, failing checks) or `warning` (`clarification-due`, collisions, decisions) |
| badge | the tinted `StatusBadge`: "blocks <step>", "Failing", the collision count, the decision count |
| link | the pull request, Work, or the register filtered on `proposed` |

## Sparkline series (page)

One value per day of the window, the days being the 24-hour periods that end at its end (oldest first), and no
series for a window without a merge: merges per day (integer), median lead time of the day's merges (seconds or
`null`).
