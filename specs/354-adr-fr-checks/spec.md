# Feature Specification: ADR and FR checks

**Feature Branch**: `feat/354-adr-fr-checks`

**Created**: 2026-12-08

**Status**: Draft

**Input**: Issue #354 (type Task, roadmap T-24, epic E4 #277): process fixes Part 4a of #203 –
D-6 "Refined by", D-7 the gaps of `check_doc_ids.py`, and the rule of D-8 (`implemented` at
acceptance). Decisions D1–D3 and D6 settled at the feature grilling with the maintainer on
2026-12-08 (relayed by the coordinating session). The register statuses of D-8, the FR-03 /
FR-10 change requests and D-9 (core `docs/product.md`) are T-37, a later lean pull request.

## Clarifications

### Session 2026-12-08 (feature grilling, the maintainer's answers)

- Q (D1, D-6): How does an ADR record that it refines another, and how does the target show it?
  → A: a new frontmatter field `refines: ADR-NNNN[, …]`, filled in the existing ADRs whose body
  says they refine another (metadata only; the decision text stays unchanged).
  `check_doc_ids.py` derives a "Refined by" column of `docs/adr/README.md` from the fields and
  checks that the index matches, as it does for the status. `af-adr` fills the field.
- Q (D2, D-7): Which unknown IDs in specs fail the check? → A: only the IDs in each spec's
  `## Sources` table (FR, NFR, ADR, CR must exist). Spec bodies use spec-local `FR-001` and
  example IDs and are not checked. The other D-7 points are mechanical, each with a test:
  asymmetric `supersedes` / `superseded-by`, `superseded` without `superseded-by`, an unknown
  requirement status, a missing target of `deprecated (→ X)`.
- Q (D3, D-8): May a row become `implemented` when the maintainer accepts it after its
  implementation merged? → A: yes – when the maintainer accepts a row whose implementation is
  already on `develop`, the same pull request may set `accepted` → `implemented`;
  `af-requirements` describes it and the agent cites the evidence (spec, pull request).
- Q (D6): One pull request or two? → A: two. This one: the checks, `refines`, `af-adr` and
  `af-requirements`. T-37 (later, merges after this one): the register statuses (D4), the
  FR-03 / FR-10 change requests and core `docs/product.md` (D5).

### Session 2026-12-08 (clarify: technical answers within D1 and D2, recorded by the agent)

- Q: Which body statements become `refines` values? → A: the ADRs a body names after
  "refines" (the "More Information" bullet and in-text "This refines ADR-…"); "amends",
  "changes one sentence of", "related" and "cites" are not refinements. 23 ADRs get the field.
- Q: Is a spec-local ID in a Sources table an unknown ID? → A: no. Register IDs have two or more
  digits without a leading zero (`FR-06`, `FR-43`); spec-local IDs are zero-padded to three digits
  (`FR-001`, `FR-011`) and are skipped. IDs of another repository written with a prefix
  (`core ADR-0044`, `vault:ADR-0003`) are skipped too.
- Q: A product's ADR index has three columns (ADR, Title, Status); must it gain "Refined by"? →
  A: only once one of its ADRs has a `refines` value. An index without the column passes while
  no ADR refines another; `af-adr` adds the column with the first `refines` value.
- Q: Does an ADR that `supersedes` another, while still `proposed`, need the old one's
  `superseded-by`? → A: no – `af-adr` changes the old ADR only on acceptance. The symmetry is
  required once the superseding ADR is `accepted`, and a `superseded-by` always needs the
  matching `supersedes`.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The index shows which ADRs refine an ADR (Priority: P1)

A reader opens an older ADR in the index and sees which later ADRs refine it, without searching
every body for "Refines".

**Why this priority**: 23 ADRs refine older ones, but only a few targets link back; a reader of
the older decision misses the change (D-6).

**Independent Test**: `scripts/tests/test_check_doc_ids.py` – a fixture with `refines` and a
matching, a missing and a wrong "Refined by" cell; the repository's own index passes.

**Acceptance Scenarios**:

1. **Given** ADR B with `refines: ADR-A`, **When** the index row of A lists B under "Refined by",
   **Then** the check passes.
2. **Given** ADR B with `refines: ADR-A`, **When** the index row of A does not list B (or lists
   an ADR that does not refine A), **Then** the check fails and names the expected value.
3. **Given** `refines` names an ADR that does not exist or the ADR itself, **When** the check runs,
   **Then** it fails.
4. **Given** an index without the "Refined by" column, **When** no ADR has `refines`, **Then** the
   check passes; **When** one does, **Then** it fails and asks for the column.

---

### User Story 2 - Inconsistent ADR and requirement data fails CI (Priority: P1)

A maintainer or agent who supersedes an ADR, deprecates a requirement or cites a source gets a
CI failure when the data contradicts itself, instead of a silent pass.

**Why this priority**: `Document IDs` passes today on each of these contradictions (D-7, FR-06).

**Independent Test**: `scripts/tests/test_check_doc_ids.py` – one failing fixture per rule; the
repository passes.

**Acceptance Scenarios**:

1. **Given** ADR A with `superseded-by: ADR-B`, **When** B's `supersedes` does not name A,
   **Then** the check fails.
2. **Given** an accepted ADR B with `supersedes: ADR-A`, **When** A's `superseded-by` is not B or
   A's status is not `superseded`, **Then** the check fails; **When** B is `proposed`, **Then** it
   passes.
3. **Given** an ADR with status `superseded`, **When** `superseded-by` is empty, **Then** the check
   fails.
4. **Given** `supersedes` or `superseded-by` names an ADR that does not exist, **Then** the check
   fails.
