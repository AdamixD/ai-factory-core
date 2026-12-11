# Feature Specification: Jira tickets carry the assignee of their GitHub issue (#624)

**Feature Branch**: `feat/624-jira-assignee`

**Created**: 2026-12-11

**Status**: Draft

**Input**: User Story #624, roadmap item US-57 of epic E9 (#534): the maintainer sees in Jira who works on
a ticket. Today `tracker-sync` never writes a ticket's assignee: the GitHub assignee only computes In
Progress (FR-65, ADR-0109), so run 48782448242 moved AF-195 (#619) to In Progress with nobody on it while
#619 was assigned. GitHub exposes no e-mail of an account and Jira hides most users' e-mails, so the bot
needs an explicit map from a GitHub login to the person's organisational account: the one organisational
e-mail that holds the organisation's subscription (the Copilot seat) and the Jira login (the maintainer's
decision of 2026-12-11). The map stays out of the repository.

## Clarifications

### Session 2026-12-11 (feature grilling, `af-grilling`; the maintainer answered every question)

- Q: What does the map hold? → A: a JSON object `{GitHub login: value}` in the variable `JIRA_PEOPLE` of
  the GitHub Environment `jira`, never in the repository. A value with `@` is an organisational e-mail,
  resolved to a Jira account and checked to be assignable in the project; any other value is a Jira
  accountId, only checked to be assignable (the way out when Jira hides an e-mail).
- Q: Several GitHub assignees? → A: the first mapped login in the order GitHub returns the assignees;
  each unmapped login gives one warning per run, naming the login only.
