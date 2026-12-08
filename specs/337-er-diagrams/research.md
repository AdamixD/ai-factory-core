# Research: ER diagrams of the data model package (US-30)

A scratch prototype on the service-order fixture (16 tables, 22 written and 25 audit
relationships, one subtype group) settled the technical choices below; the design choices are the
maintainer's (spec, Clarifications).

## R1. Text metrics without fonts

- **Decision**: built-in advance widths for ASCII 32–126: Calibri's (identical to the free,
  metric-compatible Carlito, SIL OFL 1.1) in 1/2048 em, regular and bold, and Helvetica/Arial's in
  1/1000 em as the common `sans-serif` fallback. A text's width is the larger of the two, rounded
  up to a pixel; a character outside ASCII counts as one em.
- **Rationale**: deterministic without reading installed fonts (FR-003). Sizing for the wider of
  Calibri and the fallback keeps names inside their boxes on a viewer without Calibri (macOS and
  Linux browsers on GitHub), where the prototype's Calibri-only boxes overflowed.
- **Alternatives**: Calibri widths only (overflow on most non-Windows viewers); reading a font
  file at run time (non-deterministic, not on CI runners); a fixed average width (boxes too wide
  or too narrow by ±20 %).

## R2. Box geometry

- **Decision**: the reference examples' rhythm: name bold 16.08 px with its baseline 6 px above the
  box; column rows 17 px; first key baseline 18 px below the top; separator 9 px under the last key
  baseline; first non-key baseline 18 px under the separator; 11 px under the last baseline (12 px
  for an empty non-key area); text 8 px from the left side; box width = widest text + 16 px, at
  least the name's width; width and height rounded up to the 8 px grid.
- **Rationale**: the maintainer asked for the examples' look; the grid makes every line end, box
  side and corner an integer multiple of 8, so routing and lint are exact integer geometry.
- **Alternatives**: unrounded sizes (fractional coordinates, router on a finer grid, slower).

## R3. Placement

- **Decision**: grid cells. Subject areas become bands of columns in `model.subject_areas` order
  (a table in several areas goes to its first). Rank = longest path from a root over the written,
  non-self relationships (a depth-first search in model order ignores back edges, so cycles end);
  a subtype symbol is a node between its supertype and subtypes. Within a band and rank, tables are
  ordered by the barycentre of their parents' columns (four sweeps down and up, ties by model
  order), then moved as close to that barycentre as the band allows. In the physical diagram the
  user table (`model.user_table`) is moved to a column of its own at the left edge, keeping its row,
  so the audit lines arrive side by side from one direction. Column width and row height are the
  largest box in them; gaps between cells start at 64 px.
- **Rationale**: parents above children and related tables adjacent, as data architects draw
  them; stable when one table is added (only its band and rank change).
- **Alternatives**: a grid in model order (lines cross boxes far more often); force-directed
  placement (unstable under small changes, needs a seed).

## R4. Routing

- **Decision**: orthogonal routing on the 8 px grid by A* over states (point, direction), cost =
  length + 4 per bend + congestion, distance estimate weighted 1.5 (near-shortest, much faster).
  Each box with its name and an 8 px margin is blocked. Line ends sit on box sides every 8 px, at
  least 16 px from a corner (top side: right of the name); each end has a 24 px straight stub that
  holds the end symbols, and inside that ring no line may run along the side (it would seal off
  other ends). Lines are negotiated (PathFinder): all are routed, then the lines involved in a
  conflict (a shared point that is not a right-angle crossing of two straight lines, which covers a
  shared segment, a turn on another line and a shared end) are re-routed with a growing penalty
  (×2 per round) and a history cost on the conflicted points, up to 40 rounds. Written lines first,
  shortest first; audit lines last. A self relationship goes from a left/right end to a top/bottom
  end. A subtype group is one net: the supertype line enters the symbol's flat top from the
  supertype's bottom, and the subtype lines leave one point under the symbol and may share their
  trunk; they enter the subtypes' tops where there is room. If a round limit or a missing route is
  hit, the gaps grow (64, 80, 104, 128, 160, 200 px) and everything is routed again; after the
  last gap the command fails (FR-010 edge case).
- **Rationale**: the maintainer requires every audit line drawn (Q13) and no shared segment (Q9);
  sequential routing with hard blocking walled off the hub table's free ends in the prototype,
  negotiation converged in 4–7 rounds. With ends 8 px apart the physical fixture routes in ~1 s.
- **Alternatives**: hard sequential routing with rip-up (failed on the hub in the prototype);
  ends 16 px apart (hub boxes grew to make room, 12 s); a shared audit trunk (forbidden by Q9).

## R5. Determinism

- **Decision**: iterate lists in model order or sorted keys only; heap ties broken by an
  insertion counter; all coordinates integers; the only floats are font sizes written with
  `fmt()` (two decimals, trailing zeros stripped) and router costs, which are IEEE doubles computed
  in a fixed order; SVG elements in a fixed order (lines by relationship id, then boxes by
  physical name); LF line ends, UTF-8, final newline.
- **Rationale**: FR-003 and byte comparison in CI (FR-002).

## R6. Geometry lint

- **Decision**: checks on the geometry the generator computed, before rendering: box overlap (the
  box with its name, inflated by 4 px each, so 8 px apart), a segment with a point strictly inside
  another box or a name strip (its own box: the interior), collinear overlap of positive length
  between lines of different nets, an end not on its box's border, two ends at one point (one net
  excepted), crossings counted for the warning, the longest line against half the perimeter. In
  check mode the rendered bytes are compared with the files. Every finding names GR-DATA-019.
- **Rationale**: the lint guards the generator's own output and every manual placement; a check
  on pixels would need a renderer.
- **Alternatives**: parsing the SVG back (duplicates the generator; the byte comparison already
  ties the file to the geometry).

## R7. Manual placement file

- **Decision**: `docs/data-model-layout.json`: `{"format": 1, "tables": {...}, "logical": {...},
  "physical": {...}}`, each map table → `[column, row]` (non-negative integers); per-diagram maps
  override `tables`; validated strictly (contracts/layout-file.md). Placed tables are pinned; the
  automatic placement fills the others, moving a table that would collide to the next free column
  of its row. `--write-layout` writes every table's cell of both diagrams: the cells both share go
  to `tables`, the rest to the per-diagram maps; keys sorted, two-space indent, LF.
- **Rationale**: grid cells survive box size changes (Q8); JSON is read by the standard library.

## R8. Integration with US-29's files

- **Decision**: after US-29 PR 1 merges: `stacks/common/stack.yaml` `managed:` gets the script and
  class `data` gets `docs/data-model-layout.json`; `stacks/common/managed/ci.yml` job `data-model`
  gets a step named `GR-DATA-019 …` running `--check`; core `.github/workflows/ci.yml` job
  `data-model` generates and checks the format example's diagrams and the fixture's expected
  diagrams; `generator/factory/data_model.py` runs the diagram script after the package script
  (its snapshot of the package directory already reports changed SVGs).
- **Rationale**: one line each, as the coordinator agreed; US-29's own steps stay untouched.
