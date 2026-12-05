# Feature Specification: Core roadmap in the repository with core's stages

**Feature Branch**: `feat/184-core-roadmap`

**Created**: 2026-12-05

**Status**: Draft

**Input**: Issue #184 (type User Story, sub-issue of the epic #182): implement ADR-0044
(accepted 2026-12-02, issues #118 and #120, pull requests #119 and #121). Grounded input:
ADR-0044 itself, the maintainer's approval on 2026-12-05 of the migration list (core's stages,
the epics, the open core items of the design vault and the new issues of ADR-0058), and the
feature grilling of the same day. Cited: FR-22, FR-26, FR-30, ADR-0025, ADR-0033, ADR-0040,
ADR-0043, ADR-0044, ADR-0054, ADR-0058.

## Clarifications

### Session 2026-12-05 (maintainer, migration list and feature grilling)

- Q: Which stages does core's roadmap use? → A: Core's milestones `KM2, KM3, KM3b, KM4, KM5`
  (the IDs of its former phase summary), current `KM2`; each stage ends at a release tag or a
  recorded milestone, so the gate names the tag.
- Q: How are core's epics cut? → A: One epic per stage (the stage's release); the stage's work
  items are its user stories and tasks. Now holds the current stage's epic (E2, issue #182)
  and its items; finished work before the roadmap is one `done` epic in Done (E1).
