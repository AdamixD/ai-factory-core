# Feature Specification: Deferred review findings come back and fall due at the stage gate

**Feature Branch**: `feat/133-deferred-findings-due`

**Created**: 2026-12-04

**Status**: Draft

**Input**: Issue #133 (type User Story): Bring deferred review findings back after the merge.
Grounded input from `af-grilling` (2026-12-04) with an independent critical analysis.
Cited: ADR-0041, ADR-0040, ADR-0043, FR-04, FR-25, FR-26. New: ADR-0054 (proposed).

## Clarifications

### Session 2026-12-04 (maintainer, grilling)

- Q: How does the router show open deferred-findings issues? → A: Like open bugs: a count
  `github.open_deferred` in `factory_status.py` and a last entry in `next` with the command
  that lists them, in products and in core; the maintainer decides the order. Without GitHub
  (offline, an error) the count is `null`, never read as zero.
- Q: When are deferred findings due? → A: At every stage move of a product: `af-roadmap` does
  not move the stage while any deferred-findings issue is open. Each finding is resolved as
  fixed, closed with a reason (obsolete included), or moved to a named roadmap item or issue of
  the next stage – never to another deferred-findings issue; duplicates may be consolidated.
  Core has no stages: visibility only. No release rule now (no product has released; add one
  when a product does).
- Q: Who enforces the gate? → A: Both: `factory_status.py` reports a gate `deferred-findings`
  that blocks `stage` in a product with open deferred-findings issues, and `af-roadmap` step 2
  refuses the stage move until every finding is resolved.
- Q: What happens to P3 findings the author does not fix? → A: Unchanged (ADR-0041): every
  unfixed P2 and P3 finding goes to the issue; the sorting happens once, at the gate.
- Q: Parent epic? → A: `af-pr` makes the deferred-findings issue a sub-issue of the story's
  epic when the story's issue has a parent (ADR-0040); otherwise it has no parent.
- Q: Type and recognition? → A: Type Task, as today (ADR-0040); the router recognises the
  issues by the title prefix `Deferred review findings of`, not by type (ADR-0043: an owner
  may have no types). A finding that turns out to violate an FR or NFR goes through
  `af-triage` to its own Bug issue and is marked "moved to #N" in the Task.
- Q: How is the decision recorded? → A: A new ADR-0054 (proposed) that supplements ADR-0041;
  FR-04 and FR-25 unchanged.
- Q: Evals? → A: New cases `af-factory` `en-open-deferred` and `af-roadmap`
  `pl-gate-deferred-refusal`, `af-pr` `en-defer-remarks` extended with the parent epic, and
  tests of `factory_status.py`.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The router names open deferred findings beside the next work (Priority: P1)

The maintainer asks "what next" in a product or in core while issues "Deferred review findings
of #…" are open.

**Why this priority**: today the router names open bugs but not these issues, so they never
reach the maintainer's next step (the pilot has eight with no activity).

**Independent Test**: the `af-factory` eval `en-open-deferred` and the tests of
`factory_status.py`.

**Acceptance Scenarios**:

1. **Given** a product at P1 with US-02 ready and one open deferred-findings issue, **When**
   the maintainer asks what next, **Then** the router names US-02 and, as a last entry, the
   deferred-findings issue with the command that lists them, and lets the maintainer decide
   the order; it starts neither.
2. **Given** no GitHub access, **When** the router runs, **Then** the count is unknown, not
   zero, and the reply says that GitHub was not checked.
3. **Given** an open Task whose title does not start with `Deferred review findings of`,
   **When** the router counts, **Then** it is not counted.

---

### User Story 2 - A product does not move its stage over open deferred findings (Priority: P1)

The maintainer asks `af-roadmap` to move the product from P1 to P2 while a deferred-findings
issue is open.

**Why this priority**: the stage gate is where an unresolved finding becomes expensive: the
product owner accepts the prototype at P2 and P3 derives the model from it; visual baselines
lock UI defects in.

**Independent Test**: the `af-roadmap` eval `pl-gate-deferred-refusal` and the test of the
gate in `factory_status.py`.

**Acceptance Scenarios**:

1. **Given** every story of the epic merged and one open deferred-findings issue, **When** the
   maintainer asks to move to P2, **Then** the stage stays P1, the agent names the issue and the
   three ways to resolve each finding, and changes no issue without the maintainer.
2. **Given** every finding of the issue resolved and the issue closed, **When** the
   maintainer asks to move, **Then** the gate passes (the other conditions of the gate apply as
   before).
3. **Given** a finding moved "to #N" where #N is another deferred-findings issue, **When** the
   gate is checked, **Then** the move does not count as resolved.

