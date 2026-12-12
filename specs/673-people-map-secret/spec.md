# Feature Specification: tracker-sync keeps the people map out of public Actions logs (#673)

**Feature Branch**: `fix/673-people-map-secret`

**Created**: 2026-12-12

**Status**: Draft

**Input**: Bug #673 (P1, privacy; epic E9 #534): the managed workflow `tracker-sync` passes the people map
`JIRA_PEOPLE` (spec 624) to the bot as `${{ vars.JIRA_PEOPLE }}` in the step's environment
(`stacks/common/managed/tracker-sync.yml:116`, core's copy `.github/workflows/tracker-sync.yml:116`). GitHub
prints every step environment value in the step's header, and it masks only secrets. In a public repository the
whole map, with its organisational e-mails, was readable in the logs of two runs on 2026-12-12 (bootstrap and a
`full` dry-run; the variable and both logs have since been deleted). FR-65 (CR-029) and ADR-0114 promise that no
e-mail reaches a log. Expected: the map is an Environment **secret**, with no fallback to the variable; a
leftover variable is reported as ignored and unsafe; the runbook and the docs say secret.

## Clarifications

### Session 2026-12-12

No human answered in this session (a side session of the coordinator); the answers below are the coordinator's
decisions as product-owner proxy, the storage chosen by the maintainer, and are named in the hand-over.

- Q: Is this a defect or a requirements change? → A: Defect: FR-65 requires that the bot "name each unmapped or
  unresolved login in a warning and never an e-mail", and ADR-0114's first decision driver is "No personal data
  in the repository, a log, a report or the register"; every run of job `jira` prints the map's e-mails. FR-65's
  wording "Environment variable" names the mechanism that leaks, so a change request (CR-031, proposed) amends
  that word to "Environment secret", and a new ADR (ADR-0115, proposed) refines ADR-0114's storage.
- Q: fix or hotfix? → A: fix, from `develop`: no release carries the map yet (US-57 merged after v0.4.1, the latest tag).
- Q: Does the workflow fall back to the variable when the secret is unset? → A: No. Any reference to the variable
  in a step's environment prints its value; a fallback would keep the leak for everyone who has not moved.
- Q: Does the bot detect a leftover variable? → A: Yes, by presence only: the workflow passes whether the variable
  is non-empty (`true` or `false`, never its value), and every run reports a warning naming it ignored and unsafe.
- Q: The map can no longer be read back from GitHub. How does the maintainer check it? → A: `bootstrap` names the
  mapped logins (GitHub logins are public; values stay unnamed), besides resolving each one live.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The people map never appears in a run's log (Priority: P1)

A maintainer of a public repository sets the people map, as the runbook says, and runs `tracker-sync`. Anyone can
open the run's log. Nothing in it – the step header, the bot's output, an annotation, the job summary or the
report artifact – shows an e-mail or accountId from the map.

**Why this priority**: this is the bug: personal data of the organisation's people published to the world on
every run, against FR-65, ADR-0114 and GR-SEC-004.

**Independent Test**: the workflow test reads `stacks/common/managed/tracker-sync.yml` and core's copy: job
`jira` passes `JIRA_PEOPLE` from the Environment's secrets, and no workflow passes the variable's value anywhere.

**Acceptance Scenarios**:

1. **Given** the managed workflow, **When** job `jira` starts its bot step, **Then** the step's `JIRA_PEOPLE`
   comes from `secrets.JIRA_PEOPLE`, which GitHub masks in the step header and the log.
2. **Given** any workflow of the repository, **When** it is read, **Then** the variable `JIRA_PEOPLE` is never
   passed by value; only its presence (a boolean) may be.
3. **Given** a map whose single values are not the whole secret, **When** the bot runs in GitHub Actions,
   **Then** it registers each value as a mask before any other output, so a value printed by any later step
   line is masked too.

---

### User Story 2 - A leftover variable is reported, not used (Priority: P2)

A repository set the map as a variable before this fix. After the sync that brings the fix, the bot no longer
reads the variable. Every run reports a warning that the variable `JIRA_PEOPLE` exists, is ignored, and is unsafe
because a variable is printed by any workflow that reads it; it names the commands that move the map to the
secret and delete the variable.

**Why this priority**: without the warning the mirror silently stops for those repositories, and the variable
stays where the next careless reference prints it.

**Independent Test**: the bot run with the presence flag `true` reports the warning in `bootstrap`, `project`
and `full`; with `false` or unset it reports none.

**Acceptance Scenarios**:

1. **Given** a leftover variable and no secret, **When** `bootstrap` runs, **Then** the check "people" says the
   map is not set and carries the warning, and the run passes (a warning blocks nothing).
2. **Given** a leftover variable and the secret, **When** `project` or `full` runs, **Then** the bot uses the
   secret's map and the report carries the warning.
3. **Given** no variable, **When** any mode runs, **Then** no such warning appears.

---

### User Story 3 - The runbook and the docs say secret (Priority: P2)

The maintainer follows `docs/runbooks/jira-overlay.md`, "People": it sets the map with `gh secret set
JIRA_PEOPLE --env jira`, says why it is a secret (a variable is printed in public logs), how to change one
person (set the whole map again; a secret cannot be read back) and how to check it (`bootstrap` names the mapped
logins). `docs/tech.md` and the workflow's header say the same, while spec 624 stays as history (specs are
immutable), and the release notes
tell products they get the fix with their next sync and must move the map.

**Why this priority**: the runbook is how the map is set; the leak began by following it.