- Q: Who owns the field? → A: GitHub. The bot writes a ticket's assignee only when the computed GitHub
  assignee (or that login's map entry) changes; a manual change in Jira stays until then – no tug of war
  (ADR-0081).
- Q: Without the variable? → A: the feature is off: the bot writes no assignee and `bootstrap` does not
  require the permission to assign. Not breaking for products.
- Q: The first run with the map, when the register knows no last assignee? → A: the bot sets the assignee
  only where GitHub computes someone; it never clears a ticket on first sight, and records "nobody" as the
  baseline.
- Q: Done tickets too? → A: yes: every Ref with an issue (an `E`, `US-` or `T-` row with an issue, a Bug
  issue). Intake tickets are unchanged (ADR-0080).
- Q: When is a cached account refreshed? → A: when the fingerprint of the login's map value changes or
  Jira refuses an assignee write. The e-mail never reaches the register, a log, a report or a comment
  (GR-SEC-004); `bootstrap` resolves every person live.
- Q: A malformed map (not JSON, not an object, a login or a value of the wrong form)? → A: modes `project`
  and `full` stop with a configuration error (exit 2) before any Jira write; `bootstrap` reports a gap.
  Messages name the login, never the value.
- Q: A login that cannot be resolved (no account, more than one, not assignable)? → A: its tickets are
  unassigned and the run carries a warning naming the login (`project`, `full`); `bootstrap` reports a gap.
- Q: Build it now or when the maintainer works in a corporate organisation? → A: now (v0.5.0): the design
  depends only on Jira Cloud and a map outside the repository, and it can be tried on the maintainer's own
  account.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A ticket shows who works on it (Priority: P1)

The maintainer assigns a GitHub issue of a roadmap row or a Bug to a person whose login is in the map. The
next run of the bot (on the `assigned` event) sets that person's Jira account as the ticket's assignee;
unassigning the issue clears it.

**Why this priority**: it is the story: Jira shows who works on what without anyone assigning twice.

**Independent Test**: with a map of one login and the fake Jira, assign the issue, run mode `project` and
read the ticket's assignee; unassign, run again, read it empty.

**Acceptance Scenarios**:

1. **Given** the map names `alice` with an e-mail that resolves to one assignable account, **When** issue
   #2 (row US-1) is assigned to `alice` and the bot runs, **Then** the ticket of US-1 has that account as
   its assignee and the register holds the account, not the e-mail.
2. **Given** that ticket assigned, **When** `alice` is unassigned on GitHub and the bot runs, **Then** the
   ticket has no assignee.
3. **Given** the issue is assigned to `bot-helper` (unmapped) and then `alice`, **When** the bot runs,
   **Then** the ticket's assignee is `alice`'s account and the report carries one warning naming
   `bot-helper`.
4. **Given** the map value of `bob` is an accountId, **When** an issue of `bob` is projected, **Then** the
   bot checks only that the account is assignable and assigns it.
5. **Given** a closed issue with an assignee (a Done ticket), **When** the bot runs, **Then** its ticket
   carries that person too; an intake ticket's assignee is never written.

---

### User Story 2 - A person's manual change in Jira is kept (Priority: P1)

Someone reassigns a ticket in Jira. The bot keeps that change until the GitHub assignee changes, so it
never fights a person every hour.

**Why this priority**: without it the hourly `full` run would undo every manual change (ADR-0081).

**Independent Test**: project an assigned issue, change the ticket's assignee in the fake Jira, run
`full` twice: the manual assignee stays; change the GitHub assignee: the bot writes the new one.

**Acceptance Scenarios**:

1. **Given** the ticket of `alice`'s issue reassigned in Jira to another account, **When** `project` and
   `full` run with no change on GitHub, **Then** the ticket keeps the manual assignee and the bot writes
   no assignee.
2. **Given** the same ticket, **When** the issue is reassigned to `bob` on GitHub, **Then** the next run
   sets `bob`'s account.
3. **Given** the map is set for the first time and a ticket whose issue has no assignee carries an
   assignee set by hand, **When** the bot runs, **Then** that assignee stays and the register records
   "nobody" as the baseline; a later assignment on GitHub is written.

---

### User Story 3 - The maintainer adds a person and `bootstrap` proves the map (Priority: P2)

The maintainer adds a person to `JIRA_PEOPLE` by the runbook and runs `bootstrap`, which checks the
permission to assign and that each mapped person resolves to exactly one assignable Jira account.

**Why this priority**: a wrong map shows itself before projections write anything.

**Independent Test**: `bootstrap` against the fake Jira with a map of a resolvable, an unknown, an
ambiguous and a non-assignable person, and without the permission to assign.

**Acceptance Scenarios**:

1. **Given** a map whose every person resolves, **When** `bootstrap` runs, **Then** its check of the people
   passes and names how many people are mapped, never an e-mail.
2. **Given** a map with a person Jira does not find (a hidden e-mail), finds twice, or finds but cannot
   assign in the project, **When** `bootstrap` runs, **Then** it reports a gap naming that login.
3. **Given** a map and a platform account without the permission to assign issues, **When** `bootstrap`
   runs, **Then** it reports the missing permission; **Given** no map, **Then** the permission is not
   required.
4. **Given** a malformed map, **When** `bootstrap` runs, **Then** it reports a gap; **When** `project` or
   `full` runs, **Then** it stops with a configuration error before any Jira write.

---

### Edge Cases

- A login is in the map but its value changed (a new e-mail): the bot resolves it again and rewrites the
  assignee of its tickets, as a change.
- Jira refuses the assignee write (the account was deactivated or lost the project): the bot forgets the
  cached account, the ticket stays as it is, the run carries a warning naming the login; the next run
  resolves again.
- A login removed from the map is unmapped from then on: the computed assignee of its tickets becomes
  "nobody", a change, so the bot clears them and warns of the login.
- A login that cannot be resolved: its tickets are unassigned (the computed assignee is "nobody") and the
  run carries one warning naming the login, never the e-mail.
- GitHub logins are case-insensitive: `Alice` on the issue matches `alice` in the map.
- A row without an issue has no GitHub assignee: its ticket's assignee is never written.
- `--dry-run` resolves people (reads only) and lists the assignee writes it would make.
- No e-mail or token appears in a log, a report, a warning, a comment, the register or an alarm.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: WHILE the variable `JIRA_PEOPLE` is unset or empty (blank, or the empty object `{}`) THE bot SHALL write no assignee and
  `bootstrap` SHALL not require the permission to assign issues.
- **FR-002**: WHEN `JIRA_PEOPLE` is set THE bot SHALL read it as a JSON object from GitHub login to either
  an e-mail (a value with `@`) or a Jira accountId; IF it is not JSON, not an object, or has a login or a
  value of the wrong form THEN modes `project` and `full` SHALL stop with a configuration error (exit 2)
  before any Jira call and `bootstrap` SHALL report a gap, naming the login and never the value.
- **FR-003**: THE bot SHALL resolve an e-mail to exactly one active Jira account that is assignable in the
  project, and an accountId to an assignable account; zero accounts, more than one, or an account that is
  not assignable SHALL make the login unresolved.
- **FR-004**: THE bot SHALL keep each resolved login's accountId in its register with a fingerprint of the
  map value, never the value itself, and SHALL resolve a login again only when its fingerprint changes or
  Jira refuses an assignee write with that account.
- **FR-005**: THE bot SHALL compute a Ref's assignee as the account of the first login, in the order GitHub
  returns the issue's assignees, that is mapped and resolved; nobody when the issue has no such login.
  Every Ref with an issue counts (an `E`, `US-` or `T-` row and a Bug issue, Done included); an intake
  ticket and a row without an issue have no computed assignee and are never written.
- **FR-006**: THE bot SHALL write a ticket's assignee only when the computed assignee differs from the one
  the register recorded for that Ref; WHEN the register records none yet THE bot SHALL write only a
  computed person and record "nobody" otherwise; a ticket's assignee changed in Jira SHALL be kept until
  the computed assignee changes.
- **FR-007**: WHEN an issue's assignee is unmapped or unresolved THE run SHALL carry one warning per login
  naming the login and the runbook section; never an alarm, so the run's exit stays as without the map.
- **FR-008**: WHEN `JIRA_PEOPLE` is set THE `bootstrap` mode SHALL require the permission to assign issues
  (and Browse users and groups when the map holds an e-mail) and SHALL check every mapped login live, reporting a gap for each unresolved one.
- **FR-009**: No e-mail and no token SHALL appear in a log, a report, a warning, an alarm, a comment or the
  register (GR-SEC-004).
- **FR-010**: Core's and the products' `tracker-sync` workflow SHALL pass the Environment variable
  `JIRA_PEOPLE` to the bot; a product gets it with its next sync.
- **FR-011**: The runbook SHALL say how to add, change and remove a person, and how to find an accountId
  when Jira hides the e-mail.

### Key Entities

- **People map**: `JIRA_PEOPLE`, GitHub login → e-mail or accountId; held by GitHub, never in the
  repository.
- **Person entry of the register**: login → resolved accountId and the fingerprint of its map value.
- **Ticket entry of the register**: gains the last assignee the bot computed for the Ref (an accountId or
  "nobody").

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Assigning or unassigning a mapped person on an issue changes its ticket's assignee in the
  run of that event, with no other step by anyone.
- **SC-002**: A manual assignee in Jira survives any number of runs until the GitHub assignee changes.
- **SC-003**: Zero e-mail addresses in any report, log line, comment or register value of the tests.
- **SC-004**: A product without `JIRA_PEOPLE` sees no difference: the same Jira writes as before.
- **SC-005**: Adding a person takes one command from the runbook and one `bootstrap` run.

## Assumptions

- Jira Cloud through the gateway, as for the whole overlay (ADR-0078); Data Center is out of scope.
- The platform account's token has `read:jira-user` already (bootstrap requires it). Searching users by
  e-mail also needs the global permission Browse users and groups (without it Jira answers with nothing),
  so `bootstrap` requires it when the map holds an e-mail; checking assignable users needs Assign issues.
- The organisational e-mail of a person is the e-mail of their Jira account; Jira may hide it from the
  search, and then the map takes their accountId.
- The order of an issue's assignees is the order GitHub's REST API returns.
- Mapping Jira → GitHub and intake assignees are out of scope.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #624 | issue body, 2026-12-11 | scope, acceptance criteria, the map out of the repository |
| FR-49 | requirements register | the bot as the one writer of the Jira project |
| FR-65 | requirements register (CR-027) | the claim; the CR of this feature amends it with the assignee |
| ADR-0078 | accepted | the overlay, the platform account, the register |
| ADR-0080 | accepted | an intake issue's assignee is the intake claim, not work |
| ADR-0081 | accepted | no tug of war with a person; the fuse model |
| ADR-0109 | accepted | the assignee as a claim; the bot runs on `assigned` and `unassigned` |
| US-57 | `docs/roadmap.md` | the roadmap item of E9 |
