---
description: "Tasks of the Jira assignee mirror (#624)"
---

# Tasks: Jira tickets carry the assignee of their GitHub issue

**Input**: Design documents from `specs/624-jira-assignee/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/jira-people.md

**Tests**: requested by the issue's acceptance criteria (fake Jira: mapped, unmapped, hidden e-mail not
found, two GitHub assignees, manual Jira change kept until GitHub changes).

## Format: `[ID] [P?] [Story] Description`

## Phase 1: Setup

- [X] T001 Add the operations `user_search`, `assignable_search` and `assign_issue` (research R1) to `OPERATIONS` in scripts/tracker_sync.py and refresh scripts/tests/fixtures/jira/swagger-v3.extract.json with `scripts/jira_openapi_pin.py --from` the upstream download of 2026-12-11 (research R7)
- [X] T002 Teach the fake Jira users, assignable users per project and the assignee of a ticket (`findUsers`, `findAssignableUsers`, `assignIssue`, `assignee` in the ticket fields; a user may hide their e-mail) in scripts/tests/fake_jira.py

## Phase 2: Foundational

- [X] T003 Parse `JIRA_PEOPLE` (data-model.md People map.login, People map.value; research R6) into a `People` value in scripts/tracker_sync.py: unset or blank → off; malformed → an error naming the login, never the value
- [X] T004 Resolve a login to an accountId (research R1, R2) and cache it in the register's `people` part with its fingerprint (data-model.md Register people; research R3) in scripts/tracker_sync.py; the register's part 1 carries `people`
- [X] T005 Carry the issue's assignee logins on `Desired` (data-model.md Desired.assignees) from `compute` and the ticket's assignee on `Ticket` (data-model.md Ticket.assignee; `assignee` in `TICKET_FIELDS`) in scripts/tracker_sync.py

## Phase 3: User Story 1 – A ticket shows who works on it (P1)

**Goal**: assigning or unassigning a mapped person on an issue changes its ticket's assignee.

**Independent Test**: map one login, assign, run `project`, read the ticket; unassign, run, read it empty.

- [X] T006 [US1] Compute a Ref's assignee (first mapped and resolved login; nobody otherwise) and write it with `assign_issue` from `_examine`, with `_differs` noticing a changed assignee (data-model.md Register ticket entry `a`, its state table) in scripts/tracker_sync.py
- [X] T007 [US1] One warning per unmapped or unresolved login per run, a fact `people: N mapped, M resolved this run`, actions `assigned`/`unassigned`/`would assign` (contracts/jira-people.md Report) in scripts/tracker_sync.py
- [X] T008 [US1] Stop modes `project` and `full` with a configuration error on a malformed map before any Jira call; pass the map from `main` (contracts/jira-people.md Exit codes) in scripts/tracker_sync.py
- [X] T009 [P] [US1] Tests: mapped (e-mail and accountId), unassign clears, unmapped warning, hidden e-mail not found, two GitHub assignees, Done ticket assigned, intake and row without an issue never written, malformed map exit 2, a login matched case-insensitively, no map → the same Jira writes as before and no people call (SC-004), no `@` in any report or register value (FR-009, SC-003), `violations == []` in scripts/tests/test_tracker_sync_people.py

## Phase 4: User Story 2 – A person's manual change in Jira is kept (P1)

**Goal**: the bot writes only when the computed assignee changes; the first run never clears.

**Independent Test**: project, reassign in the fake Jira, run `full` twice, the manual assignee stays.

- [X] T010 [US2] First sight and change-only rules, a refused write (warning, cache dropped, `a` kept; research R5), a changed map value re-resolved (data-model.md Register people) in scripts/tracker_sync.py
- [X] T011 [P] [US2] Tests: manual Jira change kept until GitHub changes, first run does not clear a manual assignee, a later GitHub assignment written, refused write retried next run, changed map value re-resolved, a login removed from the map clears in scripts/tests/test_tracker_sync_people.py

## Phase 5: User Story 3 – The maintainer adds a person and `bootstrap` proves the map (P2)

**Goal**: `bootstrap` requires `ASSIGN_ISSUES` with a map and checks every person live.

**Independent Test**: `bootstrap` with a resolvable, an unknown, an ambiguous and a non-assignable person.

- [X] T012 [US3] A check `people` in `bootstrap`: `ASSIGN_ISSUES` required only with a map, a gap per unresolved login, a gap for a malformed map (contracts/jira-people.md Report) in scripts/tracker_sync.py
- [X] T013 [P] [US3] Tests: bootstrap passes with a resolvable map, gaps for unknown, ambiguous, not assignable and malformed, the permission required only with a map in scripts/tests/test_tracker_sync_people.py
- [X] T014 [US3] Pass `JIRA_PEOPLE: ${{ vars.JIRA_PEOPLE }}` in job `jira` and its header comment in stacks/common/managed/tracker-sync.yml; regenerate .github/workflows/tracker-sync.yml with `uv run generator/factory_sync.py`; assert it in scripts/tests/test_tracker_sync_workflow.py
- [X] T015 [US3] A section "People" in docs/runbooks/jira-overlay.md: the map, adding, changing and removing a person, finding an accountId when the e-mail is hidden, the permission, bootstrap; the note in "In Progress: the claim" about the assignee

## Phase 6: Polish & Cross-Cutting

- [X] T016 [P] The bot section of docs/tech.md: the people map, the register additions, the operations; an unresolved login is not cached and is tried again every run
- [X] T017 [P] The proposed ADR (refines ADR-0078, ADR-0109) with `af-adr` in docs/adr/ and its index row in docs/adr/README.md
- [X] T018 [P] The CR amending FR-65 with `af-requirements` in docs/requirements/changes.md (FR-65 in docs/requirements/requirements.md is amended in place when CR-029 is accepted)
- [X] T019 [P] Roadmap row US-57 `done` with its notes in docs/roadmap.md; the module docstring of scripts/tracker_sync.py names the map
- [ ] T020 Run the checks of AGENTS.md (unit tests, generator tests, factory sync --check, doc IDs, sources, spec artefacts, must coverage)

## Dependencies & Execution Order

- T001 → T002 (the fake reads the extract) → T003–T005 → US1 (T006–T009) → US2 (T010–T011) → US3 (T012–T015) → Polish.
- US2 builds on US1's write path; US3's bootstrap check reuses T004's resolution.
- [P] tasks touch other files than the task before them: the test module, docs.

## Parallel Example

```text
After T010: T011 (tests) while T012 starts in scripts/tracker_sync.py.
Polish: T016, T017, T018, T019 together.
```

## Implementation Strategy

MVP is US1 (the mirror itself); US2 makes it safe to run hourly; US3 makes it operable. One pull request
carries all three, as the issue's acceptance criteria require.
