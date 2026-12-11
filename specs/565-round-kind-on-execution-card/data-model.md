# Data model: a round of a review record in `dashboard.json`

The object of `specs[].review[]` and `delivery.pull_requests[].review.rounds[]` (the `round` definition of
`dashboard/dashboard.schema.json`). Fields marked new are added by this feature; all are always written.

| Field | Type | Source in `review.md` | Notes |
|---|---|---|---|
| `number` | integer ≥ 1 | `## Round N – …` | the heading number (unchanged) |
| `date` | string | heading | unchanged |
| `sha` | string | heading | the reviewed commit (unchanged; now shown) |
| `verdict` | string or null | `Verdict:` | unchanged |
| `axes` | string[] | `Axes:` | unchanged |
| `findings` | {P0..P3: integer} | findings table | unchanged |
| `review` (new) | integer ≥ 1 or null | `counts()` | the round's number among review rounds; null for a technical round |
| `kind` (new) | `"ci"`, `"base merge"`, `"technical"` or null | `Kind:` | null: a review round; `technical`: a `Kind:` line in a form `KIND` rejects |
| `reason` (new) | string or null | `Kind: technical – <kind>: <reason>` | verbatim; null for a review round or an unrecognised form |
| `scope` (new) | string or null | `Scope:` | verbatim (`narrow` today); null when absent or empty |
| `escalated` (new) | string or null | `Escalated:` | verbatim, in the maintainer's language (ADR-0037); null when absent or empty |

## Rules

- A round is technical exactly when it has a `Kind:` line (`Round.technical`, ADR-0071), so `review` is null
  exactly when `kind` is not null.
- For the last round, `review` (or the last non-null `review` before it) equals `review.last.round` of the
  pull request on the record path (#564).
- The application reads a missing new field (a document written before this feature) as null: such a round is a
  review round numbered by its heading.
