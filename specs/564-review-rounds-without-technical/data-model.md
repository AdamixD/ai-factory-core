# Data model: Delivery's mean review rounds without technical rounds

No field is added, renamed or removed; the contract's `schema` stays 2. One value changes meaning.

## Review round (of `review.md`, parsed by `check_review_record.rounds`)

| Attribute | Meaning |
|---|---|
| heading number | `## Round <n>` – every round, technical ones included |
| technical | the round has a `Kind:` line (ADR-0071), well-formed or not |

## `factReview` (a pull request's review fact, `dashboard.json` → `delivery.pull_requests[].review`)

| Field | Before | After |
|---|---|---|
| `rounds[]` | every round with its heading `number`, date, SHA, axes, verdict, P0–P3 | unchanged |
| `last.round`, source `record` | heading number of the last round | review rounds up to and including the last round; technical rounds not counted (≥ 1: round 1 is a review round) |
| `last.round`, source `line` | the `Review:` line's round | unchanged (ADR-0071: every round counts on the lean path) |
| `last.round`, source `comment` | the comment's `round N at` | unchanged; may include technical rounds |
| `last.verdict` | the last round's verdict | unchanged |
| `first_pass` | round 1 passing | unchanged |

## Window review metrics (`delivery.windows[].review.rounds`)

`total` = sum of `last.round` over the merged pull requests of the window with a review; `n` their
number; the mean is `total / n` – unchanged formula, corrected input.

### Example: #553's shape

| Heading | Kind | Review rounds so far |
|---|---|---|
| 1 | review | 1 |
| 2 | review | 2 |
| 3 | review | 3 |
| 4 | technical – ci | 3 |
| 5 | review (escalated) | 4 |

`last.round` = 4 (was 5); `rounds[].number` = 1–5.
