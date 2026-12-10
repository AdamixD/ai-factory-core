# Tasks: Mirror the issue body into the Jira ticket description

**Input**: Design documents from `specs/523-jira-description/` (spec.md, plan.md, research.md, data-model.md,
quickstart.md)

**Tests**: requested by the spec's Independent Tests and acceptance; written first against `scripts/tests/fake_jira.py`
and the fake GitHub, and seen red before the implementation.

## Format: `[ID] [P?] [Story] Description`

## Phase 1: Setup

- [X] T001 The fake Jira stores `fields.description` on `editIssue`, normalises every stored description (create and
  edit: a `localId` on every paragraph) and offers `person_edit(key, doc)`, in `scripts/tests/fake_jira.py`
- [X] T002 [P] A structural ADF validator (the node set and nesting rules of research.md R8) as a test helper in
  `scripts/tests/test_tracker_sync_description.py`

## Phase 2: Foundational (the converter and the description, blocking every story)

- [X] T003 Tests `Converter` (headings, setext, paragraphs and hard breaks, emphasis, strike, code spans, fences
  with language, nested bullet, ordered with start, task lists, quotes, GFM tables, rules, links, images, autolinks,
  bare URLs, `#N`, `owner/repo#N`, `#N` in code, HTML comments, `<br>`, empty input, malformed input never raises,
  every result valid ADF) in `scripts/tests/test_tracker_sync_description.py`; record that they fail
- [X] T004 `markdown_adf(text, repository, server)` in `scripts/tracker_sync.py` (research.md R1, R2, R8)
- [X] T005 `Row.notes` in `roadmap_rows`, `Desired.body` filled in `compute` (data-model.md Desired.body), the footer
  and `description(item)` with `BODY_MAX` and the over-limit note (data-model.md Description document), in
  `scripts/tracker_sync.py`

## Phase 3: User Story 1 – Read the work in Jira (P1)

**Goal**: every registered ticket's description is its converted issue body (or Item and Notes) and the footer,
written only on a change. **Independent test**: `Mirror` in `scripts/tests/test_tracker_sync_description.py`.

- [X] T006 [US1] Tests `Mirror` (creation with the description, backfill of the bot's old sentence and of an empty
  description, no write without change, a body edit re-synced by `project`, Item and Notes, a Bug issue, the register's
  `d` and `j`, a description Jira already holds is recorded without a write, a row that gains an issue takes its
  body, the dry-run lists the writes) in `scripts/tests/test_tracker_sync_description.py`; record that they fail
- [X] T007 [US1] `TICKET_FIELDS` with `description`; `_create` with the description and the read-back of `j`;
  `_differs` with the found ticket; `_describe` writes, reads back and records `d` and `j` (data-model.md Register
  entry.d, Register entry.j), in `scripts/tracker_sync.py`
- [X] T008 [US1] Adjust the expectations of `scripts/tests/test_tracker_sync_projection.py` and
  `scripts/tests/test_tracker_sync.py` that count writes or read the old sentence

## Phase 4: User Story 2 – A person's edit is kept as a comment (P1)

**Goal**: a person's edit becomes a comment and the description is restored, with the fuse. **Independent test**:
`PersonEdit` in `scripts/tests/test_tracker_sync_description.py`.

- [X] T009 [US2] Tests `PersonEdit` (comment with the person's text and restore in `project` and `full`; an empty
  replaced description; the third restore within 7 days becomes an alarm and the fuse ends after the window; a changed
  body after the fuse is written with the comment; a backfill comment for a person's text; an intake ticket untouched;
  a Jira re-normalisation is no edit) in `scripts/tests/test_tracker_sync_description.py`; record that they fail
- [X] T010 [US2] In `_describe`: the edit test against `j`, the restore comment (data-model.md Restore comment), the
  backfill comment, the fuse in the property's `restores` (data-model.md Ticket property.restores) in
  `scripts/tracker_sync.py`

## Phase 5: User Story 3 – Long bodies stay whole (P2)

**Goal**: a body over 30,000 characters is never cut; warned and listed. **Independent test**: `Limit` and the
consistency drift.

- [X] T011 [US3] Tests `Limit` (existing ticket kept, new ticket's note, a warning per run naming issue, ticket and
  limit) in `scripts/tests/test_tracker_sync_description.py`; record that they fail
- [X] T012 [US3] The over-limit path and its warning in `_describe` and `_create` of `scripts/tracker_sync.py`
- [X] T013 [P] [US3] Tests for drift `long-body` (row issue, Bug issue, intake Bug skipped, closed issue listed) in
  `scripts/tests/test_check_consistency.py`; record that they fail
- [X] T014 [P] [US3] Drift `long-body` (data-model.md Consistency drift) and `ISSUES_JQ` with the body's length and
  the labels in `scripts/ci/check_consistency.py`, its docstring
- [X] T015 [P] [US3] The body limit in `skills/af-roadmap/SKILL.md` and `skills/af-triage/SKILL.md`, then
  `uv run generator/factory_sync.py`
- [X] T016 [P] [US3] Both limits in the form descriptions of `.github/ISSUE_TEMPLATE/{task,user-story,bug}.yml` and
  `stacks/common/template/.github/ISSUE_TEMPLATE/{task,user-story,bug}.yml`

## Phase 6: Polish & cross-cutting

- [X] T017 [P] ADR-0102 (proposed) with `af-adr` in `docs/adr/` and its row in `docs/adr/README.md`
- [X] T018 [P] FR-62 and CR-023 (numbers confirmed by the coordinator) with `af-requirements` in
  `docs/requirements/requirements.md`; the spec's Sources and the roadmap row US-50's FR column
- [X] T019 [P] "Bot `tracker-sync`" in `docs/tech.md`; `docs/runbooks/jira-overlay.md` (footer, comment, fuse alarm,
  warning and its fix, the first full run); the module docstring of `scripts/tracker_sync.py`
- [X] T020 Roadmap row US-50 `done` in `docs/roadmap.md`
- [ ] T021 Run the checks of `AGENTS.md` and record the results in plan.md "Validation"

## Dependencies

T001 before T006, T009, T011. T002, T003 before T004. T004 before T005; T005 before T006–T012. T006 before T007;
T007 before T008, T009. T009 before T010; T010 before T011. T011 before T012. T013 before T014. T018 before T020.
T021 last. User stories: US1 → US2 → US3 (all in `_describe`); T013–T017 independent of them.

## Parallel examples

- After T005: T013–T014 (check_consistency), T015 (skills), T016 (templates), T017 (ADR) alongside US1.
- Docs T019 once T012 settles the behaviour.

## Implementation strategy

MVP = Phases 1–3 (descriptions mirrored and kept fresh). Then US2 (ownership without loss), US3 (limit), polish.
One pull request for all: the behaviour change is only safe with US2 (a backfill without the comment would lose a
person's text).
