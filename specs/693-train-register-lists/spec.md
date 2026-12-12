# Feature Specification: The merge train stops less on register conflicts (#693)

**Feature Branch**: `feat/693-train-register-lists`

**Created**: 2026-12-12

**Status**: Draft

**Input**: Task T-108 (#693, epic E9 #534). The maintainer asked on 2026-12-12 for fewer manual stops of the merge
train ("1, 2, 3", in the coordinator session). The row as planned reads: the train merges `develop` into a pull
request's branch with the register driver and pushes it, and a base merge whose only conflicts are register rows
needs no technical review round. A recon of that day's merges showed that both already hold. The train
(`scripts/merge-pr.sh` → `scripts/update-pr-branch.sh`) merges with the register driver and pushes, and
`scripts/ci/check_review_record.py` re-merges every base merge with the same driver, so a merge the driver resolves
needs no round. The train's merges `f04f2683` (#685), `36c496f9` (#676), `5fc45e24` (#678) and `eb322748` (#672)
each had text conflicts only in a register. Each merged cleanly with the driver and passed CI `Review record`
without a round.

The real causes of that day's manual stops and rounds were these:

- **(a)** The register driver (`scripts/merge_registers.py`, ADR-0073) stops when both sides changed the same cell. The
  case seen is a cell that holds a list of IDs, where each side only added one: the ADR index's "Refined by" when
  two branches each add an ADR that refines the same ADR. It happened in #680 (merge `9c946632`, ADR-0062: base
  `ADR-0084, ADR-0097`, one side `+ ADR-0116`, the other `+ ADR-0117`) and in #685 (merge `25be45e4`, ADR-0097).
- **(b)** `merge-pr.sh --dry-run` says only that it "would update". It does not predict whether the update will
  be clean. When the update stops, its message lists the unmerged files without telling a register row the
  driver cannot merge from a conflict in another file.
- **(c)** `af-code-review` defines a clean merge as "git's own merge of its parents" and never mentions the
  driver. `af-merge` names only two of the four registers. Agents take GitHub's "conflicting" for a real conflict,
  merge by hand ahead of the train and plan a round.

The scope was settled by the coordinator, acting as product-owner proxy, on 2026-12-12 after the recon:

- (a) The driver merges an ID-list cell as the union when each side only added IDs. A new ADR-0120 records
  this. It is proposed and refines ADR-0073.
- (b) The dry run predicts the update without pushing or changing anything. The update's conflict message
  names register rows apart from other files.
- (c) The wording of `af-code-review`, `af-merge` and `docs/tech.md` changes. The round rule itself stays
  the same.
- The roadmap row of T-108 and issue #693 are reworded to this scope.

## Clarifications

### Session 2026-12-12

No human answered in this session (a side session of the coordinator); the answers are the coordinator's
decisions as product-owner proxy.

- Q: Is the scope the recon's (a) union, (b) prediction and split message, (c) wording, instead of the row as
  planned? → A: Yes: the maintainer's goal is "fewer manual stops of the train", and the recon shows the real
  causes; reword the row and #693 in this pull request. ADR-0120 (allocated by the coordinator) refines ADR-0073.
- Q: When does the union apply? → A: Only when each side only added IDs; any removal or reorder stays a conflict.
- Q: May the prediction push or change anything? → A: No: it pushes nothing and changes no branch or checkout.
- Q: When `merge-pr.sh --dry-run` predicts that the update would stop, does it exit 3 instead of 0? → A: Yes,
  exit 3, documented in `merge-pr.sh`'s usage and in `af-merge`.
- Q: Which cells take the union – every ID-list cell or only "Refined by"? → A: Every cell that is purely a
  comma-separated list of distinct IDs on all three sides; a cell with any other text stays a conflict as before,
  such as a "Source" like `grilling of #200; ADR-0062; CR-031 (US-55, …)`, which gets its own test.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Two branches that each add an ID to the same list merge without a stop (Priority: P1)

Two pull requests each add a refining ADR to the same accepted ADR. Each adds its own ID to that ADR's
"Refined by" cell in the ADR index. The first one merges. When the train updates the second, the driver keeps both
IDs in the cell, the update succeeds and the train goes on. No one merges by hand, and the review record needs no
new round, because the merge is the driver's own.