5. **Given** a requirement row whose status is not `proposed`, `accepted`, `implemented`,
   `verified`, `deprecated` or `deprecated (→ ID)`, **Then** the check fails.
6. **Given** a row `deprecated (→ FR-99)`, **When** FR-99 has no row, **Then** the check fails.
7. **Given** a spec whose `## Sources` table names `FR-99`, `ADR-9999` or `CR-999` that does not
   exist, **Then** the check fails with the spec and line; a spec-local `FR-001` or a prefixed
   `core ADR-0044` in the table passes, and IDs outside the table are not checked.

---

### User Story 3 - The skills write the new data (Priority: P2)

An agent writing an ADR that refines another fills `refines` and the target's "Refined by";
an agent recording the maintainer's acceptance of a row already implemented on `develop` sets
`implemented` in the same pull request and cites the evidence.

**Why this priority**: without the skills the field and the rule exist only in the check.

**Independent Test**: the evals of `af-adr` and `af-requirements` (one case each).

**Acceptance Scenarios**:

1. **Given** a new ADR that refines ADR-A, **When** `af-adr` writes it, **Then** its frontmatter
   has `refines: ADR-A`, the index row of A lists it under "Refined by", and the check passes.
2. **Given** the maintainer accepts a `proposed` row whose implementation is already merged on
   `develop`, **When** `af-requirements` records it, **Then** the row becomes `implemented` in the
   same pull request and the description cites the spec or pull request that implemented it.

### Edge Cases

- An ADR without a `refines` line counts as refining nothing (the field is optional).
- `refines` lists several IDs separated by commas; order and spacing do not matter, the index
  cell lists the refining ADRs in ascending order, `–` when none.
- A deprecated or superseded ADR keeps its `refines` and still appears under "Refined by".
- A spec without a `## Sources` section (specs older than ADR-0027) is not checked.
- A withdrawn row is `deprecated` without a target and passes.
- Products run the same managed check: data that passes today in a product keeps passing unless
  it contradicts itself.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The ADR frontmatter MUST accept an optional field `refines` listing one or more ADR
  IDs; the ADR template MUST carry it.
- **FR-002**: The 23 existing ADRs that state they refine another MUST get `refines` with the IDs
  their body names; no other line of those ADRs changes.
- **FR-003**: The check MUST fail when `refines` names an unknown ADR or the ADR itself.
- **FR-004**: `docs/adr/README.md` MUST have a "Refined by" column; the check MUST fail when a
  row's cell differs from the ADRs whose `refines` name it (ascending, comma-separated, `–` when
  none), and MUST name the expected value.
- **FR-005**: An index without the "Refined by" column MUST pass while no ADR has `refines`, and
  fail otherwise.
- **FR-006**: The check MUST fail when `superseded-by` names an ADR whose `supersedes` does not
  name back, when an accepted ADR's `supersedes` names an ADR that is not `superseded` by it,
  when a `superseded` ADR has no `superseded-by`, and when either field names an unknown ADR.
- **FR-007**: The check MUST fail on a requirement status other than `proposed`, `accepted`,
  `implemented`, `verified`, `deprecated` and `deprecated (→ <FR or NFR ID>)`.
- **FR-008**: The check MUST fail when the target of `deprecated (→ X)` has no row.
- **FR-009**: The check MUST fail when a spec's `## Sources` table names an FR, NFR, ADR or CR
  ID that does not exist, skipping zero-padded spec-local FR / NFR IDs and IDs with a `core ` or
  `vault:` prefix.
- **FR-010**: `af-adr` MUST fill `refines` and the targets' "Refined by" cells when an ADR refines
  another, and add the column to an index that lacks it.
- **FR-011**: `af-requirements` MUST allow `accepted` → `implemented` in the pull request that
  records the maintainer's acceptance when the implementation is already on `develop`, citing
  the evidence.
- **FR-012**: `docs/adr/README.md` and the requirements rules MUST describe the field, the column,
  the checks and the rule.

### Key Entities

- **ADR frontmatter**: `status`, `date`, `decision-date`, `deciders`, `supersedes`,
  `superseded-by`, and now `refines`.
- **ADR index row**: link, title, status, "Refined by" (derived).
- **Requirement row**: ID, …, status (closed set, with the deprecation target).
- **Spec Sources table**: rows of source, reference and use; the IDs in it must exist.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Each of the 10 new failure cases (wrong "Refined by", missing column, unknown or
  self `refines`, asymmetric supersede both ways, `superseded` without `superseded-by`, unknown
  supersede target, unknown status, missing deprecation target, unknown Sources ID) has a test
  that fails without the rule and passes with it.
- **SC-002**: The repository passes `check_doc_ids.py` with 23 ADRs carrying `refines` and every
  refined ADR showing its refiners in the index.
- **SC-003**: All script and generator tests, `factory_sync --check` and the other checks of
  AGENTS.md that the change touches pass.

## Assumptions

- The rows of `docs/adr/README.md` and the register are written in the merge base that contains
  #353 (T-36: ADR-0071 accepted, FR-30 deprecated); this branch rebases onto it before editing
  them.
- The check stays standard-library only and is managed in products (`stacks/common`).
- Register statuses themselves (D-8 data) do not change here; T-37 changes them.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #354 | 2026-12-08 | the item, scope and acceptance |
| #203 | Part 4 | D-6, D-7, D-8 |
| ADR-0007 | accepted | ADR and requirement format, the check |
| ADR-0027 | accepted | the Sources section of a spec |
| ADR-0028 | accepted | change request references in the check |
| FR-06 | `docs/requirements/requirements.md` | specs citing unknown IDs fail |
