# Feature Specification: Point core's profile at the Jira project AF for the trial (#430)

**Feature Branch**: `chore/430-core-jira-profile`

**Created**: 2026-12-09

**Status**: Draft

**Input**: Task #430, roadmap item T-54 of epic E8 (#414): the maintainer decided on 2026-12-09
that the Jira trial T-50 runs on ai-factory-core itself – the Jira Free site
`https://af-site.atlassian.net`, the company-managed project `AF`, the label `af-core` – instead of
"a public repository with fictitious data". Core's own profile turns the overlay on
(`external-tracker: jira`, FR-49, ADR-0078), the Jira runbook says how the maintainer runs
`bootstrap --dry-run` against `AF` once the token exists, and roadmap T-50 records the decision
with its staged enabling.

## Clarifications

### Session 2026-12-09 (the maintainer, in this session)

- Q: Core has no tracker-sync workflow of its own (the managed workflow reaches products only,
  spec 424), so the key starts nothing in core today. How does core run mode `project` in stage 2,
  after US-36? → A: in stage 2 a separate item copies the managed workflow into core's own
  `.github/workflows/` (the Environment `jira`, the schedule); until then nothing in core calls
  Jira and the dry-run runs locally.
- Q: Does trialling on core depart from ADR-0078? → A: no: ADR-0078 names a "trial Jira project"
  and no repository, so no new ADR or change request; a new Task T-54 (#430) under E8 and a
  rewritten T-50 row record it.
- Fixed by the coordinator's brief (the maintainer's decision of 2026-12-09): project key `AF`
  (not `AFC`), label `af-core`; stages: (1) `bootstrap --dry-run` now, (2) mode `project` after
  US-36, (3) the intake gate after US-37 and US-38. The secret `JIRA_TOKEN` of the GitHub
  Environment `jira` is the maintainer's to add; no agent asks for or handles a Jira token.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Core's profile names its Jira project (Priority: P1)

The maintainer opens `.factory/factory.yaml` of core and finds the overlay turned on for the
trial: tracker `jira`, the site, the project `AF` and the label `af-core`, accepted by the same
validation as a product's profile.

**Why this priority**: every later stage of the trial (the dry-run, the projection, the intake)
reads the project and the label from this profile; without it the bot reports the overlay off.

**Independent Test**: load core's profile with the generator and with the bot's reader; both
accept it and the bot names the tracker `jira`.

**Acceptance Scenarios**:

1. **Given** core's profile after this change, **When** the generator validates it (`factory sync
   --check`), **Then** there is no error.
2. **Given** the same profile, **When** the bot is asked which tracker is on, **Then** it answers
   `jira`.

---

### User Story 2 - Turning the key on calls nothing in core's CI or merge train (Priority: P1)

A contributor opens a pull request, CI runs and the maintainer merges through the train, with no
`JIRA_TOKEN` anywhere. Nothing calls Jira and no check turns red because the secret is missing.

**Why this priority**: ADR-0078 and FR-49 forbid CI and the merge train to call Jira; a red
check from a missing secret would block every pull request of core.

**Independent Test**: list core's workflows and the merge train's files after the change: none
references Jira, the token or the Environment `jira`, and core still has no tracker-sync workflow.

**Acceptance Scenarios**:

1. **Given** core's workflows after the change, **When** they are searched for a call to Jira,
   **Then** none is found (the existing no-Jira test passes unchanged).
2. **Given** no secret `JIRA_TOKEN` in the repository, **When** CI runs on the pull request,
   **Then** every check it ran before still passes.

---

### User Story 3 - The maintainer runs the dry-run bootstrap against AF (Priority: P2)

Once the maintainer holds the token, the Jira runbook gives the commands that check the project
`AF` from a clone of core without writing to Jira, and what the result means.

**Why this priority**: stage 1 of the trial; it can wait for the token, the profile cannot.

**Independent Test**: read the runbook's section for core; it names the profile, the token's
handling outside the shell history, the dry-run command, the exit codes and what follows.

**Acceptance Scenarios**:

1. **Given** the runbook, **When** the maintainer follows the core section with the token,
   **Then** the bot reads the project `AF` and reports gaps without a write.
2. **Given** no token in the environment, **When** the dry-run is started, **Then** it stops with
   a configuration error that names the missing token and makes no call.

---

### User Story 4 - The roadmap records the trial on core (Priority: P2)

A reader of `docs/roadmap.md` sees that T-50 runs on ai-factory-core (project `AF`, label
`af-core`) with three stages, and that T-54 is the first.

**Why this priority**: the roadmap is core's plan (ADR-0044); a stale T-50 would send the trial to
a repository that will not exist.

**Independent Test**: read rows T-50 and T-54; CI `Roadmap` passes.

**Acceptance Scenarios**:

1. **Given** the roadmap, **When** T-50 is read, **Then** it names core, `AF`, `af-core` and the
   three stages, and no longer names a public repository with fictitious data.

### Edge Cases

- The token is missing: the dry-run stops with a configuration error (exit 2) before any call.
- A pull request touches the profile again (a typo in the key, the label or the site): the
  generator's check fails in CI `Generated files`, as for a product.
- Stage 2 adds the workflow to core: the spec 424 test that core has no copy must change then,
  in that item, not here.
- Core's issues and roadmap rows are public already; mirroring them to `AF` exposes nothing new.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Core's profile MUST set `external-tracker: jira` with `jira.site:
  https://af-site.atlassian.net`, `jira.project: AF` and `jira.label: af-core`, valid under
  US-34's rules (spec 416).
