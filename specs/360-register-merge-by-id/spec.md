# Feature Specification: Merge the shared registers by ID

**Feature Branch**: `feat/360-register-merge-by-id`

**Created**: 2026-12-08

**Status**: Draft

**Input**: Issue #360 (type Task, roadmap T-39, epic E4 #277, maintainer 2026-12-08): parallel
pull requests that each add or change their own rows in `docs/requirements/requirements.md`,
`docs/requirements/changes.md`, `docs/adr/README.md` and `docs/roadmap.md` merge without a hand
resolution and without duplicate or stale rows, through the merge train
(`scripts/update-pr-branch.sh`) and by hand in a session; a real conflict (both sides changed the
same row differently) stops with a message naming the ID. Cases of 2026-12-08: #349 (a stale ADR
index row beside its new version), #359 (the ADR index table doubled after a column change),
#357 and #358 (the roadmap conflicted on every parallel pull request).

## Clarifications

### Session 2026-12-08 (feature grilling, the maintainer's answers relayed by the coordinator)

- Q (D1): How do the registers and the roadmap merge? → A: a custom git merge driver
  `merge=register` for the four files that merges table rows by ID, three-way, cell by cell
  when both sides changed a row, with conflict markers on the conflicting row only and a message
  naming the ID; the train passes it by `git -c`, a clone enables it with one setup line, and
  a clone without it falls back to git's text merge (option A of three; not union plus a
  normaliser). Recorded as ADR-0073 (refines ADR-0003). `scripts/factory_dashboard.py` may
  count `merge=register` files like `merge=union` files for its collisions.
