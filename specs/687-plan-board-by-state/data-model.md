# Data model: Plan shows every open item by its live state (#687)

## Contract additions (schema 2, additive; [contracts/dashboard-release.md](contracts/dashboard-release.md))

| Field | Type | Meaning |
|---|---|---|
| `release.tags[]` | `{ tag: string, date: string (UTC) }` | every `v*` tag, oldest first (R1) |
| `merged[].released_in` | `string \| null` | the first tag that contains the merge, or `null` |

## Browser entities (`dashboard/src/domain/board.ts`)

### Card

| Field | Source |
|---|---|
| `kind` | `row` (roadmap item) or `issue` (rowless Bug or Task) |
| `id` | the row's ID, or `#<number>` |
| `type` | `User Story` for `US-`, `Task` for `T-`, the issue's type for a rowless issue |
| `state` | the computed state (`items[].state`, `issues[].state`; ADR-0117) |
| `column` | `boardColumn(state)`: planned, needs-clarification, deferred → `todo`; ready → `defined`; in-progress; in-review; done, dropped → `done` |
| `epic` | `epicsOfRows` for a row; `issues[].epic` for a rowless issue; or none (R3) |
| `horizon` | the row's; the epic row's for a rowless issue; or none |
| `waits` | the `after:` IDs whose state is not `done`, with that state (R8) |
| `merge` | `{ date, released_in }` of its latest `merged[]` entry, or the read's time when live-done (R2, R5) |
| `order` | the epic's roadmap index, then the row's index, rowless issues after their epic's rows by number |

### Board search (Plan's URL)

| Key | Values | Default |
|---|---|---|
| `epic` | epic IDs and `none` for the cards without an epic, several (one value reads as a list; unknown ones dropped) | none chosen: every epic |
| `horizon` | `Now`, `Next`, `Later`, several (one value reads as a list) | none chosen: no filter |
| `type` | `User Story`, `Task`, `Bug`, several (one value reads as a list) | none chosen: no filter |
| `done` | `release`, a tag of `release.tags`, `7`, `30` (an unknown value falls back) | `""`: `release`, or `30` without tags |

### Rules

- A card is shown when the column is not `done`, or when its merge falls in the period (R4).
- A card waits (`waits`, dashed border) only in To do and Defined: a started card waits for nothing.
- A deferred-findings Task (in `github.deferred`, or titled `Deferred review findings of …` when closed) is never a card.
- A rowless issue in `github.deferred` is never a card; the board shows their count.
- Epics are never cards.
- Sort: `done` by merge date, newest first; the other columns by `order`.

### Epic summary (Overview)

| Field | Source |
|---|---|
| `epic` | an epic row |
| `group` | in-progress / planned / done from its computed state (R9) |
| `items` | its rows by `epicsOfRows`, with their states |
| `progress` | done of counted items (without dropped and deferred) |

Overview's search gains `epics`: `in-progress` (default), `planned`, `done`, `all`.