- **FR-002**: The change MUST add no workflow, job or step to core that calls Jira, references
  `JIRA_TOKEN` or the Environment `jira`; CI and the merge train MUST pass without the secret.
- **FR-003**: `docs/runbooks/jira-overlay.md` MUST give the steps by which the maintainer runs
  `bootstrap --dry-run` for core against `AF` locally once `JIRA_TOKEN` exists, and state that
  core has no tracker-sync workflow until stage 2.
- **FR-004**: Roadmap T-50 MUST name the trial on ai-factory-core (project `AF`, label
  `af-core`) and the staged enabling: dry-run now (T-54), mode `project` after US-36 through the
  managed workflow copied into core, the intake gate after US-37 and US-38; T-54 MUST have its
  row with issue #430.
- **FR-005**: `docs/` describing core's profile or the trial (`docs/tech.md`, the structure or
  architecture notes, if they say core's overlay is off) MUST agree with the change.

### Key Entities

- **Core's profile**: `.factory/factory.yaml` of ai-factory-core; gains the tracker keys.
- **Trial T-50**: the roadmap row of E8 that proves ADR-0078's confirmation on core.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Core's profile validates in both readers (generator and bot) with 0 errors.
- **SC-002**: 0 references to Jira, `JIRA_TOKEN` or the Environment `jira` in core's workflows and
  merge train files; every local check of `AGENTS.md` that this change touches passes.
- **SC-003**: The maintainer can run the dry-run against `AF` from the runbook alone, in one
  sitting, without asking an agent.
- **SC-004**: CI `Roadmap` passes and T-50 no longer mentions fictitious data.

## Assumptions

- The Jira site and project exist as the brief describes (company-managed project `AF`, the 10
  states of ADR-0081, Initiative, the intake filter); `bootstrap` reports any gap, not this change.
- The token's kind (the platform service account or the short-trial personal fallback of
  ADR-0078) is the maintainer's choice; the runbook covers both through `JIRA_USER`.
- The projection itself (US-36) and the intake gate (US-37, US-38) are out of scope.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #430 | issue body, 2026-12-09 | scope and acceptance of T-54 |
| #414 | epic E8 | the parent epic |
| FR-49 | `docs/requirements/requirements.md` | the profile keys and "no Jira in CI or the merge train" |
| ADR-0078 | Decision Outcome, Confirmation | the overlay, the trial's confirmation, the Environment `jira` |
| ADR-0081 | Decision Outcome | the 10 states the project `AF` carries |
| US-34 | #416, spec 416 | the validation rules of the keys |
| US-35 | #424, spec 424 | the bot's `bootstrap`, dry-run and the managed workflow that core does not copy |
| T-50 | `docs/roadmap.md` | the trial row rewritten here |
