# Research: Owning item and epic on every issue and pull request (#620)

## R1. Where the parents come from

- **Decision**: Extend the existing read of every issue (`read_all_issues`: `gh issue list --state all --limit
  1000`) with the fields `parent` and `title`. Fallback chain on an older `gh`: `number,createdAt,issueType,parent,
  title` → `number,createdAt,issueType` (today's) → `number,createdAt`.
- **Rationale**: No new GitHub request (SC-004). `gh` 2.103 answers `--json parent` on `issue list` (checked on
  core, 2026-12-11: `parent.number` of #637 is 379); `scripts/factory_status.py` already reads `--json parent`
  on `issue view`.
- **Alternatives considered**: one `gh issue view` per issue (hundreds of requests, rejected); the GraphQL
  `subIssues` of each epic (a second query shape and pagination per epic, rejected); the roadmap's position of a
  row under its epic row (not a rule of the roadmap format, and silent for a rowless Bug, rejected).

## R2. Which issues the list holds

- **Decision**: Every open issue (the open list, 200), every issue a roadmap row, an open pull request or a merged
  pull request names, and every ancestor of those through `parent` that the read of all issues knows. Sorted by
  number.
- **Rationale**: The live layer needs open issues (a new pull request usually names an open issue); the tables
  need the issues their pull requests name; the epic needs the ancestors. Closed issues no one names add size
  and nothing else.
- **Alternatives considered**: every issue of the read (≈640 on core, about twice the size); only the named ones
  (a live pull request of an open issue no one named yet would show "next snapshot" without need).

## R3. The owner rule lives in Python

- **Decision**: `issue_owners()` in `scripts/factory_dashboard.py` computes each listed issue's `item` and `epic`;
  the app only looks them up (a `Map` by number, built once per document).
- **Rationale**: FR-33 / ADR-0097: the contract computes, the app renders; the live layer has no parents, so it
  cannot compute the rule anyway. One implementation, tested in Python.
- **Alternatives considered**: computing in TypeScript from `type` and `parent` (two copies of the rule and a
  parity test, rejected).

## R4. Two columns and the catalogue's filter

- **Decision**: Two adjacent columns "Item" and "Epic" (maintainer, 2026-12-11), each a `textColumn` with the
  `oneOf` filter function, so the catalogue's faceted filter filters its own column. No catalogue change.
- **Rationale**: `DataTable` maps a filter name to the column of that id; a hidden column would need a catalogue
  change that reaches every product.

## R5. A single value in the URL and a known value without rows

- **Decision**: The Work and Delivery URL states wrap `tableSearch`: a string `item` or `epic` becomes a
  one-element array before the schema parses it. The filter's options are the values of the rows plus every URL
  value the dashboard knows (a roadmap item or epic ID, or `#N` of a listed issue), so `?item=US-18` with no rows
  keeps the choice and shows the empty state. An unknown value is not an option, and `DataTable` drops it
  (UX-FILTER-01).
- **Rationale**: TanStack Router writes arrays as JSON (`?item=%5B%22US-18%22%5D`); a hand-written link
  `?item=US-18` parses as a string, which `z.array` would reject. The catalogue's `filterValues` keeps only
  values among the options, so the known URL value must be an option.
- **Alternatives considered**: options of every roadmap row (≈100 entries in a menu without search, rejected at
  grilling).

## R6. Live pull requests

- **Decision**: A live pull request's owner is looked up in the snapshot's `issues` by its branch's issue; a
  number not in the list shows "–, next snapshot" (`t.source.nextSnapshot`) in both columns; a pull request
  without an issue shows "–". The existing `item` field of a pull request keeps its meaning (the row of the
  branch's issue) for the collisions and the graph.
- **Rationale**: ADR-0084's pattern for what only the next snapshot knows; FR-005 (no field changes meaning).

## R7. Size

- **Decision**: Measured on core's build (quickstart, step 5); the bound is SC-004 (< 150 KB more).
- **Rationale**: Titles are the bulk; they give a rowless item its accessible name.
- **Measured** (2026-12-11, core at `b3ca40d6`, `python3 scripts/factory_dashboard.py --json --mode snapshot` with `gh`):
  `issues` holds 323 issues, 58,619 bytes compact and 92,033 bytes indented, so the document grows by less than
  150 KB (SC-004); the build made no extra GitHub request (`parent,title` ride on the delivery's `gh issue list`).
  #619 has the item `#619` and the epic E8, and #620 has the item T-95 and the epic E9. 103 older issues have no
  Epic ancestor.
