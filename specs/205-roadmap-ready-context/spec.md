# Feature Specification: An item becomes ready only when its context is in the repository

**Feature Branch**: `feat/205-roadmap-ready-context`

**Created**: 2026-12-06

**Status**: Draft

**Input**: Issue #205 (type User Story, US-16 of core's roadmap, epic E3 #183). FR-31; ADR-0044
(the repository is the source of truth of core's plan), ADR-0025, ADR-0040, ADR-0043. Today's
roadmap refresh (#250) promoted items to `ready` after checking by hand whether their context was
in the repository; this feature makes `af-roadmap` enforce it, in core and in products, and lets
CI `Roadmap` check the part it can see offline.

## Clarifications

### Session 2026-12-06 (maintainer, feature grilling of #205)

- Q: Does CI `Roadmap` (offline, it never reads issues) check a part of the rule? → A: Yes, as an
  error: a `ready` row with Issue `–` must cite context in the repository – an FR, an ADR whose
  file exists in `docs/adr/`, or an existing path under `docs/` or `specs/` in Item or Notes; a
  `vault:` trace or a URL never counts. The content of an issue is judged by `af-roadmap`, not
  CI. The current `docs/roadmap.md` passes (every `ready` row has an issue).
- Q: At a refresh, what happens to an item that is already `ready` but whose issue lacks the
  required sections? → A: It stays `ready`; the report names the missing sections and the
  proposal (step 4) offers to add them to the issue (`gh issue edit` on a yes). When the
  repository holds nothing to write them from, the proposal offers to set the item back to
  `planned` with the missing context in Notes.
- Q: How does `af-roadmap` check an issue's content at a promotion? → A: The agent reads the
  body (`gh issue view <n> --json body`) against the sections of the layout in
  `references/roadmap-format.md` (Summary, Context, Scope, Decisions already made, Open
  questions, Acceptance) and judges their content; open questions that are not settled keep the
  item from `ready`, as today. No new script.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The refresh names missing context instead of marking an item ready (Priority: P1)

The maintainer asks `af-roadmap` to refresh core's plan; the next item cites no FR or ADR, has
no issue and only a `vault:` trace in Notes.

**Why this priority**: the story's purpose (#205): a contributor who sees only the repository
can start any `ready` item.

**Independent Test**: the eval `en-core-vault-only` of `af-roadmap` (fixture state
`core-vault-only`).

**Acceptance Scenarios**:

1. **Given** that state, **When** the refresh runs, **Then** the item does not become `ready`,
   the reply names the missing context (what, why, scope, decisions, open questions), and the
   proposal holds an issue for it whose body has the layout's sections, created only on a yes.
2. **Given** a `ready` item whose issue has the sections, **When** the refresh runs, **Then**
   nothing about it changes.
3. **Given** a `ready` item whose issue lacks sections, **When** the refresh runs, **Then** it
   stays `ready`, the report names the missing sections and the proposal offers to add them
   (or, with nothing in the repository to write them from, to set the item to `planned`).

### User Story 2 - CI refuses a ready row without context in the repository (Priority: P1)

A roadmap change sets an item without an issue to `ready` while its row cites nothing in the
repository.

**Why this priority**: the part of the rule CI can check without GitHub (open question of #205).

**Independent Test**: `scripts/tests/test_check_roadmap.py`.

**Acceptance Scenarios**:

1. **Given** a `ready` row with Issue `–`, FR `–` and Notes `vault: F2.3` (or a URL), **When**
   `check_roadmap.py` runs, **Then** it fails and names the item.
2. **Given** the same row citing an FR, an ADR whose file exists, or an existing `docs/` or
   `specs/` path, **When** it runs, **Then** it passes.
3. **Given** a product row citing only `core ADR-NNNN`, **When** it runs, **Then** it fails (core's
   ADRs are outside the product's repository); in core the same ID counts.

### Edge Cases

- An item without an issue stays allowed in every state (issues are created just in time).
- An item with an issue is not checked by CI; `af-roadmap` reads its body.
- Without GitHub, `af-roadmap` cannot read issue bodies: it says so and does not promote an item
  whose only context would be its issue.
- `planned`, `in-progress` and the other states are not checked.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `af-roadmap` step 3 MUST set an item `ready` only when its context is in the
  repository – in its issue when it has one, otherwise in what its row cites (FR rows and their
  sources, an ADR, a spec or a file in `docs/`); a reference outside the repository MUST NOT
  count. When it cannot, it MUST name the missing context.
- **FR-002**: `af-roadmap` step 4 MUST propose issue bodies with the sections Summary, Context,
  Scope, Decisions already made, Open questions and Acceptance, and MUST propose completing an
  existing `ready` item's issue that lacks them.
- **FR-003**: `references/roadmap-format.md` MUST show the issue body layout and say that Notes
  may hold a trace, never the only context.
- **FR-004**: `scripts/ci/check_roadmap.py` MUST fail on a `ready` row with Issue `–` that cites no
  context in the repository, as clarified above, with tests.
- **FR-005**: An eval MUST cover User Story 1.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: the script tests, `check_roadmap.py` on core's roadmap, `check_doc_ids.py` and
  `factory_sync --check` pass.
- **SC-002**: the new eval passes (`evals-results.md`).

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| Maintainer | session 2026-12-06, feature grilling of #205 | the three clarifications |
| Issue #205 | GitHub | scope, acceptance |
| ADR-0044, ADR-0040, ADR-0043 | `docs/adr/` | repository as source of truth; issues for ready items |
| FR-31 | `docs/requirements/requirements.md` | the roadmap requirement |
