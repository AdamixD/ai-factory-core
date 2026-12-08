# Feature Specification: Logical and physical ER diagrams of the data model package (US-30)

**Feature Branch**: `feat/337-er-diagrams`

**Created**: 2026-12-08

**Status**: Draft

**Input**: Issue #337 (roadmap US-30, epic E4 #277): the logical and physical ER diagrams of
the data model package – SVG in Information Engineering notation rendered from `model.json`,
automatic layout with an optional manual placement as its own input, a geometry lint (no
overlapping boxes, no line through a box), and the visual check in `af-derive-model`'s
handoff checklist (ADR-0068 point 9, FR-42). Built on US-29 (#312), whose plan fixed the
`model.json` schema (format 1) and the file names `<Model>_logical.svg` and
`<Model>_physical.svg`.

## Clarifications

### Session 2026-12-08 (feature grilling; the maintainer, relayed by the coordinating session)

- Q: How are the diagrams produced and when? → A: a separate managed command that reads only
  `model.json` and the optional placement file, writes both diagrams next to the CSV files and
  runs the geometry lint; its check mode writes nothing and fails on a lint error or a diagram
  that differs from its output. Products run it in CI `Data model` after the package step and
  product sync runs it after the package; core runs it on the format's example and the fixture.
- Q: Are the diagrams compared byte for byte? → A: yes; they are generated, never edited, and
  deterministic (no clock, fixed number formatting, text widths from built-in metrics instead
  of installed fonts).
- Q: Notation? → A: Information Engineering as erwin draws it, no verb phrases on the lines,
  orthogonal lines; where the reference examples differ from the proposal, the examples win
  (square corners on every box, dependent tables too).
- Q: What does each diagram show, and in what style? → A: "chcę aby diagramy wyglądały tak jak
  na przykładach" (the diagrams look like the reference examples). Logical: logical names,
  markers `(FK)` and `(IFn,AKn.m)`, no technical tables, no audit columns. Physical: physical
  names, every table and every audit column, the `(FK)` marker only – no datatypes, no
  nullability, no AK/IF markers. White background, black 1 px strokes, non-identifying lines
  dashed `15,3`, foreign key column text blue `#0048be` (the `(FK)` marker stays, so meaning is
  not carried by colour alone), font Calibri with the free metric-compatible Carlito as
  fallback, then sans-serif; column text 13.4 px, table name bold 16.08 px above the box,
  discriminator label 12.06 px.
- Q: One diagram per model or per subject area? → A: one logical and one physical diagram per
  model; subject areas group the automatic layout as bands.
- Q: Automatic layout? → A: a deterministic layered layout (parents above children, ordered to
  reduce crossings, subject areas as bands) with orthogonal lines routed around the boxes; the
  generator never ships a layout that fails the geometry lint.
- Q: Manual placement? → A: an optional hand-written `docs/data-model-layout.json` of grid
  cells per table, for both diagrams with per-diagram overrides, partial (unplaced tables are
  placed automatically around the placed ones), with a command option that writes the current
  placement as a starting point.
- Q: Geometry lint? → A: errors: overlapping boxes, a line through a box or a table name, two
  lines sharing a segment, a line end off its table's border or two line ends at one point, a
  diagram that differs from the generator's output; warnings: more line crossings than tables,
  a line longer than half the diagram's perimeter.
- Q: Guardrail IDs? → A: GR-DATA-019 MUST (the diagrams equal the generator's output and pass
  the geometry lint) and GR-DATA-020 SHOULD (both diagrams are checked by eye before handoff).
- Q: The Mermaid diagram of `docs/data-model.md`? → A: replaced by links to the two generated
  diagrams; the format's example and the fixture follow.
- Q: The visual check? → A: the diagram commands join `af-derive-model`'s generate and change
  steps, and a new `## Handoff checklist` holds the visual check. (US-29 meanwhile added the
  handoff checklist as Derive step 10; the visual check is an item of that list, which satisfies
  the decision without a second checklist.)
- Q: Does the physical diagram draw the generated audit relationships as lines? → A: "B:
  rysować, jak w przykładzie" – yes, every audit relationship is drawn, as the reference example
  does; line crossings stay a lint warning; the router stays fast instead of dropping lines, and
  the plan states the time it targets on the fixture.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A data architect reads the model as ER diagrams (Priority: P1)

A product has a logical data model and its generated package. The data architect opens
`<Model>_logical.svg` and `<Model>_physical.svg` in the package directory (on GitHub or in a
browser) and reads the tables, keys, foreign keys, relationships and their cardinalities in the
notation they know from erwin, without importing anything.

**Why this priority**: the diagrams are the deliverable; without them the package lacks the two
views data architects review first (ADR-0068 context).

**Independent Test**: generate the diagrams for the service-order fixture and the rental-desk
example; compare them with the expected files and check every rule of FR-003 to FR-006 on them.

**Acceptance Scenarios**:

1. **Given** the fixture's `model.json`, **When** the command runs, **Then** it writes
   `<Model>_logical.svg` and `<Model>_physical.svg` next to the CSV files, the geometry lint
   reports no error, and a second run writes identical bytes.
2. **Given** a non-identifying relationship with a nullable foreign key and children `0..n`,
   **When** the diagrams are drawn, **Then** its line is dashed, the parent end shows a bar and
   a circle, and the child end a crow's foot and a circle.
3. **Given** a technical table and audit columns, **When** the logical diagram is drawn,
   **Then** neither appears in it, and both appear in the physical diagram together with a line
   for every audit relationship.
4. **Given** a subtype group, **When** the diagrams are drawn, **Then** the subtype symbol sits
   between the supertype and its subtypes with the discriminator named beside it and an X when
   the group is exclusive.

---

### User Story 2 - CI keeps the diagrams true to the model (Priority: P1)

A pull request changes `docs/data-model.md`. CI `Data model` regenerates the package and the
diagrams; a stale diagram or a diagram that breaks the geometry rules fails the check with the
rule ID GR-DATA-019, so a reviewer never reads a diagram that disagrees with the model.

**Why this priority**: a stale or unreadable diagram is a silent defect; the guarantee is the
same as for the CSV files.

**Independent Test**: change one column in a copy of the fixture and run the check mode against
the old diagrams; corrupt one diagram's bytes; feed the lint a geometry with each defect.

**Acceptance Scenarios**:

1. **Given** diagrams generated from an older model, **When** the check mode runs, **Then** it
   exits 1 naming GR-DATA-019 and each outdated file, and writes nothing.
2. **Given** a geometry with two overlapping boxes, a line through a box, two lines on one
   segment, or a line end off its box, **When** the lint runs, **Then** each defect is an error
   naming GR-DATA-019, the diagram and the tables or relationships involved.
3. **Given** a product without `model.json` and without diagrams, **When** the check mode runs,
   **Then** it passes; **given** diagrams without `model.json`, **Then** it fails naming them.

---

### User Story 3 - The modeller adjusts the placement by hand (Priority: P2)

The automatic layout is readable but the modeller wants a hub table at the edge or two related
tables side by side. They write the current placement to `docs/data-model-layout.json`, move a
few tables to other grid cells, delete the rest of the entries, and regenerate; the placed
tables stay where they were put and the others are placed around them.

**Why this priority**: the automatic layout covers most models; the manual placement is the
escape hatch ADR-0068 asks for.

**Independent Test**: pin two tables of the fixture in a placement file and regenerate; check
their cells and that the lint passes; feed invalid placement files.

**Acceptance Scenarios**:

1. **Given** no placement file, **When** the command runs with the option to write the
   placement, **Then** `docs/data-model-layout.json` holds every table's cell of both diagrams
   and regenerating from it gives identical diagrams.
2. **Given** a placement of two tables, **When** the diagrams are generated, **Then** those
   tables sit in their cells and every other table has a cell of its own.
3. **Given** a placement naming a table the model does not have, two tables in one cell, or a
   malformed cell, **When** the command runs, **Then** it exits 1 naming the file and the entry.

---

### User Story 4 - The skill walks the modeller through the visual check (Priority: P3)

A modeller derives or changes a data model with `af-derive-model`. The skill's steps generate
and check the diagrams, and its handoff checklist asks them to open both diagrams and confirm
that names are readable, related tables are adjacent and every line can be followed (GR-DATA-020).

**Why this priority**: the lint proves the geometry, not readability; the eye check closes that
gap at the one moment it is cheap.

**Independent Test**: read the skill: the commands appear in Derive step 5 and Change step 3,
and the handoff checklist (Derive step 10) holds the visual check citing GR-DATA-020.

**Acceptance Scenarios**:

1. **Given** the skill, **When** a modeller reaches the handoff, **Then** the checklist names
   both diagram files, what to look for, and the placement file as the fix.

---

### Edge Cases

- A model with one table and no relationships: one box, no lines, lint passes.
- A table with no columns outside the primary key: the box keeps an empty lower area.
- A self relationship (a table referencing itself): a line around one corner of the box.
- Two relationships between the same pair of tables (roles): two separate lines, separate ends.
- A table in several subject areas: it is placed in the band of its first area.
- A relationship to a technical table in the logical diagram: not drawn, because the table is
  hidden.
- A very long name or a name with characters outside ASCII: the box grows to the measured width
  (characters without a built-in metric count as one em).
- A hub table with many relationships: its box grows until every line has its own end point.
- A manual placement that leaves no route for a line: the generator widens the gaps between
  cells; if no gap up to its limit works, it exits 1 naming the lines it could not route and
  writes the diagrams for inspection (not in check mode).
- A placement override for a technical table in the logical diagram: an error (the table is not
  in that diagram).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST provide a managed command that reads `model.json` (default
  `docs/generated/data-model/model.json`) and an optional placement file (default
  `docs/data-model-layout.json`) and writes `<Model>_logical.svg` and `<Model>_physical.svg`
  into the package directory; it reads nothing else, so it can run without the model source.
- **FR-002**: The command MUST have a check mode that writes nothing and fails when a diagram
  is missing, differs from the generator's output, exists without `model.json`, or fails the
  geometry lint; without `model.json` and without diagrams it passes.
- **FR-003**: Output MUST be deterministic: the same `model.json` and placement give the same
  bytes on any machine (no clock, no installed fonts, fixed number formatting, text widths from
  built-in Calibri-compatible metrics).
- **FR-004**: The logical diagram MUST show every table except technical tables, with logical
  names, the primary key columns above a separator line and the other columns below, no audit
  columns, foreign key columns marked `(FK)` and in blue, and key markers `(AKn.m)` and, for a
  foreign key column that is also in an alternate key, `(IFn,AKn.m)`; it MUST draw every written
  relationship between shown tables.
- **FR-005**: The physical diagram MUST show every table with physical names and every column
  including the audit columns, foreign key columns marked `(FK)` and in blue, with no datatypes,
  nullability or AK/IF markers; it MUST draw every relationship, the generated audit
  relationships included.
- **FR-006**: Both diagrams MUST use Information Engineering notation: a square box per table
  with its name in bold above it; identifying and subtype lines solid, non-identifying lines
  dashed; at the parent end a bar (foreign key not null) or a bar and a circle (nullable); at
  the child end a crow's foot and a circle (`0..n`), a crow's foot and a bar (`1..n`) or a bar
  and a circle (`0..1`); a subtype group drawn as a half circle under the supertype, an X in it
  when exclusive, the discriminator column named beside it, and lines to each subtype; lines
  orthogonal, leaving and entering boxes at right angles; no verb phrases on lines.
- **FR-007**: The style MUST be: white background, black 1 px strokes, dash pattern `15,3`,
  foreign key column text `#0048be`, font family Calibri, Carlito, sans-serif; column text
  13.4 px, table names bold 16.08 px, discriminator labels 12.06 px.
- **FR-008**: The automatic layout MUST place subject areas as bands in the order of
  `model.subject_areas`, parents above their children within the written relationships,
  tables in a rank ordered to reduce crossings, every table in its own grid cell, the user table
  (`model.user_table`, the parent of every audit relationship) in a column of its own at the left
  edge of the physical diagram, and route every line around every box and table name.
- **FR-009**: The placement file MUST be optional JSON with a format number, a `tables` map
  (table physical name → `[column, row]`) valid for both diagrams and optional `logical` and
  `physical` maps that override it for one diagram; placed tables keep their cells, unplaced
  tables are placed automatically in free cells; an unknown table, a table not in that
  diagram, two tables in one cell, a malformed entry or an unknown key MUST be an error naming
  the file and the entry. The command MUST be able to write the current placement of both
  diagrams to that file.
- **FR-010**: The geometry lint MUST report as errors (GR-DATA-019): two boxes (with their
  names and an 8 px margin) overlapping; a line passing through a box or a table name other
  than at its own ends; two lines sharing a segment of positive length (lines of one subtype
  group excepted, which share their trunk); a line end not on its table's border; two line ends
  at one point; and, in check mode, a diagram that differs from the generator's output. It MUST
  report as warnings: more line crossings than tables in a diagram; a line longer than half the
  diagram's perimeter.
- **FR-011**: Findings MUST name the rule ID, the diagram and the tables or relationships
  (`R/<id>`) involved; exit codes 0 ok, 1 findings or outdated files, 2 usage.
- **FR-012**: `policies/data-model/POLICY.md` MUST gain GR-DATA-019 (MUST) and GR-DATA-020
  (SHOULD), and CI `MUST coverage` MUST find GR-DATA-019's check and test.
- **FR-013**: Core CI `Data model` MUST generate the diagrams of the format's example and check
  the fixture's expected diagrams; product CI `Data model` (managed) MUST run the check mode
  after the package check; product sync MUST regenerate the diagrams after the package; the
  command MUST be managed (copied to products by init and sync); the placement file belongs to
  the product and is never written by sync.
- **FR-014**: `af-derive-model` MUST run the command and its check mode in Derive step 5 and
  Change step 3, and its handoff checklist (Derive step 10) MUST hold the visual check citing
  GR-DATA-020.
- **FR-015**: The data model format MUST replace the hand-written Mermaid diagram with links to
  the two generated diagrams and describe the placement file; the rental-desk example and the
  fixture follow.
- **FR-016**: The command MUST use the Python standard library only.

### Key Entities *(include if feature involves data)*

- **Diagram**: one of two views (logical, physical) of one model; an SVG file in the package
  directory, generated.
- **Box**: a table's rectangle with its name above it, a key area and a non-key area.
- **Line**: a relationship's orthogonal polyline between two boxes, with an end symbol at each
  end; a subtype group is one symbol and lines to its subtypes.
- **Placement**: a table's grid cell `[column, row]`, automatic or from the placement file.
- **Geometry finding**: an error or warning of the geometry lint, with rule ID and the elements
  involved.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: For the service-order fixture and the rental-desk example, both diagrams have
  0 geometry errors and are byte-identical across two runs and to the committed expected files.
- **SC-002**: Each of the five error kinds and two warning kinds of FR-010 has a test that
  produces exactly that finding with GR-DATA-019 in its message; CI `MUST coverage` reports
  0 uncovered GR-DATA MUSTs.
- **SC-003**: The two diagrams of the service-order fixture (16 tables) are generated in under
  10 seconds on a CI runner.
- **SC-004**: A fresh product created by `factory init` with the rental-desk example passes the
  diagram check mode without a placement file.
- **SC-005**: Side by side with the reference examples, a reviewer finds the same notation,
  content per diagram, font sizes, colours and dash pattern (review on screenshots, axis `data`).

## Assumptions

- The reference examples (synthetic, outside the repository) are the authority for the look;
  core writes its own renderer and copies no code or organisation values from them.
- `model.json` format 1 (US-29) is final for this feature; a schema change reaches this feature
  through the coordinating session.
- Calibri's advance widths equal Carlito's (Carlito is metric-compatible and SIL OFL licensed);
  a viewer without either font substitutes sans-serif and may draw text wider or narrower than
  measured – the visual check (GR-DATA-020) covers that.
- US-29 PR 1 merges first; the one-line hooks in shared files (managed list, CI, sync, policy,
  format) are added after this branch is updated onto `develop`.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #337 | issue body, 2026-12-08 | scope of US-30 |
| FR-42 | `docs/requirements/requirements.md`, accepted | the requirement the diagrams belong to |
| CR-009 | `docs/requirements/changes.md`, accepted | US-30 as the diagrams' item |
| ADR-0068 | point 6 (package directory), point 9 (diagrams) | what the diagrams are and where they live |
| ADR-0058 | one deterministic check per MUST | GR-DATA-019 as a MUST with its check |
| ADR-0064 | sync paths (amended by ADR-0068) | the diagrams as sync-written package files; the placement file product-owned |
| #312 | `specs/312-data-model-package/contracts/data-model.schema.json` format 1, `package-format.md` | the input and the file names |
| US-30 | `docs/roadmap.md` | the roadmap item |
| Feature grilling | 2026-12-08, the maintainer via the coordinating session | the Clarifications above |
