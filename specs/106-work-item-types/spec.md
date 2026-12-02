# Feature Specification: Work item types – epic, user story, bug and task

**Feature Branch**: `feat/106-work-item-types`

**Created**: 2026-12-02

**Status**: Draft

**Input**: Issue #106: implement ADR-0040 (accepted) as refined by ADR-0043 (`proposed`, #104,
pull request #105, stacked under this branch). Cites FR-04, FR-14, FR-21, FR-22, NFR-06, NFR-08;
ADR-0008, ADR-0019, ADR-0025, ADR-0028, ADR-0033, ADR-0034, ADR-0040, ADR-0043. Closes the
deferred finding R3-1 of #105 (the fallback for an issue without a roadmap ID).

## Clarifications

### Session 2026-12-02 (maintainer, decision cards; feature grilling)

- Q: Can the account `AdamixD` define issue types? → A: Yes, with the `user` scope on the `gh`
  token. Epic was created and GitHub's default Feature renamed to User Story; the repository
  lists Task, Bug, User Story and Epic (ADR-0043).
- Q: Where is the current epic in the roadmap? → A: The first row of Now, ID `E<n>`, its Issue
  the epic's issue. Its state follows its items: `in-progress` when any item is `in-progress`
  or `done` and not all are `done`, `done` when all are `done`.
- Q: Where do a finished epic and its items go when the next epic becomes current? → A: To a
  new optional section `## Done` after Later (same table, only `done` and `dropped` rows); IDs
  stay, FRs still count, `After` may name them.
- Q: Does CI check the epic? → A: CI `Roadmap` checks that Now holds exactly one `E<n>` row when
  it holds items and that the epic's state agrees with its items' states.
- Q: How are the epic's and items' issues created? → A: `af-roadmap` proposes the epic's issue
  together with the nearest one to three `ready` items' issues; one yes covers them. The epic
  gets `--type Epic`, a user story `--type "User Story"`, a task `--type Task`, each item
  `--parent <epic>`. If the maintainer declines the epic, the items are created without a
  parent.