**Why this priority**: this is the only register conflict seen on 2026-12-12 that the driver could not resolve.
It happened twice in one day. Each time it forced a hand merge and a technical review round.

**Independent Test**: the driver's unit tests merge three versions of an ADR index in which each side added a
different ID to the same "Refined by" cell, and expect one clean row with both IDs. The train's update test does
the same through a throwaway remote and expects exit 0 and the pushed head to hold both IDs.

**Acceptance Scenarios**:

1. **Given** a base cell `ADR-0084, ADR-0097`, one side `ADR-0084, ADR-0097, ADR-0117` and the other
   `ADR-0084, ADR-0097, ADR-0116`, **When** the driver merges them, **Then** the cell is
   `ADR-0084, ADR-0097, ADR-0116, ADR-0117` and the merge is clean.
2. **Given** a base cell `–` (no IDs) and each side adding a different ID, **When** the driver merges them,
   **Then** the cell holds both IDs and the merge is clean.
3. **Given** both sides adding the same ID (and one side another), **When** the driver merges them, **Then**
   the shared ID appears once.
4. **Given** the train's update of a pull request whose only conflict with `develop` is such a cell, **When**
   CI `Review record` checks the pushed head, **Then** it reports no merge that needs a round.

---

### User Story 2 - A real change to a list still stops the merge (Priority: P1)

If one side removes an ID from a list, or puts the IDs in another order, while the other side adds one, the
driver does not guess. It stops with a conflict on that row, as it does today, and names the ID and the column.

**Why this priority**: removing an ID from "Refined by", or a dependency from a roadmap row's "After", is a
decision. A union would silently undo it. The rule stays narrow, so a resolution the driver makes is always one
no reviewer would need to see.

**Independent Test**: the driver's unit tests cover a removal against an addition, a reorder against an
addition, a cell that is not a list of IDs (free text) and a list holding anything that is not an ID. Each one
still conflicts and names the row's ID.

**Acceptance Scenarios**:

1. **Given** a base `FR-01, FR-02`, one side `FR-01` and the other `FR-01, FR-02, FR-03`, **When** the driver
   merges, **Then** it reports a conflict on that row's ID naming the column.
2. **Given** a base `FR-01, FR-02`, one side `FR-02, FR-01, FR-03` and the other `FR-01, FR-02, FR-04`, **When**
   the driver merges, **Then** it reports a conflict.
3. **Given** a cell of prose (or `FR-14 → FR-26`) changed differently on both sides, **When** the driver merges,
   **Then** it reports a conflict, as today.
4. **Given** a "Source" cell that mixes IDs with other text (`grilling of #200; ADR-0062; CR-031 (US-55, …)`)
   and each side adding a different ID to it, **When** the driver merges, **Then** it reports a conflict.

---

### User Story 3 - The dry run says whether the update will stop, and the stop says why (Priority: P2)

