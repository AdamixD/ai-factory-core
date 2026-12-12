# Research: Plan shows every open item by its live state (#687)

## R1 – The release data in the contract, and why no ADR

- **Decision**: `release.tags` lists every `v*` tag with the date of the commit it names, oldest first, as
  `read_tags()` already reads them for Delivery. Each `merged[]` entry gets `released_in`: the first tag, by that
  date, whose history contains the entry's commit, or `null`. It is computed with one `git rev-list <tag> --not
  <earlier tags>` per tag. Each commit that a tag's list holds gets that tag.
- **Rationale**: Containment is what `release.latest` and `release.since` already use (ADR-0060: the release merges
  `develop` into `main` and tags `main`). Dates mislead on core: the `v0.3.x` fixes were tagged beside `develop`. The
  fields are additive in schema 2 (ADR-0062 allows additive fields without a version bump, as CR-030 and CR-031 did).
  The decision of *what* Plan shows is FR-33's (CR-033). *How* the contract carries it is a detail of ADR-0062, so no
  ADR is needed (maintainer, 2026-12-12).
- **Alternatives**:
  - `items[].released_in` on rows only. Rejected: rowless Bugs and Tasks need it too, and US-56 needs it per merge.
  - Dates against tag dates. Rejected: wrong across the `v0.3.x` line.
  - `git tag --contains` per commit. Rejected: one call per merge (280 on core) against one per tag (11).

## R2 – An item's merge

- **Decision**: An item's merge is the latest `merged[]` entry whose `issue` is the item's issue. For a rowless issue,
  it is the latest entry citing its number. An item without an issue, or one no entry cites, has no merge. It shows in
  no Done period, unless the live layer made it done (R5).
- **Rationale**: `merged[]` holds every merged pull request on the integration branch, with the issue from its
  Conventional Commits subject (NFR-13). The pull request that closes an item cites its issue.
- **Alternative**: `items[].pull_requests`. Rejected: it lists open and merged pull requests by `Closes`, so it would
  need a second join.

## R3 – An item's epic and horizon

- **Decision**: A row's epic is the last epic row above it in the same horizon block. This is the rule of the
  collector (`factory_dashboard.py`, spec 620) and of `restate` in `state.ts`. One helper, `epicsOfRows`, computes it
  for Plan and for Overview. A rowless Bug or Task takes its owning epic from spec 620's `issues[].epic`, and the
  horizon of that epic's row. Without an epic, a card's label is "No epic", it sorts last, and it matches only the
  empty horizon filter.
- **Rationale**: It reuses the mapping that every other page shows, so labels agree.

## R4 – The Done period

- **Decision**:
  - `release` (the default when a tag exists): the merge's `released_in` is `null`.
  - `vX`: `released_in` is `null` or a tag dated after `vX`.
  - `7` and `30`: the merge date is within the last N days of `generated.at`. The document's time is used, not the
    viewer's clock, so a snapshot reads the same later.
  - An unknown value in the URL falls back to the default. Without tags the default is `30`, and `release` and `vX`
    are not offered.
- **Rationale**: "Since the latest release" then equals `release.since`, which Overview already shows.

## R5 – Live layer

- **Decision**: The board reads the restated document (US-55), so a refresh moves cards between columns. `restate`
  marks an issue it saw closed since the snapshot (`closed_live`, browser only); its row or rowless card counts as
  merged at the document's time, over any older merge, and shows under `release`, `vX`, `7` and `30`. A row done in
  the snapshot without a merge shows in no period.
- **Rationale**: Hiding just-merged work would repeat the defect this story fixes.

## R6 – Hidden deferred findings

- **Decision**: A rowless issue whose number is in `github.deferred` (the open ones), or whose title starts with the
  collector's `DEFERRED_PREFIX` (a closed one a merge cites), gets no card. The board counts the open ones, "n
  deferred-findings Tasks are not shown", linking to the Findings register (`/findings`). With none, nothing shows.
- **Rationale**: `github.deferred` is the collector's list by `DEFERRED_PREFIX` (scripts/ci/check_consistency.py), but
  it holds the open issues only; a closed deferred-findings Task cited by a merge would reach Done, so the browser
  matches the same prefix too (review round 1, R1-1).

## R7 – Controls

- **Decision**:
  - Epic, horizon and type are the catalogue's faceted filters (`components/blocks/data-table/faceted-filter`):
    the chosen values show as badges, none chosen shows every card, and a Reset appears while any filters
    (UX-FILTER-02, review round 1). With a filter active an empty column says so, and a board with no match shows the
    catalogue's `NoResults` with "Clear filters" (UX-STATE-02).
  - The Done period is a Select in the Done column's header.
  - Every filter is kept in the URL.
  - Overview's epic-state filter is a single toggle group: In progress (default), Planned, Done, All. It is kept in
    Overview's search as `epics`.
  - The epic's expansion uses the catalogue's Collapsible. Its progress uses the catalogue's Progress, with its
    numbers as text beside it.
- **Rationale**: Catalogue parts only (FR-20). Each control has a visible label. A toggle group is keyboard operable.

## R8 – Waits for

- **Decision**: On a card in To do or Defined, for each `after:` ID whose item's computed state is not `done`, the card shows "Waits for <ID> (<state
  word>)". The card gets the token class `border-dashed`. A `dropped` predecessor still blocks.
- **Rationale**: This follows the roadmap format ("IDs that must be `done` first") and the maintainer's answer. A
  dashed border is a mark, not a tint, so it is not an exception in the colour budget of ADR-0113.

## R9 – Overview's epic states

- **Decision**: In the epic-state filter:
  - In progress: an epic whose computed state is `in-progress` or `in-review`.
  - Planned: `planned`, `ready` or `needs-clarification`.
  - Done: `done`.
  - All: every epic, `deferred` and `dropped` included.
  - The order is the roadmap's.
- An epic's progress counts its items by their computed state, without `dropped` and `deferred` items.
- **Rationale**: These are the board's words. `stageProgress` used the same exclusions.
