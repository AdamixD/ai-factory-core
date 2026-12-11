# Feature Specification: af-requirements catches up the requirements the consistency guard finds ended (#641)

**Feature Branch**: `fix/641-requirements-catch-up`

**Created**: 2026-12-11

**Status**: Draft

**Input**: Bug #641 (P2, epic E9 #534): `af-requirements` step 6 has no catch-up case for FRs whose roadmap
items all ended before the consistency guard (#398, ADR-0076; FR-47, rule 13 of `scripts/ci/check_roadmap.py`)
reached a product. After a sync that brings the guard, CI `Roadmap` fails on every `accepted` FR whose citing
items are all `done` or `dropped` (at least one `done`). Step 6 lets an agent set `implemented` only in the pull
request that implements the requirement, or when the maintainer accepts a row whose implementation is already on
`develop`, so a catch-up pull request for many FRs at once – ai-factory-report-service #67: 17 FRs, evidence pull
requests #15, #23, #31, #36, #41, #50, #53 – cannot meet its letter; its review finding R1-1 (P2) is deferred to
report-service #66. Expected: step 6 gets a catch-up case – the evidence it takes (the items' merged pull
requests) and one pull request for all such FRs – and `docs/runbooks/product-sync.md` names this step after a sync
that brings the guard.

## Clarifications

### Session 2026-12-11

No human answered in this session (a side session of the coordinator); each answer is the recommended one,
recorded with its reason, and is named in the hand-over for the maintainer to override at the pull request.