**Independent Test**: no document outside the history (accepted CR-029, accepted ADR-0114, spec 624's record and this spec) tells anyone to set a variable `JIRA_PEOPLE`.

**Acceptance Scenarios**:

1. **Given** the runbook, **When** the maintainer sets the map, **Then** the command is `gh secret set
   JIRA_PEOPLE --env jira` with the value typed in their own terminal, not in the chat (GR-CHAT-006).
2. **Given** `bootstrap` with a map, **When** it resolves every person, **Then** its fact names the mapped logins
   and never a value.

### Edge Cases

- A secret holding JSON: GitHub masks the whole value but not a part of it; the bot never prints a value and
  registers each value as its own mask in GitHub Actions (User Story 1, scenario 3).
- A malformed secret: as before, `project` and `full` stop before any Jira call and `bootstrap` reports a gap;
  messages name logins, never values; nothing is masked because nothing was parsed.
- The variable is set at repository or organisation level, not in the Environment: the presence check sees it
  the same way (`vars` resolves all levels) and the warning applies.
- A product: it syncs from release tags and no release carries the variable (US-57 merged after v0.4.1), so
  the fix reaches it before the map can; a repository that set the variable anyway gets the warning.
- `JIRA_USER` (the platform service account's e-mail, not a person's) stays a variable: out of scope.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: THE managed workflow `tracker-sync` SHALL pass the people map to the bot only from the Environment
  secret `JIRA_PEOPLE` and SHALL never pass the value of a variable `JIRA_PEOPLE`, in the managed source and in
  core's generated copy alike.
- **FR-002**: THE workflow SHALL pass the bot the presence of a variable `JIRA_PEOPLE` as `true` or `false` in
  `JIRA_PEOPLE_VARIABLE`, never its value.
- **FR-003**: WHEN `JIRA_PEOPLE_VARIABLE` is `true` THE bot SHALL report, in every mode that reaches Jira, a
  warning that the variable is ignored and unsafe, with the runbook's way to move the map and delete it; it SHALL
  never read the variable's value and the warning SHALL never block a run.
- **FR-004**: WHEN the bot runs in GitHub Actions with a valid map THE bot SHALL register each map value as a log
  mask before it prints anything else.
- **FR-005**: WHEN `bootstrap` resolves every mapped person THE fact of the check "people" SHALL name the mapped
  logins, and never a value.
- **FR-006**: THE runbook `docs/runbooks/jira-overlay.md` ("People"), `docs/tech.md` and the workflow's header
  comment SHALL name the secret `JIRA_PEOPLE` and the reason it is a secret; the pull request's
  description SHALL name the move, for the next release's notes.
- **FR-007**: THE register SHALL carry CR-031 (proposed) amending FR-65's "Environment variable `JIRA_PEOPLE`" to
  "Environment secret `JIRA_PEOPLE`", and ADR-0115 (proposed) SHALL refine ADR-0114's storage.

### Key Entities

- **People map**: unchanged (spec 624): `JIRA_PEOPLE`, GitHub login → e-mail or accountId; now an Environment
  secret, never readable back and masked in logs.
- **Presence flag**: `JIRA_PEOPLE_VARIABLE`, `true` while a variable `JIRA_PEOPLE` is non-empty at any level.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The regression tests – the workflow test asserting the secret and no variable value, and the people
  test asserting the leftover-variable warning – fail on the code before the fix and pass after it.
- **SC-002**: With the map set by the runbook, a run's whole log, summary and report contain no value of the map
  (0 occurrences in the fake-Jira tests, which scan every report, register and output for `@` and each value);
  the one exception is the mask commands of FR-004, which the runner consumes and never shows.
- **SC-003**: A repository with a leftover variable sees the warning on its first run after the sync, 100% of the
  time, in each mode.
- **SC-004**: A repository without the map sees no difference: the same Jira writes and no new warning.

## Assumptions

- Cause: spec 624 research R8 chose a variable because e-mails are not credentials and a variable can be read
  back; it missed that GitHub prints step environment values in the step header and masks only secrets.
- The coordinator has deleted the variable in core and the logs of both runs; this change does not clean up
  other repositories, and sets no secret or variable itself (the maintainer does, by the runbook).
- `vars.JIRA_PEOPLE` in an expression that only compares it to `''` prints the comparison's result, not the
  value: GitHub prints the evaluated environment value of the step, which is `true` or `false`.
- The add-mask command is processed by the runner and not shown in the log; values are validated (no whitespace)
  before they are registered, so a value cannot inject another workflow command.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #673 | 2026-12-12 | the report, the runs and the expected behaviour |
| FR-65 | CR-029, accepted 2026-12-11 | "never an e-mail"; the wording "Environment variable" amended by CR-031 |
| ADR-0114 | accepted 2026-12-11 | the driver "No personal data in … a log"; refined by ADR-0115 |
| ADR-0078 | accepted | the bot as Jira's one writer, its Environment `jira` |
| ADR-0098 | accepted | the managed workflow's source and core's generated copy |
| specs/624-jira-assignee/ | research R8, contracts/jira-people.md | the map's format and the decision this fixes |
| GR-SEC-004, GR-CHAT-006 | policies/secrets, policies/interaction | values never in output; secrets set in the human's terminal |
| https://docs.github.com/en/actions/security-for-github-actions/security-guides/using-secrets-in-github-actions | 2026-12-12 | secrets are masked, variables are not; structured secrets are masked only whole; add-mask |
