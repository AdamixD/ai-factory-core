# Feature Specification: The setup list in the repository state (#513)

**Feature Branch**: `feat/513-setup-list`

**Created**: 2026-12-10

**Status**: Draft

**Input**: User Story #513 (roadmap US-48, epic E6 #459, FR-60, FR-61, CR-022, ADR-0101): the repository state
lists the setup steps a repository needs after `factory init`, each checked from the repository or GitHub, and
a gate keeps new work closed while one of them is still to do. The setup wizard `af-setup` (US-49, #514) walks
this list and resumes at its first open step.

## Clarifications

### Session 2026-12-10 (feature grilling with the coordinating session, which answers for the maintainer)

- Q: Does the state document keep schema 2? → A: No, it becomes schema 3: a new section and a new gate change
  what blocks new work. The dashboard contract (`status.schema`, the required `setup` key) and the CI init smoke
  follow in this change.
- Q: The shape of the setup list? → A: A list in walking order; each step has an `id`, a `state` (`done`,
  `todo`, `n/a`, or unknown), an `actor` (`agent` or `human`: who performs it; an agent step may still need the
  human's yes), a `check` (one line saying what is read), a `runbook` (the runbook section the wizard links to)
  and a `reason` (why the step is `todo`, `n/a` or unknown; empty when `done`).
- Q: Which steps, in which order, checked how? → A: `issue-types`, `sync-list`, `sync-app`, `actions-policy`,
  `rulesets`, `jira`, `vscode`. `issue-types` (human): the owner offers Task, Bug, User Story and Epic.
  `sync-list` (agent): a product only (`n/a` in core): core's sync list on core's `develop` names the product;
  core's repository comes from the product's core lock. `sync-app` (human): in core the App's client ID variable
  and private key secret exist (names only); in a product the newest core `Product sync` run that has a job for
  this product finished that job successfully (it proves the list entry and the App installation), and none yet
  is `todo` with "dispatch a dry run". `actions-policy` (human): see the clarify session below. `jira` (human): `n/a`
  without the Jira overlay; otherwise the Environment `jira` with branch policies for `develop` and `main` and its
  secret `JIRA_TOKEN`.
- Q: What when a fact cannot be read? → A: Offline, without `gh` or on an API error the step's state is unknown
  with the reason; unknown never closes the gate, and the brief says the setup is unknown.
- Q: The steps of items not done yet (T-66, T-67)? → A: Their contract is fixed now. `rulesets`: an active
  ruleset that covers `main` and `develop` is `done`; a plan without rulesets is `n/a` (ADR-0089: convention
  applies); none found while T-67 (#467) is open is `n/a` "checked once T-67 lands"; when T-67 lands, none
  found becomes `todo`. `vscode`: `n/a` when the profile's agents lack `copilot`; otherwise `n/a` "checked once T-66 (#466) lands", because VS Code user settings are in neither the
  repository nor GitHub.
- Q: How does the maintainer mark a step `n/a`? → A: With a profile key in `.factory/factory.yaml`,
  `setup-not-applicable:`, a mapping of step id to reason; the step is then `n/a` with "marked n/a: <reason>". An
  unknown id is reported, never an error.
- Q: The gate and the next step? → A: Gate `setup-incomplete` blocks `new-work` while a step is `todo`; its
  reason gives the count and the first `todo` step with its runbook. On `develop` or `main`, after the alarms,
  `next` starts with `af-setup` (resume at the first `todo`) only when that skill is installed in the
  repository (its source or a generated copy); otherwise with the first `todo` step's runbook section. A product
  in step `bootstrap` gets the list too, but its `next` stays the bootstrap runbook.
- Q: The brief? → A: One line `Setup: <n> step(s) todo – first: <id> (<actor>): <reason>`, or `Setup: unknown
  (…)` when no step is `todo` and some are unknown, after `Decisions:` and before the gates; nothing when every
  step is `done` or `n/a`.
- Q: The dashboard's cost? → A: The setup facts are read with the other GitHub facts, so the dashboard's cached
  reader calls GitHub at most once a minute (ADR-0062).
- Q: How deep is the Jira check? → A: Only the Environment, its two branch policies and the token; gaps in the
  Jira project stay tracker-sync's alarms, so a later alarm never reopens the setup gate.
- Q: Is the change breaking (ADR-0074)? → A: No: both products pass every check today, so their gate stays
  open after the sync that brings it.
- Q: What is out of scope? → A: Steps for the default branch and the deletion of merged head branches (the
  bootstrap sets them; the consistency gate already reports the latter), a first-sync step, the personal Jira
  read token, and the wizard `af-setup` itself (US-49).

### Session 2026-12-10 (clarify; the coordinating session answers for the maintainer)

- Q: When does the step `actions-policy` apply, given that core is public, has no Actions policy and no workflow
  triggered by `pull_request_target`? → A: Only when a workflow in `.github/workflows/*.yml` is triggered by
  `pull_request_target`; otherwise `n/a` "no workflow runs on pull_request_target". When it applies, public or
  private, it is `done` with an active Actions policy whose event rule allows `pull_request_target`, and `todo`
  without one. Core is `n/a` today; a later managed workflow with that trigger (for example T-80's `review.yml`)
  makes it apply by itself.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - See which setup steps are open (Priority: P1)

The maintainer, or the router at a session start, reads the repository state and sees each setup step of the
repository with its state, who does it, how it is checked and which runbook section explains it.

**Why this priority**: Without the list nothing shows which of the about eight steps after `factory init` are
done; everything else (the gate, the wizard) reads it.

**Independent Test**: Run the state command in a repository with a known GitHub answer for each step and compare
the setup list with the expected states.

**Acceptance Scenarios**:

1. **Given** a product whose owner offers the four issue types, which core's sync list names, whose newest sync
   job succeeded, which is public with an allowing Actions policy, without rulesets, without the Jira overlay and
   without the Copilot agent, **When** the state is read online, **Then** the list holds the seven steps in order
   with `issue-types`, `sync-list`, `sync-app`, `actions-policy` `done` and `rulesets`, `jira`, `vscode` `n/a`,
   each with its reason.
2. **Given** core, **When** the state is read, **Then** `sync-list` is `n/a`, `sync-app` is checked by the
   App's variable and secret names, and `actions-policy` is `n/a` because no workflow runs on
   `pull_request_target`.
3. **Given** the owner lacks Epic, **When** the state is read, **Then** `issue-types` is `todo` with a reason
   naming the missing type.
4. **Given** the state is read offline, **When** the list is printed, **Then** every step that needs GitHub has
   an unknown state with the reason, and steps decided by the profile alone keep their state.

---

### User Story 2 - New work stays closed in a half-set-up repository (Priority: P1)

While a setup step is `todo`, the state reports the gate `setup-incomplete`, which blocks new work, and names
the step that opens it.

**Why this priority**: The decision (ADR-0101) is that a half-set-up repository cannot start new work by
accident.

**Independent Test**: Read the state of a repository with one `todo` step and check the gate and its reason;
make the step `done` and check the gate is gone.

**Acceptance Scenarios**:

1. **Given** one step is `todo`, **When** the state is read, **Then** the gate `setup-incomplete` blocks
   `new-work` and its reason names the count and the first `todo` step with its runbook.
2. **Given** every step is `done` or `n/a`, **When** the state is read, **Then** there is no gate
   `setup-incomplete`.
3. **Given** no step is `todo` and some are unknown, **When** the state is read, **Then** the gate is open.

---

### User Story 3 - The next step resumes the setup (Priority: P2)

On `develop` or `main`, while the gate is closed, the first entry after the alarms resumes the setup: the setup
wizard when it is installed, otherwise the runbook section of the first open step.

**Why this priority**: The router names the step that opens a closed gate; the wizard arrives later (US-49), so
the state must not name a skill that is not there.

**Independent Test**: Read the state with one `todo` step, once without and once with the wizard skill file in
the repository.

**Acceptance Scenarios**:

1. **Given** a `todo` step and no `af-setup` skill in the repository, **When** the state is read on `develop`,
   **Then** the first entry of `next` after the alarms is the runbook section of the first `todo` step.
2. **Given** a `todo` step and the `af-setup` skill in the repository, **When** the state is read on `develop`,
   **Then** that entry names `af-setup` and the first `todo` step.
3. **Given** a product in step `bootstrap`, **When** the state is read, **Then** `next` names the bootstrap
   runbook and the list is still reported.

---

### User Story 4 - Mark a step not applicable (Priority: P2)

The maintainer marks a step that does not apply to this repository with a reason in the profile; the step is
then `n/a` and no longer blocks.

**Why this priority**: ADR-0101 says existing products pass the gate once their steps are complete or marked
`n/a`.

**Independent Test**: Add a step id with a reason to the profile key and read the state.

**Acceptance Scenarios**:

1. **Given** `setup-not-applicable` maps `rulesets` to a reason, **When** the state is read, **Then** `rulesets`
   is `n/a` with "marked n/a: <reason>" whatever GitHub answers.
2. **Given** the key names an id that is no step, **When** the state is read, **Then** the state is still read
   and the unknown id is reported.

---

### User Story 5 - The greeting and the dashboard show the setup (Priority: P3)

The brief text for the greeting holds one setup line when something is open or unknown; the dashboard accepts
the new document.

**Why this priority**: The greeting shows only what needs attention (ADR-0099); the dashboard validates the
document against its contract.

**Independent Test**: Print the brief with a `todo` step, with only unknown steps and with all steps done;
validate a dashboard document built from the new state against the contract.

**Acceptance Scenarios**:

1. **Given** two `todo` steps, **When** the brief is printed, **Then** one line says two steps are to do and
   names the first with its actor and reason.
2. **Given** every step `done` or `n/a`, **When** the brief is printed, **Then** it has no setup line.
3. **Given** the new state document, **When** the dashboard document is validated, **Then** it passes with
   schema 3 and the `setup` key.

### Edge Cases

- A product without a core lock, or a lock without a repository: `sync-list` and `sync-app` are unknown with the
  reason.
- A product listed in core's sync list but never reached by a `Product sync` run: `sync-app` is `todo` with
  "dispatch a dry run".
- The newest `Product sync` run that has the product's job failed that job: `sync-app` is `todo`.
- A token without the right to list secrets, variables or Environments: the step is unknown, never `todo`.
- A repository without a workflow on `pull_request_target` (core today): `actions-policy` is `n/a`; with one,
  public or private, an active policy must allow `pull_request_target`.
- The rulesets API refuses because the plan has none: `rulesets` is `n/a`, never unknown.
- The profile key marks a step `n/a` while GitHub is unreadable: the step is `n/a`.
- The dashboard's cached GitHub reader: the setup facts are cached with the other GitHub facts.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The state document MUST hold a section `setup`: a list of the steps `issue-types`, `sync-list`,
  `sync-app`, `actions-policy`, `rulesets`, `jira`, `vscode` in this order, each with `id`, `state`, `actor`,
  `check`, `runbook` and `reason`.
- **FR-002**: A step's `state` MUST be `done`, `todo`, `n/a`, or unknown (empty) with a `reason`; `reason` MUST be
  empty only for `done`.
- **FR-003**: Each step MUST be checked from the repository or GitHub by the rules of the Clarifications, never
  from the conversation.
- **FR-004**: A fact that cannot be read (offline, no `gh`, an API error, a missing core lock) MUST make the step
  unknown with the reason, and unknown MUST NOT close the gate.
- **FR-005**: The profile key `setup-not-applicable` (step id → reason) MUST make the step `n/a` with "marked n/a:
  <reason>"; an id that is no step MUST be reported in the document and the brief, never fail the command.
- **FR-006**: While a step is `todo` the state MUST report the gate `setup-incomplete` blocking `new-work`, its
  reason naming the number of `todo` steps and the first one with its runbook.
- **FR-007**: On `develop` or `main` with the gate closed, `next` MUST start, after the alarms, with `af-setup`
  when the skill is installed in the repository, otherwise with the first `todo` step's runbook section; step
  `bootstrap` keeps its own `next`.
- **FR-008**: The `rulesets` and `vscode` steps MUST keep their id and actor when T-67 and T-66 land (those items
  fill in the check and may point the runbook at their new section);
  until T-67 lands, no ruleset found is `n/a` with a reason naming T-67, and `vscode` with Copilot is `n/a` with a
  reason naming T-66.
- **FR-009**: The brief MUST print one setup line when a step is `todo`, or when none is `todo`, GitHub answered and
  a step is unknown, after the decisions and before the gates, and nothing otherwise (offline the line
  `GitHub: unavailable` already says it).
- **FR-010**: The document's `schema` MUST become 3, and the dashboard contract and the CI init smoke MUST accept
  and assert it.
- **FR-011**: The setup facts MUST be read with the other GitHub facts, so a cached GitHub reader caches them too.
- **FR-012**: The state document's definition (`skills/af-factory/references/status.md`) MUST describe the
  section, the states, the gate, the next entry and the brief line.

### Key Entities

- **Setup step**: one thing a repository needs after `factory init`; id, state, actor, check, runbook section,
  reason. Its order is the order the wizard walks.
- **Setup marking**: the maintainer's statement in the profile that a step does not apply, with the reason.
- **Gate `setup-incomplete`**: closed while a step is `todo`; blocks new work.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: For each of the seven steps, tests cover every state the step can take (`done`, `todo`, `n/a`,
  unknown) and the gate both closed and open.
- **SC-002**: Core and both existing products report no `todo` step on the day this lands, so no repository's
  new work is blocked by the change.
- **SC-003**: The setup adds a bounded number of GitHub calls per run: at most 13, plus one per active Actions
  policy and per active branch ruleset (a repository has a few), and none for a step the profile or the
  repository already decides (`n/a` by kind, overlay, trigger or marking).
- **SC-004**: A repository missing one step names exactly that step and its runbook section in the gate reason
  and in the first `next` entry after the alarms.

## Assumptions

- `gh` answers the issue types, the variables and secrets of a repository the maintainer administers, the
  Environments and their secrets, the Actions policies, the rulesets and core's public workflow runs and files;
  a refusal is treated as unknown except where the plan has no rulesets.
- Core's repository for a product is the `core.repository` of `.factory/factory.lock`.
- The wizard `af-setup` (US-49) is installed later as `skills/af-setup/SKILL.md` in core and as a generated copy
  (for example `.claude/skills/af-setup/SKILL.md`) in a product.
- A profile without an `agents` key means both agent tools, as `factory sync` reads it (ADR-0087,
  `generator/factory/profile.py`); the grilling's "Claude only" is corrected here and changes nothing today,
  because `vscode` is `n/a` until T-66 lands either way.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #513 | issue body, 2026-12-10 | scope and acceptance |
| FR-60, FR-61 | `docs/requirements/requirements.md`, proposed (CR-022) | the setup list, its gate, the resumable wizard |
| ADR-0101 | proposed, S2 | the `setup` section, its states, actor, check and the gate |
| ADR-0033 | accepted | the state document and its gates |
| ADR-0021 | accepted | the sync list and the sync App |
| ADR-0043 | accepted | the four issue types of an owner |
| ADR-0062 | accepted | the dashboard's cached reader and its contract |
| ADR-0074 | accepted | not breaking |
| ADR-0078 | accepted | the Jira Environment and its token |
| ADR-0087, ADR-0091 | accepted | the VS Code step (T-66) |
| ADR-0089 | accepted | rulesets where the plan allows (T-67) |
| ADR-0099 | proposed | the brief for the greeting |
| ADR-0100 | accepted | who performs a step |
| US-48, E6 | `docs/roadmap.md` | the item and its order after US-45 |
| `docs/runbooks/sync-app.md`, `issue-types.md`, `jira-overlay.md`, `product-sync.md`, template `bootstrap.md` | develop a328437 | the steps and their runbook sections |