- Q: May Next and Later hold user stories and tasks under their epics? → A: Yes, written into
  the format: core needs rows for the open issues of later stages (#144, #167, …) so that the
  router's `not-in-roadmap` gate finds them; issues are still created just in time, except
  those that already exist or that the maintainer asks for (the five items of ADR-0058).
- Q: Do open deferred-findings issues block a core stage move? → A: Not in this feature:
  ADR-0054 ("Core has no stages and no gate") stands. Whether the gate applies to core's
  stages too is decided by a new ADR in task T-02 (#190), before the release `v0.1.0`.
- Q: How do migrated items keep their trace to the design vault? → A: Notes carries
  `vault: F<n>.<m>`; core never cites a vault task as the current state (ADR-0044).
- Q: Which open items move from the design vault? → A: The core items F1.13, F1.20, F2.1a,
  F2.1b, F2.2, F2.3, F2.4, F2.5, F2.6, F2.7, F2.8, F2.9, F2.10, F2.11, F2.12, F2.13, the core
  side of F3.11 and F3.12, and F4.1; the vault keeps research, the pilot and its own ecosystem.
- Q: How does FR-26 change? → A: Through `af-requirements`: change request CR-005 adds FR-31
  (FR-26 extended to core); the maintainer accepts it separately, which deprecates FR-26.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A contributor reads core's plan in the repository (Priority: P1)

A developer who does not see the design vault opens core and asks what to build next.

**Why this priority**: ADR-0044's first driver: one plan in the repository for every
contributor and agent; today `docs/roadmap.md` is a phase summary and the detail lives in the
vault.

**Independent Test**: `python3 scripts/ci/check_roadmap.py` passes on core; the `af-factory`
eval `en-core-develop` names stage KM2 and the current epic from the roadmap.

**Acceptance Scenarios**:

1. **Given** core on `develop`, **When** CI `Roadmap` runs, **Then** it checks core's
   `docs/roadmap.md` in the `af-roadmap` format with core's stages and passes.
2. **Given** core's roadmap with stage KM2 and the epic E2 in Now, **When**
   `python3 scripts/factory_status.py --json` runs, **Then** `stage.current` is `KM2` with the
   gate and "Done when", and `roadmap.epic` is E2 with its issue.
3. **Given** a core roadmap whose Stages list holds the product stages `P0a … P5`, **When** CI
   `Roadmap` runs, **Then** it fails and names core's list.

---

### User Story 2 - Core work runs through the products' roadmap gates (Priority: P1)

A developer starts a `feat/` branch in core.

**Why this priority**: ADR-0044's second driver: core exercises the products' mechanisms; a
feature that no item names would bypass the plan.

**Independent Test**: the tests of `factory_status.py` for core.

**Acceptance Scenarios**:

1. **Given** a core `feat/` branch whose issue is in no roadmap item, **When** the router
   runs, **Then** the gate `not-in-roadmap` blocks `specify`.
2. **Given** a core branch whose issue is a Now item with a parent other than the current
   epic's issue, **When** the router runs with GitHub, **Then** the gate
   `issue-parent-mismatch` names the epic.
3. **Given** core on `develop` with a `ready` item in Now, **When** the router runs, **Then**
   the next step is `af-grilling` at feature level for that item.
4. **Given** core with an open deferred-findings issue, **When** the router runs, **Then** it
   names the issue beside the next work and reports no gate (ADR-0054, until T-02).

---

### User Story 3 - The maintainer refreshes core's plan with af-roadmap (Priority: P2)

After a core user story merges, the maintainer asks for the plan to be refreshed.

**Why this priority**: the roadmap stays true only when its one writer supports core.

**Independent Test**: the `af-roadmap` eval `en-core-refresh`.

**Acceptance Scenarios**:

1. **Given** core with US-01 merged, **When** `af-roadmap` refreshes the plan, **Then** US-01
   is `done`, an item whose `after` items are all done becomes `ready`, the stages stay
   `KM2 … KM5`, and only `docs/roadmap.md` changes.
2. **Given** a refresh in core, **When** it proposes issues, **Then** it asks before creating
   any and gives each new item issue the current epic's issue as parent.

### Edge Cases

- Core without `docs/roadmap.md` (a fork, an old clone): the check passes as in a product, and
  the router names `af-roadmap`.
- A `needs-clarification` item in core cites a core stage in `decide-at:` (`decide-at: KM3`);
  a product stage there is an error.
- A product's roadmap is unchanged: same stages, same rules; the only shared change is that
  `decide-at:` accepts any stage of the repository's list.
- FR-31 stays `proposed` until the maintainer accepts CR-005; the roadmap cites FR-31 for
  US-01 and FR-26 for the finished work, and the acceptance pull request moves FR-26's
  citations to FR-31.
- Existing core issues keep their titles; only their type and parent follow the roadmap
  (ADR-0040: the roadmap wins).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `scripts/ci/check_roadmap.py` MUST check core's `docs/roadmap.md` with the
  stage list `KM2, KM3, KM3b, KM4, KM5` and every other rule of a product's roadmap, and MUST
  accept a `decide-at:` stage only from the repository's list.
- **FR-002**: Core's CI MUST run CI `Roadmap` on core.
- **FR-003**: `scripts/factory_status.py` MUST read core's stage, current epic, ready and due
  items from its roadmap; apply `not-in-roadmap` to core `feat/` branches and
  `issue-parent-mismatch` to core's Now items; name the first ready item (or `af-roadmap`) as
  the next step on `develop`; and keep the deferred-findings gate for products only.
- **FR-004**: `af-roadmap` MUST be installed in core and support `kind: core`: core's stages,
  their gates (release tags), one epic per stage, items in Next and Later, the vault trace in
  Notes, and no sources or product-stage evidence.
- **FR-005**: `af-factory` MUST route core work by the roadmap as in a product (the feature
  row, `not-in-roadmap`, the status reference) instead of "core has no roadmap gate".
- **FR-006**: Core's `docs/roadmap.md` MUST be written in the format with the open core items
  of the design vault, each with `vault: F<n>.<m>` in Notes, the epics #182 and #183, and the
  items' existing issues.
- **FR-007**: The requirement FR-26 MUST be changed through `af-requirements`: change request
  CR-005 and a new row FR-31, both `proposed`.
- **FR-008**: The evals of ADR-0044's confirmation MUST exist and pass: `af-roadmap`
  `en-core-refresh` and `af-factory` `en-core-develop` (updated for the roadmap), on fixtures
  built from core.
- **FR-009**: `AGENTS.md`, `docs/tech.md`, `docs/structure.md`, `docs/product.md`
  and `docs/GLOSSARY.md` MUST describe the new state (the init smoke's assertions on a
  product's status stay valid: a product's roadmap is unchanged).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: `check_roadmap.py` passes on core's roadmap and fails on a core roadmap with the
  product stages; each rule of FR-001 and FR-003 has a test.
- **SC-002**: The two evals of FR-008 pass every expectation.
- **SC-003**: Every open issue of core that is not a Bug or a deferred-findings issue is named
  by a roadmap item (a review of `gh issue list` against the roadmap).

## Assumptions

- The maintainer's approval of 2026-12-05 fixes the item list; later changes go through
  `af-roadmap`.
- `gh issue edit --parent` and `--type` work on core's owner (used for #164, #151 and the
  sub-issues on 2026-12-05).
- Products are unchanged by this feature; they take the shared script changes with their next
  core update.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| ADR-0044 | `docs/adr/ADR-0044-core-roadmap-in-the-repository-with-a-one-way-sync-to-the-design-vault.md`, accepted 2026-12-02 | the scope and its confirmation |
| #184, #182, #183, #190 | issues, 2026-12-05 | the user story, the epics, the deferred-gate task |
| ADR-0025, ADR-0040, ADR-0043 | roadmap, work item types, issue types | the format extended to core |
| ADR-0054 | deferred findings at the stage gate | the gate kept product-only (T-02) |
| ADR-0058 | guardrail enforcement, accepted 2026-12-05 | the issues #185–#189 under E3 |
| FR-26 | `docs/requirements/requirements.md` | the requirement changed (CR-005) |
| Design vault, `01 Plan/M5 Roadmapa i pilotaż.md` | maintainer's vault, 2026-12-05 | the open core items migrated (traced as `vault: F<n>.<m>`) |