- Q: Does the catch-up need the maintainer's instruction before rows become `implemented`? → A: No. `implemented`
  is a status the agent sets itself (step 6, "Approval and workers" gates only `accepted`, `verified`,
  `deprecated` and a change request's decision); the rows are already `accepted`, FR-47 requires the status once
  the items ended, and the evidence on `develop` is the check. A worker may run it. (Report-service #66 offered
  "or the maintainer confirms the catch-up"; the skill now says it, so no confirmation is needed.)
- Q: Does the catch-up case also apply when the guard names a row outside a sync? → A: Yes, in place: when a pull
  request ends the last unfinished item that cites a row (it drops it, or the row's last `done` item lands in a
  pull request that is not the row's spec), that pull request sets the row `implemented` with the same evidence;
  only after a sync is it a separate pull request, because the sync pull request must stay within the sync's files.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A product catches up its ended requirements in one pull request (Priority: P1)

A product syncs from a core release without the guard (`v0.3.x`) to one with it (`v0.4.0` or later). The sync
pull request's CI `Roadmap` fails and names every `accepted` FR whose items have all ended. The agent follows
`af-requirements` step 6: it collects, for each named FR, its items and their merged pull requests on `develop`,
sets all those rows `implemented` in one documentation-only pull request whose description lists the evidence,
and merges it before the sync pull request.

**Why this priority**: this is the bug: the guard demands the status, and the skill does not say how to give it
to rows whose implementing pull requests are long merged; every product that syncs across the guard meets it.

**Independent Test**: in a product whose register has `accepted` rows cited only by ended items with merged pull
requests, the agent following step 6 sets exactly those rows `implemented` in one change, cites each item's merged
pull request in the description, and CI `Roadmap` then passes.

**Acceptance Scenarios**:

1. **Given** a sync pull request whose `Roadmap` check names `accepted` FRs whose items are all `done` or
   `dropped`, **When** the agent runs `af-requirements` for them, **Then** step 6 names the catch-up case, and the
   agent sets every such row `implemented` in one pull request, separate from the sync pull request.
2. **Given** the catch-up pull request, **When** a reviewer reads its description, **Then** it lists each row set
   `implemented` and, per done item that cites it, the item, its state and the merged pull request (and the spec
   directory when the item had one), each checked on `develop`.
3. **Given** a named FR one of whose `done` items has no merged pull request on `develop`, **When** the agent
   collects the evidence, **Then** that row stays `accepted` and the agent reports the gap and what settles it,
   while the other rows are still set.

---

### User Story 2 - The sync runbook names the catch-up (Priority: P2)

The person or agent merging a sync pull request that brings the guard reads `docs/runbooks/product-sync.md`. The
runbook says that the sync pull request's `Roadmap` check fails on such rows, that the fix is the catch-up of
`af-requirements` step 6 in a separate product pull request merged first, and how to check it with the release's
own guard before the sync merges.

**Why this priority**: without the runbook line the step is found only by reading the failure message and the
skill; the real case (report-service #67) found it by trial.

**Independent Test**: the runbook's section on required product changes names the catch-up, the skill step and
the order of the merges.

**Acceptance Scenarios**:

1. **Given** a sync pull request into a product whose `develop` predates the guard, **When** its `Roadmap` check
   fails naming `accepted` FRs, **Then** the runbook names `af-requirements` step 6 (catch-up), a separate pull
   request merged before the sync, and the release's `check_roadmap.py` from the sync branch as the check.

---

### Edge Cases

- A named FR is also cited by a `proposed` sibling: rule 13 names only `accepted` rows; `proposed` rows wait for the
  maintainer and the catch-up never touches them.
- An FR cited by a `dropped` item and a `done` item: the `dropped` item needs no pull request; the `done` one does.
- One merged pull request is evidence for several items or FRs (report-service #15 for 15 FRs): it is listed once
  per item, as the guard reads items.
- A `done` item without a merged pull request (closed by hand, or merged outside `develop`): the row stays
  `accepted`; the agent names the gap, and the maintainer either points to the evidence or corrects the roadmap
  through `af-roadmap`; the guard stays red until then.
- The guard names an FR outside a sync – the pull request that ends the last unfinished item citing it (drops it,
  or sets it `done` without being the row's spec): that pull request sets the row with the same evidence (catch-up
  in place); no separate pull request.
- Core itself: the guard is in core since `v0.4.0`, so the case arises only in place, as above.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `af-requirements` step 6 MUST have a catch-up case for rows that are `accepted` and that the guard of
  core ADR-0076 names (every item citing the row `done` or `dropped`, at least one `done`), whose `done` items were
  merged in earlier pull requests.
- **FR-002**: The catch-up case MUST name its evidence: for each row, every roadmap item that cites it with its
  state, and for each `done` item its merged pull request into `develop` (and its spec directory when the item
  took the full path), each checked on `develop`.
- **FR-003**: A row whose evidence is incomplete (a `done` item without a merged pull request on `develop`) MUST
  stay `accepted`; the agent MUST name the gap and what settles it.
- **FR-004**: The catch-up MUST set all such rows in one pull request that changes only their statuses; its
  description lists each row and its evidence. After a sync that brings the guard, that pull request is separate
  from the sync pull request (which must stay within the sync's files) and merges before it.
- **FR-005**: The catch-up MUST NOT change a `proposed` row or any status that needs the maintainer's instruction
  ("Approval and workers"), and it MUST NOT itself need such an instruction: `implemented` stays the agent's
  status, so a worker may run it.
- **FR-008**: Outside a sync, the pull request that ends the last unfinished item citing an `accepted` row (and is
  not the row's implementing pull request) MUST set the row `implemented` in place, with the same evidence.
- **FR-006**: `docs/runbooks/product-sync.md` MUST name the catch-up as a required product change of a sync that
  brings the guard: the failing check, the skill step, the separate pull request merged first, and the check with
  the release's `check_roadmap.py` from the sync branch.
- **FR-007**: `af-requirements`' evals MUST cover the catch-up: rows set with evidence, a row left `accepted`
  without it, a `proposed` row untouched.

### Key Entities

- **Requirement row**: an FR of `docs/requirements/requirements.md` with its status.
- **Roadmap item**: a row of `docs/roadmap.md` citing FRs, with a state and an issue.
- **Evidence**: an item's merged pull request into `develop` (and spec directory), read from GitHub and `develop`.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A catch-up like report-service #67 (17 FRs, 7 evidence pull requests) meets the letter of step 6:
  a review against the skill finds no deviation (report-service #66 can be closed).
- **SC-002**: The sync runbook names the catch-up in one place a reader of the failing sync reaches (required
  product changes).
- **SC-003**: The eval of the catch-up lists only rows with complete evidence as `implemented`, and CI `Roadmap`
  of the fixture fails only on the row without evidence afterwards.

## Assumptions

- `implemented` stays a status the agent sets itself (step 6); the catch-up needs no new maintainer decision,
  because the rows are already `accepted` and FR-47 requires the status once the items ended.
- No new requirement, change request or ADR: the fix makes the skill and the runbook carry out FR-47 and
  ADR-0076; FR-31 (the roadmap) and FR-47 (the guard) keep their wording.
- The catch-up pull request is documentation-only and follows the lean path (core ADR-0019) in a product.
- `scripts/ci/check_roadmap.py` and its message stay as they are (the message already names `af-requirements`).

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #641 | issue body, 2026-12-11 | the bug, expected result |
| FR-47 | register | the guard: an `accepted` FR whose items ended must be `implemented` |
| FR-31 | register | the roadmap the guard reads |
| ADR-0076 | accepted 2026-12-09 | the consistency guard and rule 13 |
| #354 | af-requirements step 6 | the existing case "accepted after implementation" and its evidence |
| https://github.com/AdamixD/ai-factory-report-service/pull/67 | merged 2026-12-11 | the real catch-up (17 FRs) and its evidence list |
| https://github.com/AdamixD/ai-factory-report-service/issues/66 | 2026-12-11 | the deferred review finding R1-1 |
| docs/runbooks/product-sync.md | "Required product changes" | where the runbook names the step |
