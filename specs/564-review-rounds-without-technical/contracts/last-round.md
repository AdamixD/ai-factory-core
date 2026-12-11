# Contract: `review.last.round` in `dashboard.json`

Producer: `scripts/factory_dashboard.py`. Consumer: the dashboard application (Delivery's mean
review rounds tile and merged pull request list). Schema: `dashboard/dashboard.schema.json`,
`$defs/factReview/properties/last` – shape unchanged (integer ≥ 1, or `last: null`).

| `review.source` | `last.round` is |
|---|---|
| `record` | the number of review rounds of `review.md` up to and including its last round; a round with a `Kind:` line (technical, ADR-0071) is not counted |
| `line` | the round of the description's `Review: round <n> at …` line (lean path: every round counts, ADR-0071) |
| `comment` | the round of the last review comment's `round <n> at` (the heading number of the last round; technical rounds may be included) |

The schema gains a `description` on `last.round` saying this; no field, type or bound changes, so
the contract's `schema` stays 2 and no consumer changes.
