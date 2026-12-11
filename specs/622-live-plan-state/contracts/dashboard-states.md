# Contract: live states in `dashboard.json` (schema 2, additive) and the module's interface

## `dashboard/dashboard.schema.json`

- `$defs.item`:
  - `required` gains `row_state`;
  - `row_state` is `{ "type": "string" }`;
  - `state` keeps `{ "type": "string" }` with the description "the computed state (FR-001 of spec 622)".
- `$defs.issue`:
  - `required` gains `state` and `signals`;
  - `state` is `{ "type": ["string", "null"] }`;
  - `signals` is `$ref: #/$defs/signals`.
- `$defs.signals`: a closed object with `claim` (array of strings), `branch` (string|null), `pull_requests` (array of
  integers ≥ 1), `stale_claim` (boolean) and `session` (`{"enum": ["running", null]}`). All five are required.
- `$defs.pullRequest`: `required` gains `closes`, an array of integers ≥ 1.

No `schema` bump: products receive the script and the bundle in one sync (spec 620 did the same).

## `scripts/item_state.py`

```text
ITEM_ID, CLOSING, BRANCH_TYPES, WORK_BRANCH, INTAKE          # the mirrors the bot re-exports
Phase(name, resolution, reason, version)                      # frozen dataclass
claimed(issue) -> bool
assignees(issue) -> tuple[str, ...] | None
Facts.of(issues, pulls, branches, released, on_main, first_tag) -> Facts
Facts.issue(number) -> Phase                                  # steps 2–3
Facts.row(row_id, row_state, issue) -> Phase                  # steps 1–3
Facts.shipped(number, why) -> Phase | None
epic_rollup(epic: Phase, items: list[Phase], row_state) -> Phase
board(phase, default) -> str
```

## `dashboard/src/domain/state.ts`

```text
interface IssueFacts { number; state: "open" | "closed"; state_reason; assignees: string[]; labels: string[] }
interface PullFacts { number; state: "open" | "closed"; head: string; body?: string; closes?: number[] }
facts(issues, pulls, branches): Facts
ofIssue(facts, n): Phase
ofRow(facts, rowId, rowState, issue): Phase
epicRollup(epic, items, rowState): Phase
boardState(phase, fallback): string
```

## The live source (FR-54, amended by CR-031)

The source sends one more anonymous request per read, `GET /repos/{owner}/{name}/issues?state=open&per_page=100`,
conditional with its ETag like the others, and counts it in `budget().needed`. A refusal or failure fails the
whole refresh, as today (the read stays atomic).