Before asking the maintainer to merge, the coordinator runs the train's dry run, as `af-merge` asks. If the pull
request is behind `develop`, the dry run reports one of two predictions. Either the update will be clean (and
then GitHub's "conflicting" is only rows the driver merges), or the update will stop, with the register rows the
driver cannot merge (file and ID) listed apart from the other conflicting files. In both cases the dry run
pushes nothing and changes no branch or checkout. When a real update stops, its message is split the same way.
It names how to merge by hand with the driver and that the resolution then needs a technical round.

**Why this priority**: with the prediction, the coordinator neither merges by hand ahead of the train, which
costs a round when the merge is not exactly the driver's, nor finds the stop only when the real update runs.

**Independent Test**: the update script's test runs the prediction against a throwaway remote, for a
clean case, a register-row conflict and a conflict in another file. It checks the output and exit code, and
checks that the remote's refs, the caller's branch, its working tree and its worktree list are unchanged. The
merge-train script's dry run is read for the call and the line it prints.

**Acceptance Scenarios**:

1. **Given** a head behind the base whose only text conflicts are register rows the driver merges, **When** the
   prediction runs, **Then** it exits 0 and says the update will be clean, and no ref on the remote changes.
2. **Given** a head whose update hits a register row both sides changed differently, **When** the prediction
   runs, **Then** it exits 3 and names the file and the row's ID under register rows.
3. **Given** a head whose update conflicts in an ordinary file, **When** the prediction runs, **Then** it exits 3
   and names that file under other files.
4. **Given** the same conflict in a real update, **When** the update stops, **Then** its error names the
   register rows and the other files apart, and the way to merge by hand with the register driver.
5. **Given** `merge-pr.sh <pr> --dry-run` for a pull request behind `develop`, **When** the prediction says
   the update would stop, **Then** the dry run reports it and exits non-zero, so `af-merge` step 2 stops before
   asking the maintainer.

---

### User Story 4 - The review rule says in words what the check already does (Priority: P3)

A coordinator or reviewer reads `af-code-review` and `af-merge`. They learn that a merge of the base is clean
when the register driver gives its tree, whatever GitHub shows and whether the train or a set-up clone made it.
Such a merge needs no round. They also learn that all four registers are merged this way.

**Why this priority**: the check already behaves like this. Only the words lag behind it, and that gap led agents
to plan rounds that were not needed.

**Independent Test**: the skill texts and `docs/tech.md` name the driver in the clean-merge rule and list the
four `merge=register` files. The generated copies are in sync (`factory_sync.py --check`).

**Acceptance Scenarios**:

1. **Given** `af-code-review`'s technical-round rule, **When** it is read, **Then** it says that "git's own merge"
   is the merge with the register driver and that a conflict GitHub shows in a register is not a resolved conflict.
2. **Given** `af-merge`, **When** it is read, **Then** it names every `merge=register` file and says that the dry
   run predicts the update.

### Edge Cases

- A cell is a list in the base but prose on one side: that is not a list on all three sides, so a clash stays a conflict.
- An empty list is written `–` (the registers' placeholder), `-` or left empty. All three count as "no IDs".
  A merged list is never empty, because each side only added IDs.
- IDs are written as links (`[ADR-0062](ADR-0062-….md)`): a cell holding links is not an ID list, and a clash
  in it stays a conflict. The registers write bare IDs in list cells.
- A list repeats an ID on one side: not a list of distinct IDs, so a clash stays a conflict.
- Order: when the base and both sides are each in ascending ID order, the union is in ascending order. Otherwise
  the current side's list comes first, then the other side's new IDs in its order. The base's order is kept
  either way, because neither side may reorder.
- The prediction runs on a clone without the register driver set up: it uses the train's own driver, as the update
  does, so its answer matches the update's.
- A head that already contains the base: the prediction says there is nothing to update and exits 0.
- A release dry run (`--release`) never updates and never predicts.
- `git merge-tree --write-tree` needs git ≥ 2.38. The review-record check already requires it, so this adds no new requirement.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The register driver MUST merge a cell that both sides changed differently, when on all three sides
  the cell is purely a comma-separated list of distinct IDs (or empty), with no other text, and each side's list is the base's list with IDs
  added. The result is the union with each ID once.
- **FR-002**: The register driver MUST keep reporting a conflict on the row, naming the ID and the column, when
  either side removed or reordered IDs of the list, or when any side's cell is not such a list.
- **FR-003**: The union MUST be ordered as follows. When the base and both sides are each in ascending ID order,
  the union is in ascending ID order. Otherwise it is the current side's list followed by the other side's new
  IDs in their order.
- **FR-004**: `scripts/update-pr-branch.sh` MUST offer a prediction mode. It runs the update's own merge (the
  head into the base tip with the register driver, in the update's temporary detached worktree) and stops before
  the push. It reports "up to date", "clean", or "conflict" with the register rows (file and ID) and the other
  files listed apart. It exits 0 for up to date or clean and 3 for a conflict. It pushes nothing and leaves no
  ref, branch or worktree behind.
- **FR-005**: When a real update stops on a conflict, its error MUST name the register rows (file and ID) apart
  from the other files. It MUST also name how to merge by hand with the register driver, and that the resolution
  needs a technical `base merge` round.
- **FR-006**: `scripts/merge-pr.sh --dry-run` MUST, for a pull request into `develop` (or a hotfix) that is
  behind its base, run the prediction and print it. When the prediction is a conflict, the dry run MUST exit
  with the update's failure code (3) instead of 0, and its usage text and `af-merge` MUST say so. Nothing is
  pushed or changed.
- **FR-007**: `af-code-review` MUST say that a clean merge of the base is git's merge with the register driver,
  that a register conflict GitHub shows is not a resolved conflict, and that such a merge needs no round,
  whether the train or a set-up clone made it. The round rule itself MUST NOT change.
- **FR-008**: `af-merge` MUST name every `merge=register` file (the requirements register, the change requests,
  the ADR index and the roadmap) and the dry run's prediction.
- **FR-009**: A new ADR-0120 (status `proposed`) MUST record the ID-list union and refine ADR-0073. The ADR
  index's row for ADR-0073 MUST name it under "Refined by".
- **FR-010**: `docs/tech.md` (shared registers and the merge train) and the merge-train contracts MUST
  describe the union, the prediction and the split conflict message.
- **FR-011**: The roadmap row of T-108 and issue #693 MUST be reworded to this scope, citing the recon's evidence.
- **FR-012**: Products MUST get the change through the existing managed copies (`scripts/merge_registers.py`,
  `scripts/update-pr-branch.sh` and `scripts/merge-pr.sh` in `stacks/common/stack.yaml`) and the synced skills,
  with no new managed path.

### Key Entities

- **ID-list cell**: a register table cell that holds, comma-separated, distinct IDs of the kinds the driver keys
  rows by (`FR-NN`, `NFR-NN`, `CR-NNN`, `ADR-NNNN`, `E<n>`, `US-NN`, `T-NN`), or the empty placeholder.
- **Prediction**: the result of merging a head into the base tip with the driver without writing a branch. It is
  up to date, clean, or a conflict with register rows and other files.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Re-merging the parents of `9c946632` with the new driver reports no conflict in
  `docs/adr/README.md`. Before the change it reported the ADR-0062 row. The other three conflicting files stay
  conflicts.
- **SC-002**: Every case that conflicts in today's driver tests still conflicts, apart from the new list union.
  No existing test case changes its expected outcome.
- **SC-003**: The prediction leaves the remote's refs, the caller's branch, working tree, refs and worktree list
  exactly as they were. The test compares them before and after.
- **SC-004**: A pull request whose only conflicts are register rows the driver merges takes no technical round
  and no hand merge. This is the same as today for the four merges above, and now also for the "Refined by" case.

## Assumptions

- Comma-plus-space is the registers' list separator. A cell separated otherwise is not a list, and its clash
  stays a conflict.
- The union is right for every ID-list column of the four registers ("Refined by", a requirement's "Source", a
  roadmap row's "FR" and "After"). In each of them, two added IDs are two independent facts.
- GitHub's view of a pull request as conflicting cannot change: its server-side merge ignores merge drivers
  (ADR-0003). This feature only stops that view from costing manual work.
- The coordinator's answers, as product-owner proxy, stand for the maintainer's in this side session. The
  maintainer accepts ADR-0120.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #693 | issue body, 2026-12-12 | the task and its first scope |
| T-108 | `docs/roadmap.md` Now, E9 (`57d248ad`) | the roadmap row to reword |
| ADR-0073 | the register driver's cell merge | what the union refines |
| ADR-0003 | GitHub ignores merge drivers; the train updates locally | why GitHub shows conflicts the train merges |
| ADR-0071 | technical rounds, a clean merge needs none | the round rule that stays |
| #680 | merge `9c946632`, ADR-0062 "Refined by" | evidence for the union |
| #685 | merges `25be45e4` (ADR-0097 "Refined by") and `f04f2683` (clean with the driver) | evidence for the union and for today's train |
| #672, #676, #678 | merges `eb322748`, `36c496f9`, `5fc45e24` | register-only text conflicts the train already merges, Review record passed |
| #659 | merges `adc83e30`, `649492e5` | real conflicts outside the registers, which stay with a human |
