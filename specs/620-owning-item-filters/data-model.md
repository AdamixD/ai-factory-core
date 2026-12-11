# Data model: Owning item and epic (#620)

## Issue (`issues[]`, new top-level list of `dashboard.json`, schema 2)

| Field | Type | Rule |
|---|---|---|
| `number` | integer ≥ 1 | the GitHub issue; unique in the list; the list is sorted by it |
| `title` | string | GitHub's title; a row's title when GitHub did not give one; `""` when neither is known |
| `type` | `"Epic"`, `"User Story"`, `"Task"`, `"Bug"`, another type name, or null | GitHub's issue type; null when unknown (no `gh` types, GitHub unavailable) |
| `parent` | integer or null | GitHub's sub-issue parent; null when none or unknown |
| `item` | Ref | the owning item (FR-002); never null |
| `epic` | Ref or null | the epic (FR-003); null when no Epic is reached |

**Ref**: `{"id": string | null, "issue": integer}`, closed. `id` is the roadmap row's ID (`US-18`, `T-95`, `E8`)
when the issue is a row's issue, else null; `issue` is the issue's number. The app labels a ref `id ?? "#" +
issue` and links it to `<repository>/issues/<issue>`.

### Which issues are listed

The union of: the open issues read (`github` part, up to 200); every roadmap row's issue; every open pull
request's `issue`; every merged change's `issue` (`merged[]`); and, repeatedly, the `parent` of a listed issue
when the read of all issues knows it.

### The owner rule

- `rows`: roadmap rows that are not epics, by issue; `epic_rows`: epic rows, by issue.
- `item(n)` = `rows[n]` or `epic_rows[n]` when one exists (an epic's own issue is its item); else `rows[parent(n)]` when `parent(n)` exists and is a key of `rows`;
  else `{id: null, issue: n}`.
- `epic(n)` = the first `m` of the chain `n, parent(n), parent(parent(n)), …` (stopping at an unknown or already
  seen number) whose type is `Epic` or that is a key of `epic_rows`; as `{id: epic_rows[m].id or null, issue: m}`;
  null when none.

Without GitHub (offline, `gh` missing or failing, no types), `type` and `parent` are null: `item` still follows
the roadmap and `epic` is null unless the issue is an epic row's issue itself.

## Unchanged

`github.pull_requests[].issue`, `.item`, `delivery.pull_requests[].issue`, `.item` and `merged[].issue` keep their
meaning. The app reaches a pull request's owner through its `issue`.

## App-side derived values (not in the document)

- `Owner`: `{ item: Ref, epic: Ref | null }` of an issue in the list; `"pending"` for a live pull request whose
  issue is not listed; `null` for a pull request without an issue.
- Filter value of a Ref: its label (`US-18`, `#619`, `E8`, `#534`).
- Known filter values: the IDs of every roadmap row (items and epics) and `#N` of every listed issue.
