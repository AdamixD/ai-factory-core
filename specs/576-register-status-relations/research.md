# Research: One-word register statuses and a Relations column

## R1 – The splitter

- **Decision**: `check_doc_ids.cells(line)` splits `line.strip()` on `(?<!\\)\|`, drops the empty
  first and last parts (the outer pipes) and strips each cell; it keeps `\|` in the cell text.
  `check_doc_ids.unescape(text)` turns `\|` into `|` for display. `register_rows`, `check_changes`,
  the cell-count rule and the dashboard import these; `merge_registers.py` keeps its own regex (it is
  the register merge driver, a separate managed file with no import of `scripts/ci/`).
- **Rationale**: one rule for every reader of the two registers (#338's "one parser" extended to the
  cells); the same regex as the merge driver, so the driver and the readers agree on a row's cells.
  Keeping `\|` in `cells()` lets the cell-count rule and the status rule see the cell as written.
- **Alternatives**: importing `merge_registers.cells` (rejected: the driver lives in `scripts/`, the CI
  checks in `scripts/ci/`, and products copy `check_doc_ids.py` beside `check_roadmap.py` without the
  driver's path); a Markdown parser (rejected: standard library only, and GFM's own rule is exactly
  "split on unescaped `|` before inline parsing").

## R2 – A row with a wrong cell count in the contract

- **Decision**: requirement: `id, title, priority, phase = cells[0:4]` (as far as they reach, before
  the last two), `source, status = cells[-2], cells[-1]`, the criterion is the cells in between; a
  change request: `id = cells[0]`, `type, requirements, origin, impact, issue, status = cells[-6:]`, the
  Change the cells in between joined by `|` (found at implement: a test with a `|` in a Change code span
  showed that reading Change, Type … from the first cells shifts Type). A row with fewer than two cells
  is skipped (no status to show).
- **Rationale**: CI already takes the status from the last cell (`register_rows`); the extra pipes sit
  in a row's free text – the criterion of a requirement, the Change of a change request – so the fields
  on either side are read from the ends.
- **Alternatives**: skipping a malformed row (rejected at grilling, Q8: it would vanish from the table
  and the graph).

## R3 – Status word and `replaced_by`

- **Decision**: `REQ_STATUS.match(status_cell)`: matched → the word is the text before the first space
  (`deprecated (→ FR-46)` → `deprecated`), `replaced_by` its group 1; not matched → the raw cell,
  `replaced_by` null (Q7). ADR status: the frontmatter value as today; CR status: the last cell as
  today (both are one word on develop; no rule rewrites them).
- **Rationale**: reuses CI's own grammar of the status; no second list of words.

## R4 – Relations of a requirement

- **Decision**: from the status, `replaced-by`; from the raw Source, in order of appearance: each ID
  the contract's `CITED` pattern finds that resolves (a requirement row, a CR row, an ADR file, a
  roadmap item) – `replaces` when the text right before it is `replaces `, else by its prefix
  `requirement`, `change`, `adr`, `item`; each `#N` (`(?<![\w/#])#([1-9]\d*)\b`) as `issue`; `withdrawn`
  (no target) when the Source holds `withdrawn:`. One relation per target, the first kind in the order
  replaced-by, replaces, change, adr, requirement, item, issue wins; the list is sorted by that kind
  order, then by appearance. No self-relation.
- **Rationale**: Q4; the kind order puts what the maintainer asked for first ("what replaces what").
  Resolution needs every register, so it runs after all are read (`link_registers(doc)`), before the
  graph.
- **Alternatives**: only the issue's list of kinds (Q4 option 2, rejected).

## R5 – Relations of an ADR and of a change request

- **Decision**: ADR: `supersedes`, `superseded-by`, `refines` from the frontmatter
  (`check_doc_ids.adr_refs`, existing ADRs only, ascending), `refined-by` from every other ADR's
  `refines` (ascending), in that kind order. CR: `requirement` for each ID of its Requirements cell that
  has a row (the `requirements` field's order), then `issue` `#N` for its Issue cell.
- **Rationale**: Q6 and Q1; the same derivation as the ADR index's "Refined by"; existing targets only
  (SC-004; CI makes them exist anyway).

## R6 – Links in the app

- **Decision**: `requirement`, `replaced-by`, `replaces`, `change`, `item` → `<Link to="/graph"
  search={{ node }}>` (the graph's URL state); `adr` and the four ADR kinds → `githubUrl(dashboard,
  "blob", path)` of the target ADR (`ExternalLink`, plain text without a URL); `issue` → `githubUrl(…,
  "issues", n)`; `withdrawn` → plain text. A directional kind shows its label before the target.
- **Rationale**: Q5; the same link look as the existing ID and issue cells.

## R7 – Filter order and search

- **Decision**: a `LIFECYCLE` list in `domain/dashboard.ts` (proposed, accepted, implemented, verified,
  deprecated, superseded, rejected); the filter's options are the statuses present sorted by their
  index there, unknown words after them alphabetically. The Requirements row's search text adds the
  raw Source.
- **Rationale**: Q10, Q3.

## R8 – Schema

- **Decision**: `$defs.relation` `{kind: enum, target: string|null}` (closed); `requirement` gains
  required `replaced_by` (an ID or null) and `relations`; `adr` and `changeRequest` gain required
  `relations`. `schema` stays 2.
- **Rationale**: Q2; the app and the script ship together; required, because the script always
  writes them and the app reads them without a fallback.

## R9 – The test document

- **Decision**: the fixture scenario's registers stay as they are (FR-90 `ADR-0001`, FR-91 `CR-001` and
  `deprecated (→ FR-90)`, CR-001 with its requirements and `#5`): they already give the adr,
  replaced-by, change, requirement and issue links the pages show; the fixture is regenerated for the
  new fields and FR-91's status word. Changing a committed register text would change every commit SHA
  of the scenario and with them the baselines of Delivery, the execution card and Overview (found at
  implement). A `|` in a code span, `\|`, the withdrawn marker and the ADR kinds are unit-test cases.
