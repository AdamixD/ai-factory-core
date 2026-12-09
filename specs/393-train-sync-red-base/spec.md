# Feature Specification: The merge train takes the sync that fixes a red develop (#393)

**Feature Branch**: `fix/393-train-sync-red-base`

**Created**: 2026-12-09

**Status**: Draft

**Input**: Bug #393 from the pilot report-service run2. The product was bootstrapped from v0.3.0 at
`7a3429b`, and its dispatched `fastapi` run failed on #382, so its `develop` was red because of a
managed file. The sync pull request AdamixD/ai-factory-report-service#11 (v0.3.2) had every check
green, `API image` included, but `scripts/merge-pr.sh` stopped at step 2: "develop is not green;
fix develop before merging anything". The fix could arrive only through that pull request. It was
merged once outside the train with the maintainer's approval (`515a74c`). Defect of FR-07 (sync
through pull requests) and NFR-03 (merges only through the merge train): a product cannot take a
sync through the train.

## Clarifications

### Session 2026-12-09 (triage; the variant was left to this session by the coordinating session)

- Q: Is this a defect or a requirements change? → A: Defect: NFR-03 requires every merge to go
  through the train, and FR-07 requires core's changes to reach products through sync pull
  requests; with a `develop` made red by core, neither holds.
- Q: Which variant: an exemption for the sync pull request, or counting on the base only the
  checks that pass on the head? → A: the exemption. Why not the other:
  - any pull request with a green head where the base is red would merge onto a red base, a
    product change included;
  - a check that does not run on the head (another path filter) would drop the base's failure
    without anyone seeing it.
- Q: Which sync pull requests? → A: only one the helper `scripts/ci/sync_exemption.py`, taken from
  the base as the three exempt checks take it, finds exempt: only files sync owns, the lock at the
  branch's tag, no downgrade. `Core sync` from the base's `core-sync.yml` must also be present,
  since it proves the changed files are core's at that tag. A sync that also carries a product
  change stays refused; the train names the helper's reason.
- Q: Which red base? → A: only failed checks. Missing checks, a timeout, and `main` (`--release`,
  `--hotfix`) are refused as before: nothing shows that core caused them.
- Q: The product runs its own managed copy of the train; how does the first fixed sync merge?
  → A: products whose train predates v0.3.3 run the sync branch's own train once, from a
  temporary worktree of the clone. `Core sync` green on the head proves that file is core's at
  the tag. The product-sync runbook gives the commands, and later syncs use `develop`'s train.
- Q: An ADR? → A: Yes. The rule refines the accepted ADR-0002 ("a red `develop` stops the
  train") and extends ADR-0064 to the train's step 2; ADR-0077 was written `proposed` and
  accepted by the maintainer on 2026-12-09.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A product takes the sync that fixes its red develop (Priority: P1)

A product's `develop` is red only because of a file core manages. The core release that fixes it
arrives as a sync pull request with green checks. The maintainer merges it with `af-merge`, and
`develop` turns green.

**Why this priority**: without it, the product has no merge path at all: every pull request is
refused while `develop` is red, and only the sync can fix it.

**Independent Test**: `scripts/tests/test_merge_pr_sync_red_base.sh` runs the train with a fake
`gh` against a local product clone.

**Acceptance Scenarios**:

1. **Given** a red `develop` and a sync pull request whose diff the base's helper finds exempt,
   whose head is green and whose `Core sync` comes from the base's `core-sync.yml`, **When** the
   train runs, **Then** it merges that head and says that the sync exemption applies.
2. **Given** a red `develop`, **When** the train runs for a feature pull request, or a sync pull
   request that also changes a product file, **Then** it refuses (exit 1), names the red base
   and, for the sync, the helper's reason, and merges nothing.
3. **Given** a red `develop` and an exempt sync pull request, **When** its head is red, its
   `Core sync` is missing, or the base has no `core-sync.yml` or no helper, **Then** the train
   does not merge (exit 2 for the red head, 1 otherwise).
4. **Given** a `develop` without checks, **When** the train runs for an exempt sync pull
   request, **Then** it refuses as before.
5. **Given** a red `develop`, **When** `--dry-run` runs for an exempt sync pull request, **Then**
   it exits 0, merges nothing and prints the helper's decision; for a feature pull request it
   reports the base as before.

### Edge Cases

- The head moves or is updated with `develop` during the rounds: before the merge the train runs
  the helper again on the head it merges.
- A sync that needs a product change in the same merge (a breaking core change): not exempt; the
  runbook sends the maintainer to a core issue.
- In core itself no head is a `sync/` branch, so nothing changes there.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Into `develop`, when the base tip's checks fail, `scripts/merge-pr.sh` MUST go on
  for a head `sync/<N>-core-vX.Y.Z` that the base's `scripts/ci/sync_exemption.py` finds exempt,
  and MUST refuse any other pull request as before, naming the helper's reason for a `sync/`
  head.
- **FR-002**: Under that exemption the train MUST still require green checks on the head it
  merges and a `Core sync` check run from the base's `core-sync.yml` (a base without it refuses),
  and MUST run the helper again on that head before merging.
- **FR-003**: Missing base checks, a timeout and `--release` or `--hotfix` MUST be refused as
  before; `--dry-run` MUST print the helper's decision for a red base and a `sync/` head.
- **FR-004**: A shell test MUST cover FR-001 to FR-003, and a unit test MUST pin the train's
  bash copy of `SYNC_BRANCH` to `process_rules.SYNC_BRANCH`.
- **FR-005**: `docs/runbooks/product-sync.md` MUST name the case and the one-off recovery for a
  product whose train predates the rule; `docs/tech.md` MUST describe the rule; an ADR MUST record it
  (written `proposed`, accepted by the maintainer).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The shell test fails on `develop` (`852ba64`) for the exempt sync pull request (and
  its messages) and passes with the fix.
- **SC-002**: The other merge train tests and every core check of `AGENTS.md` pass.

## Assumptions

- Not breaking (ADR-0074): `scripts/merge-pr.sh` is a managed file products run; it refuses
  nothing it took before and takes one more case; no file, option or exit code goes.
- The train runs from a clone that can fetch the base and the head (it already does for the
  local update, ADR-0003).

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #393 | Bug, 2026-12-09 | the report, cause, scope |
| AdamixD/ai-factory-report-service#11 | report-service run2, sync to v0.3.2; commit `515a74c` | the deadlock and the merge outside the train |
| #382 | Bug, v0.3.1 | the managed check that turned `develop` red |
| FR-07 | `docs/requirements/requirements.md` | sync through pull requests |
| NFR-03 | `docs/requirements/requirements.md` | merges only through the merge train |
| ADR-0002 | accepted | the merge train and its green base |
| ADR-0064 | accepted | the sync exemption and `Core sync` |
| ADR-0070 | accepted | no check override in the train |
| ADR-0074 | accepted | the breaking-change self-assessment |
| ADR-0077 | accepted 2026-12-09 | this decision |