- Q: An owner without a type? → A: The issue is created without a type (ADR-0043); a roadmap
  issue's title still starts with its ID. An issue without a roadmap ID (a bug, a core issue)
  keeps its usual title (closes R3-1 of #105).
- Q: Issues for P0, P2 and P3 work (C-5 of the PoC-readiness review)? → A: P2 acceptance and P3
  derivation are `T-<nn>` items of their epics, so `af-roadmap` opens their issues. For P0
  (intake, product grilling, requirements, the first plan) there is no roadmap yet:
  `af-requirements` proposes one Task issue for the P0 lean pull request and creates it on a
  yes.
- Q: Does a bug get a roadmap ID? → A: No (ADR-0040 stands). The issue number is its ID; a bug
  deliberately left for later becomes a `T-<nn>` item. The repository state counts open bugs
  and the router names them.
- Q: Repository state? → A: Schema 1, additive: `roadmap.ready` leaves out epic rows,
  `roadmap.epic` names Now's epic row, `github.open_bugs` counts open issues of type Bug.
- Q: Who checks an issue's type against its branch? → A: The router: a gate in
  `factory_status.py` when `gh` is available. A CI check on the pull request's issue type
  comes later with `process_rules.py` (roadmap task F1.20), not in this feature.
- Q: Triage? → A: A defect violates an FR or an NFR that is not deprecated; its issue has type
  Bug and no parent. A requirements change is a Task: created as one, or an existing issue's
  type is changed (`gh issue edit --type Task`).
- Q: Issue forms? → A: User Story, Bug and Task forms in core and the product template, each
  with `type:`, and `blank_issues_enabled: false`. Epics are created by `af-roadmap`. The forms'
  `type:` is tested right after the merge (ADR-0043).
- Q: Requirements? → A: One change request (ADR-0040 and ADR-0043 are one decision): FR-14 is
  replaced by a new FR for the roadmap, FR-21 by a new FR for triage; rows and change request
  `proposed`.
- Q: Core? → A: Every core issue has a type (User Story for a new capability, Bug, Task); an
  epic is optional; core's `docs/roadmap.md` is a summary without `T-<nn>`. A runbook gives
  an owner's setup commands.

## User Scenarios & Testing *(mandatory)*

"User Story N" below is a scenario of this one roadmap item (issue #106), as Spec Kit names it;
it is not a roadmap user story (GLOSSARY).

### User Story 1 - The roadmap names epics, user stories and tasks, and CI keeps it consistent (Priority: P1)

A product's maintainer reads one plan: the current epic heads Now, its user stories and tasks
follow, and P2 and P3 work are tasks with IDs. CI rejects a roadmap that loses the epic or
whose epic state contradicts its items.

**Independent Test**: `python3 -m unittest scripts.tests.test_check_roadmap` covers every new
rule; the fixture states of the evals pass `check_roadmap.py`.

**Acceptance Scenarios**:

1. **Given** a roadmap with `T-01` in Now, **When** CI `Roadmap` runs, **Then** it passes (today
   it fails).
2. **Given** Now with items but no `E<n>` row, or with two, **When** the check runs, **Then** it
   fails and says Now needs exactly one epic row.
3. **Given** Now's epic `done` while an item is `ready`, or `planned` while an item is
   `in-progress`, **When** the check runs, **Then** it fails and names the epic and the item.
4. **Given** an ID `T-1`, `B-01` or `US-1`, **When** the check runs, **Then** it fails naming
   the allowed forms.
5. **Given** a finished epic and its items in `## Done` and the next epic in Now, **When** the
   check runs, **Then** it passes; a `planned` row in Done fails.

### User Story 2 - Planning creates typed issues under the epic (Priority: P1)

When `af-roadmap` proposes issues, the maintainer sees the epic's issue and the nearest items'
issues in one proposal; on a yes each is created with its type, and each item as a sub-issue of
the epic.

**Independent Test**: the eval `en-issues-after-yes` and the new eval of the move to P2: the
`gh` stub's `calls.log` shows `--type` and `--parent`.

**Acceptance Scenarios**:

1. **Given** a P1 roadmap whose epic has no issue and US-02 is `ready`, **When** the maintainer
   says yes, **Then** the stub logs `issue create --type Epic` for the epic and
   `issue create --type "User Story" --parent <epic>` for US-02, and both numbers are in the
   roadmap.
2. **Given** a P2 product, **When** `af-roadmap` moves the plan to P2, **Then** Now holds the P2
   epic and a `T-<nn>` item for the acceptance, and the proposal names `--type Task`.
3. **Given** an owner without the type Epic (the stub refuses it), **When** the epic's issue is
   created, **Then** it is created again without a type, its title starting with `E<n>`.
4. **Given** the maintainer declines the epic but accepts the items, **Then** the items are
   created without `--parent`.

### User Story 3 - Triage types bugs and requirements changes (Priority: P1)

A defect gets an issue of type Bug; a report that turns out to be a requirements change gets a
Task; an NFR violation is a defect like an FR violation.

**Independent Test**: the evals of `af-triage`, including a new case of an NFR violation.

**Acceptance Scenarios**:

1. **Given** a defect of FR-03 and the maintainer's yes, **When** triage creates the issue,
   **Then** the stub logs `issue create --type Bug` without `--parent`.
2. **Given** a report against the Polish user interface (NFR-01) showing English text, **When**
   triage classifies it, **Then** it is a defect of NFR-01.
3. **Given** an existing issue of type Bug classified as a requirements change, **When** the
   maintainer agrees, **Then** the stub logs `issue edit <n> --type Task`.

### User Story 4 - The router sees the epic, open bugs and mistyped issues (Priority: P2)

The router never offers an epic as the next work, names open bugs, and warns before a pull
request when the branch's issue has the wrong type or parent.

**Independent Test**: `python3 -m unittest scripts.tests.test_factory_status`; the evals of
`af-factory`.

**Acceptance Scenarios**:

1. **Given** Now's epic in state `ready` and no item `ready`, **When** `factory_status.py --json`
   runs, **Then** `roadmap.ready` is empty and `roadmap.epic` names the epic.
2. **Given** open issues of type Bug, **When** `gh` is available, **Then** `github.open_bugs`
   counts them; offline it is `null`.
3. **Given** a `fix/` branch whose issue has type User Story, **When** the state is read with
   `gh`, **Then** the gate `issue-type-mismatch` blocks `pr` and names both types.
4. **Given** a product `feat/` branch of a Now item whose epic has an issue, and the branch's
   issue has another parent or none, **Then** the gate `issue-parent-mismatch` blocks `pr`.
5. **Given** an issue without a type, **Then** neither gate fires (the fallback of ADR-0043).

### User Story 5 - P0 work has an issue (Priority: P2)

Before a product has a roadmap, the lean pull request of P0 still needs an issue (NFR-06);
`af-requirements` proposes a Task issue and creates it on a yes.

**Independent Test**: review of `skills/af-requirements/SKILL.md` against this scenario.

**Acceptance Scenarios**:

1. **Given** a product without `docs/roadmap.md` and no issue for the P0 work, **When**
   `af-requirements` routes the change, **Then** it proposes a Task issue and runs
   `gh issue create --type Task` only on the maintainer's yes.

### User Story 6 - People in the browser get typed forms (Priority: P3)

A person opening an issue in the browser picks User Story, Bug or Task; a blank issue is not
offered.

**Independent Test**: the forms parse as YAML with `name`, `description`, `body` and `type`;
the template smoke finds them in a new product; after the merge,
`repository.issueTemplates { type }` (ADR-0043).

**Acceptance Scenarios**:

1. **Given** core after the merge, **When** `repository.issueTemplates` is read, **Then** it
   lists the three forms with types User Story, Bug and Task.
2. **Given** a product created by `factory init`, **Then** it has the same three forms and the
   config.

### User Story 7 - The words and the requirements say the same (Priority: P3)

The GLOSSARY defines epic, user story, bug, task and defect; FR-14 and FR-21 are replaced
through a change request; core's roadmap is named a summary; core's issues have types; an
owner's setup is one runbook.

**Independent Test**: `python3 scripts/ci/check_doc_ids.py`; review.

**Acceptance Scenarios**:

1. **Given** the register, **Then** FR-14 and FR-21 are `deprecated (→ FR-NN)` only after the
   maintainer accepts the change request; until then the new rows and the change request are
   `proposed` and FR-14 and FR-21 stay as they are.

### Edge Cases

- Now with only the epic row and no items yet (a fresh epic): valid; the epic is `planned` or
  `ready`.
- Now empty (no current epic, for example after the last stage): valid.
- An epic in Next or Later keeps its row and gets an issue only when it becomes current.
- `gh` unavailable or offline: the type and parent gates do not run; `open_bugs` is `null`.
- A `hotfix/` branch: same rule as `fix/` (type Bug).
- A core branch: the type gate runs, the parent gate does not (core has no roadmap file).
- An issue that already had type Feature on a new owner becomes User Story when the owner
  renames the type (runbook).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The roadmap format MUST allow IDs `E<n>`, `US-<nn>` and `T-<nn>`; IDs are never
  reused.
- **FR-002a**: The roadmap MAY have a `## Done` section after Later holding only `done` and
  `dropped` rows of finished epics; CI `Roadmap` MUST reject other states there.
- **FR-002**: CI `Roadmap` MUST fail when Now holds `US-`/`T-` items without exactly one `E<n>`
  row, and when Now's epic state disagrees with its items (`done` while an item is not
  `done`; not `in-progress` while some item is `in-progress` or `done` and not all are `done`).
- **FR-003**: `af-roadmap` MUST propose the current epic's issue with the nearest `ready`
  items' issues, create them only on the maintainer's yes, with `--type` per kind and
  `--parent` for items when the epic has an issue, and fall back to no type when the owner
  lacks it.
- **FR-004**: `af-roadmap` MUST plan P2 acceptance and P3 derivation as `T-<nn>` items of their
  epics.
- **FR-005**: `af-triage` MUST classify a violated FR or NFR (not deprecated) as a defect, create
  its issue with type Bug and no parent on a yes, and type a requirements change as Task.
- **FR-006**: `factory_status.py` MUST leave epics out of `roadmap.ready`, report
  `roadmap.epic` and `github.open_bugs`, and hold the gates `issue-type-mismatch` and
  `issue-parent-mismatch` (step `pr`) when `gh` is available; schema stays 1.
- **FR-007**: The router MUST name open bugs when it recommends the next work.
- **FR-008**: `af-requirements` MUST propose a Task issue for P0 work when no issue exists.
- **FR-009**: Core and the product template MUST ship issue forms for User Story, Bug and Task,
  each with `type:`, and a config disabling blank issues.
- **FR-010**: The `gh` stub MUST record `--type` and `--parent`, support `issue edit` and
  `issue view --json issueType,parent`, and refuse a type its state does not list.
- **FR-011**: The GLOSSARY, `AGENTS.md` of core and of the product template, core's
  `docs/roadmap.md` and a runbook MUST state the types, the fallback and the setup.
- **FR-012**: FR-14 and FR-21 MUST be replaced through one change request with rows `proposed`.

### Key Entities

- **Work item**: a roadmap row (`E<n>`, `US-<nn>`, `T-<nn>`) or a bug; one issue each when it is
  worked on.
- **Issue type**: Epic, User Story, Bug, Task, defined by the owner (ADR-0043).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every eval of `af-roadmap`, `af-triage` and `af-factory` passes.
- **SC-002**: All unit tests and core checks of `AGENTS.md` pass; CI is green.
- **SC-003**: The formula-maker pilot can create its first epic and user stories as typed
  sub-issues without editing a skill.

## Assumptions

- ADR-0043 merges before this feature (the branch is stacked on #105).
- Products are owned by `AdamixD` during the pilot, which has the four types.
- The forms' `type:` cannot be tested before the merge (forms are read from the default
  branch).

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #106 | 2026-12-02 | scope |
| ADR-0040 | accepted 2026-12-02 | types, epic as parent, `T-<nn>`, scope |
| ADR-0043 | proposed, #105 | Feature renamed to User Story, Epic, fallback, form test |
| ADR-0025 | accepted | roadmap, issues just in time |
| ADR-0034 | accepted | triage |
| ADR-0033 | accepted | router and repository state |
| FR-14, FR-21, FR-22 | register | amended and extended requirements |
| PoC-readiness review | maintainer's vault, 2026-12-02, C-5, D-3, D-4 | issues for P0–P3, `T-<nn>` in CI, NFR as defect |
| https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/syntax-for-issue-forms | read 2026-12-02 | form keys, `type:` |