---

### User Story 3 - A deferred-findings issue belongs to the story's epic (Priority: P2)

`af-pr` defers the P2 and P3 findings of a story whose issue has a parent epic.

**Why this priority**: the epic's progress shows the open findings, and the gate's triage sees
where they come from; it is cheap.

**Independent Test**: the extended `af-pr` eval `en-defer-remarks`.

**Acceptance Scenarios**:

1. **Given** the story's issue has parent epic #E, **When** `af-pr` creates the
   deferred-findings issue, **Then** the new issue has parent #E.
2. **Given** the story's issue has no parent, **When** `af-pr` creates it, **Then** it has no
   parent.

### Edge Cases

- An owner without issue types (ADR-0043): the issues have no type and are still recognised
  by the title prefix.
- A deferred-findings issue holding only P3 findings is due like any other; closing it with
  "knowingly dropped" and a reason is a valid resolution.
- A finding that violates an FR or NFR: `af-triage` opens a Bug; the Task marks the finding
  "moved to #N".
- Core: the count and the `next` entry appear; there is no gate (core has no stages).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `factory_status.py` MUST report `github.open_deferred`, the number of open issues
  whose title starts with `Deferred review findings of`, whatever their type, and `null` when
  GitHub is unavailable.
- **FR-002**: With `open_deferred` above zero, `next` MUST end with an entry that lists them
  (`gh issue list --search "Deferred review findings of in:title" --state open`; the count
  itself matches the title prefix exactly) and says the maintainer decides whether one goes
  first; in products and in core.
- **FR-003**: In a product with `open_deferred` above zero, `factory_status.py` MUST report the
  gate `deferred-findings` with `blocks: stage` and a reason naming the count.
- **FR-004**: `af-factory` MUST treat `stage` as a block kind: a request to move the stage while
  a `stage` gate is closed is refused with the gate's reason, and `af-roadmap` named.
- **FR-005**: `af-roadmap` step 2 MUST, when moving the stage, refuse while any
  deferred-findings issue is open, and name the resolution of each finding: fixed (a commit),
  closed with a reason, or moved to a named roadmap item or issue of the next stage that is not
  a deferred-findings issue; duplicates may be consolidated; a finding that violates an FR or
  NFR goes through `af-triage`. It changes issues only on the maintainer's yes.
- **FR-006**: `af-pr` step 5 MUST create the deferred-findings issue as a sub-issue of the
  story issue's parent when it has one.
- **FR-007**: ADR-0054 (proposed) MUST record these decisions and supplement ADR-0041; the
  router and roadmap references (`skills/af-factory/references/status.md`), `docs/tech.md`
  where the router is described, and the ADR index MUST be updated.
- **FR-008**: The evals of FR-002–FR-006 MUST exist and pass: `af-factory` `en-open-deferred`,
  `af-roadmap` `pl-gate-deferred-refusal` (with a finding moved to another deferred-findings
  issue, AC US2/3), `af-pr` `en-defer-remarks` (extended, AC US3/1) and
  `en-defer-remarks-no-epic` (AC US3/2).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The tests of `factory_status.py` fail on `develop` and pass after the change for:
  the count by title prefix, `null` without GitHub, the `next` entry, the gate in a product and
  no gate in core.
- **SC-002**: The four evals of FR-008 pass every expectation.
- **SC-003**: In the pilot's state (eight open deferred-findings issues), the router would show
  eight and the stage would not move until they are resolved (shown by the fixture states).

## Assumptions

- The title prefix is the one `af-pr` writes today (`skills/af-pr/SKILL.md` step 5); the
  pilot's eight issues all use it.
- `gh issue list --json title` is available wherever `factory_status.py` already lists issues.
- `gh issue edit <n> --parent <epic>` sets the parent (the router's `issue-parent-mismatch`
  gate already names it).
- The pilot is not changed; it resolves its issues at its next stage move once it takes the new
  core.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #133 | issue, 2026-12-03 | the problem, options and done-when |
| ADR-0041 | deferred findings, `af-pr` step 5 | the issues this feature brings back |
| ADR-0040, ADR-0043 | issue types | Task vs Bug, owners without types |
| FR-04 (`proposed`), FR-25 (`accepted`), FR-26 | register | router, review, roadmap and stage gates |
| AdamixD/ai-factory-formula-maker #7, #9, #13, #15, #21, #25, #27, #30 | issues, 2026-12-03/04 | the evidence: eight open deferred-findings issues |
| #92, #111 | closed issues | core's deferred findings closed by hand |