- Q (D2): Do products get the driver through sync? → A: yes, every product, automatically ("the
  best solution, regardless of the release freeze"): `scripts/merge_registers.py` is a managed
  file and `.gitattributes` gets a block that product sync owns (begin and end markers, as the
  `AGENTS.md` block), with `merge=register` for the four files and `merge=union` for
  `docs/sources/README.md` (one row per version); init writes it, sync inserts it. Grounding
  changed one point, agreed with the coordinator: sync appends the block after the product's
  lines instead of deleting its old `merge=union` lines – the later line wins in gitattributes,
  and deleting lines outside the block would end the sync pull request's review exemption
  (ADR-0064); the report and the pull request body list the overridden lines. ADR-0073 records
  it and also refines ADR-0022 and ADR-0064.
- Q (D3): How does a session enable the driver? → A: settled by D1 – one setup line in AGENTS.md
  (core) and in the generated `AGENTS.md` block (products).

### Session 2026-12-08 (clarify: technical answers within D1, recorded by the agent)

- Q: Two different rows with the same new ID? → A: both kept, base first, with a warning: the
  `Document IDs` check reports the collision as with union (NFR-05 unchanged).
- Q: Which rows count against a changed header? → A: only a new or changed row whose cell count
  differs from the merged header, and only when the header's column count changed; rows that
  already had a different count (a `|` inside backticks) are not a layout conflict.
- Q: A merge commit that the driver resolved – does CI `Review record` see a resolution
  (ADR-0071)? → A: no: the check re-merges with the same driver, so the tree is git's own merge.
- Q: Do both sides' column additions merge? → A: when one side appended columns at the end of
  the header, a row's old cells merge three-way and its new cells come from that side.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Parallel row changes land through the train without a hand step (Priority: P1)

The coordinator merges several parallel pull requests one after another with the merge train.
Each pull request adds rows to the registers or the roadmap, or changes the status or notes of
its own rows. Every update of the next branch succeeds with no hand resolution, and the result
holds each row once, in its latest version.

**Why this priority**: in the wave of 2026-12-08 every parallel pull request touching these files
needed a hand resolution or produced a stale or doubled row, each costing a technical review
round (ADR-0071).

**Independent Test**: `scripts/tests/test_update_branch.sh` – branches from one seed that change
and append rows in the four files update cleanly in merge order, and `check_doc_ids.py` and
`check_roadmap.py` pass on the result.

**Acceptance Scenarios**:

1. **Given** the base changed ADR-X's index row status and a branch appended ADR-Y after it,
   **When** the branch is updated, **Then** the result has one ADR-X row with the base's status
   and ADR-Y after the base's rows (#349).
2. **Given** both sides appended different rows at the end of the same table, **When** the branch
   is updated, **Then** both rows are kept once, the base's rows first.
3. **Given** two branches each changed a different roadmap row (state, issue, notes) and appended
   one, **When** the second is updated after the first landed, **Then** both changes and both new
   rows are in the result (#357, #358).
4. **Given** both sides changed different cells of the same row (for example the status on one
   side and "Refined by" on the other), **When** the branch is updated, **Then** the row carries
   both changes.
5. **Given** a roadmap row moved by one side to another section (Now to Done) while the other
   side changed nothing in it, **When** the branch is updated, **Then** the row is only in its new
   section.

---

### User Story 2 - A real conflict stops with the ID named (Priority: P1)

When both sides changed the same cell of the same row differently, or one side deleted a row the
other changed, the merge stops; the message names the file and the ID, and the merge train stops
with its conflict exit as before.

**Why this priority**: an automatic merge that silently picks a side would lose a decision.

**Independent Test**: `scripts/tests/test_update_branch.sh` – a same-cell conflict exits 3 and the
error names the ID; the remote head is unchanged.

**Acceptance Scenarios**:

1. **Given** both sides set a different status on FR-NN, **When** the branch is updated, **Then**
   the update stops (exit 3), the message names the file and FR-NN, and nothing is pushed.
2. **Given** the base's table gained a column and the branch appended rows in the old layout,
   **When** the branch is updated, **Then** the update stops naming the table and the rows; the
   table is never doubled (#359).
3. **Given** conflicting edits in the prose of a register (outside its tables), **When** the
   branch is updated, **Then** the update stops as a text conflict, never keeping both versions.

---

### User Story 4 - Products merge their registers the same way (Priority: P2)

A product made by `factory init`, or synced from this core release, merges its registers and
roadmap by ID too, with no step of its own beyond the clone setup line.

**Why this priority**: products have the same registers and parallel sessions.

**Independent Test**: `generator/tests/test_product_sync.py` (`GitattributesBlock`) and
`scripts/tests/test_sync_exemption.py`.

**Acceptance Scenarios**:

1. **Given** a product with the old `merge=union` lines and its own extra lines, **When** it is
   synced, **Then** the block is appended, git resolves the four files to `merge=register` and
   the sources register to `merge=union`, the old lines and its own lines are unchanged and the
   overridden ones are listed; **When** it is synced again, **Then** nothing changes.
2. **Given** a sync pull request whose `.gitattributes` changes only inside the block, **Then** it
   keeps its review exemption; **When** a line outside the block changes, **Then** it does not.
3. **Given** a hand edit inside the block, **Then** sync reports a conflict.

---

### User Story 3 - A session merging develop by hand gets the same result (Priority: P2)

An agent or the maintainer runs `git merge origin/develop` on a work branch in their own clone.
After a one-time setup, the registers and the roadmap merge the same way as in the train.

**Why this priority**: sessions merge `develop` into their branches during review rounds; a
different result there would bring back the hand resolutions.

**Independent Test**: a test merges two branches with the setup line applied and gets the same
file as the train.

**Acceptance Scenarios**:

1. **Given** the setup line of AGENTS.md was run once in the clone, **When** a session merges
   `develop` into its branch, **Then** the four files merge by ID.
2. **Given** a clone without the setup, **When** a session merges, **Then** git falls back to its
   ordinary text merge and reports a conflict instead of keeping both versions.

### Edge Cases

- A table whose first cell is a Markdown link (`[ADR-0067](…)`) is keyed by the link text.
- Rows of a table without IDs, or a version with a duplicate ID, cannot be merged by ID: the file
  falls back to the ordinary text merge (a conflict stops as today).
- A row deleted on one side and unchanged on the other is deleted.
- A row added on both sides with identical content is kept once. Two different rows with the
  same new ID (an ID collision, NFR-05) are both kept, the base's first, with a warning naming the
  ID: the `Document IDs` check fails on the updated head as before (ADR-0003).
- The order of rows new on the branch follows the branch: after the base's new rows when appended,
  after their preceding common row otherwise.
- The release update (`develop → main`) keeps the server-side update (ADR-0003); it is unchanged.
- Files with Windows line ends or no final newline keep their line ends.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The four files MUST merge table rows by the ID in their first column, three-way
  against the merge base: a row changed on one side only takes that side; a row changed on both
  sides MUST be merged cell by cell; the same cell changed differently on both sides, or a change
  against a deletion, MUST be a conflict. A new ID added on both sides with different rows MUST
  keep both rows (the ID check reports the collision, NFR-05).
- **FR-002**: Text outside the tables (headings, rules, prose, table headers) MUST be merged as an
  ordinary three-way text merge; a conflict there stops the merge.
- **FR-003**: A conflict MUST leave conflict markers only around the conflicting rows or text,
  exit as a merge conflict, and print a message naming the file and each conflicting ID.
- **FR-004**: A table whose header changed on one side while the other side added or changed rows
  with the old number of columns MUST be a conflict naming the table and the IDs.
- **FR-005**: A row moved between tables of the same file on one side MUST end only in the table
  of that side.
- **FR-006**: The merge train's branch update MUST use this merge without changing the clone's
  git configuration; its exits and outputs stay as specified in
  `specs/004-parallel-doc-appends/contracts/update-pr-branch-cli.md`.
- **FR-007**: A session MUST be able to enable the same merge in its clone with one documented
  setup command.
- **FR-009**: Products MUST receive the driver as a managed file and a sync-owned `.gitattributes`
  block (init writes it, sync appends or replaces it, a hand edit inside is a conflict); sync
  MUST NOT change the product's lines outside the block and MUST list those the block overrides;
  the sync exemption MUST treat `.gitattributes` like `AGENTS.md` (rule 5).
- **FR-008**: `.gitattributes`, `docs/tech.md` ("Shared registers"), `docs/structure.md`, AGENTS.md
  ("Setup") and a new ADR MUST describe the merge; ADR-0003's union for these files is replaced.

### Key Entities

- **Register file**: Markdown prose with one or more tables; each table under a heading.
- **Row**: a table line whose first cell holds an ID (`FR-NN`, `NFR-NN`, `CR-NNN`, `ADR-NNNN`,
  `vault:ADR-NNNN`, `E<n>`, `US-NN`, `T-NN`).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The three cases of 2026-12-08 (#349, #359, #357/#358) replayed in the test merge
  with no hand step (#349, #357/#358) or stop with a message naming the table (#359).
- **SC-002**: Every conflict case of User Story 2 has a test that names the ID in the message.
- **SC-003**: All script and generator tests and every `scripts/tests/*.sh` pass.

## Assumptions

- Only local git honours merge drivers; GitHub still shows such pull requests as conflicting
  until the train updates them (ADR-0003).
- The merge needs only `python3` and the standard library, like the other scripts of the train.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #360 | 2026-12-08 | the item, scope and acceptance |
| ADR-0003 | accepted | union merge and the local branch update it replaces in part |
| ADR-0002 | accepted | the merge train |
| ADR-0069 | accepted | IDs on parallel branches |
| ADR-0071 | accepted | technical review rounds caused by hand resolutions |
| ADR-0022 | accepted | product file kinds: `.gitattributes` is a template file with a sync-owned block |
| ADR-0064 | accepted | the sync exemption and its rule for block files |
| NFR-05 | `docs/requirements/requirements.md` | parallel appends merge without manual resolution (extended here to changed rows and the roadmap) |
