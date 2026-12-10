# Feature Specification: Agent side of the Jira overlay (#449)

**Feature Branch**: `feat/449-jira-agent-side`

**Created**: 2026-12-10

**Status**: Draft

**Input**: User Story #449, roadmap item US-38 of epic E8 (#414): the agent side of the Jira
overlay. The router resolves a Jira key to its Ref with a personal read-only token
`JIRA_READ_TOKEN`, dispatches "check Jira" and shows the bot's alarms; `af-intake` claims an intake
issue and fetches the ticket's attachments and comments into a cache outside the repository, with
a snapshot compared before the pull request; a spec cites its ticket in a `**Jira**` line through
the base preset's spec template; `af-roadmap` writes `From #N` into a row's issue (FR-53, FR-56
proposed through CR-019; ADR-0078, ADR-0079, ADR-0080). It builds on US-37 (#435, #446).

## Clarifications

### Session 2026-12-10 (feature grilling, `af-grilling`; the maintainer answered every question)

- Q: Where does the agent's Jira reading live? → A: in a new standard-library script
  `scripts/tracker_read.py`, the pair of `tracker_sync.py` and managed into products like it. It
  sends only reads: a test checks that it calls no write operation of the gateway client it reuses
  from `tracker_sync.py`. Its commands are neutral (`ref`, `report`, `fetch`, `compare`); "Jira"
  stays only in the names the ADRs fixed (`JIRA_READ_TOKEN`, the `**Jira**` line). Every change to
  Jira still goes through GitHub and the bot (ADR-0078: one writer): a claim is an assignee, "not
  this product" a label, a withdrawal a closed issue, a link a `From #N` line.
- Q: Which token does an agent use? → A: `JIRA_READ_TOKEN`, a personal scoped API token with read
  scopes only (`read:jira-work`, `read:jira-user`), through the gateway like the bot; Basic with the
  person's e-mail in `JIRA_READ_USER`, Bearer without it; local only, never in the repository or CI.
  The token cannot write even when an agent errs.
- Q: Where does the router get the bot's alarms? → A: `scripts/factory_status.py` gets a key
  `tracker`, read only with `external-tracker: jira` and GitHub available: the latest finished run
  of the `tracker-sync` workflow (number, conclusion, time, link) and the `warnings` and `alarms`
  of its artifact `tracker-sync-report`. The router shows the alarms first at the start of a
  session, then the warnings.
- Q: What does "check Jira" run? → A: `gh workflow run tracker-sync.yml --ref develop -f mode=full`,
  without a dry-run, on the request of a person with write access and without a further
  confirmation; then it waits for the run and shows its report (alarms, warnings, changes).
- Q: What happens to a Jira key named in the chat? → A: `tracker_read.py ref KEY` reads the
  ticket's property `ai-factory` and gives its Ref (`<owner>/<repo>#N` or `<owner>/<repo>/US-14`);
  an unregistered ticket is "not platform work" (a draft or an intake candidate). Without the token,
  or when Jira cannot be read, the router falls back to the `intake` issue whose marker holds the
  key, as today, and says what it could not check. This serves the withdrawal and any request that
  names a key.
- Q: Is `af-intake` available in core? → A: yes, in core and in products (no `kind:product`): the
  Jira intake part (claim, cache, snapshot, compare) works in both; archiving into `docs/sources/`
  stays a product's (core keeps no source materials).
- Q: How does the session claim the issue? → A: at the start of an intake session on an intake
  issue from Jira, `gh issue edit N --add-assignee @me` first, then the fetch, so the snapshot is
  taken after the claim and every later change reaches the issue as the bot's comment. Another
  assignee → refuse, unless the person confirms taking the intake over from them.
- Q: What does the cache hold? → A: `~/.cache/ai-factory/intake/<owner>/<repo>/<KEY>/` (under
  `XDG_CACHE_HOME` when it is set): `ticket.md` (the summary and the description as Markdown, the
  way the bot writes its block), `comments.md` (author, time and text of each comment),
  `attachments/` (the original bytes; a file over 25 MB is skipped with a note, the limit of
  `docs/sources/`) and `snapshot.json` (the fingerprints `s`, `d`, `a` of the bot's `_text_prints`,
  `c` for the comments, and the time). Only what the team archives through `af-intake` reaches the
  repository.
- Q: How is the snapshot compared before the pull request? → A: `af-pr`, when the branch issue is
  an `intake` issue with a Jira marker, runs `tracker_read.py compare N`. A change (summary,
  description, attachments, comments) stops it: it shows what changed, the session fetches again,
  and the person decides whether the work still fits; only then the pull request. Without the
  token, or when Jira cannot be read, the pull request goes on with the line
  `Jira snapshot: not compared (<reason>)` in its description (ADR-0078: a Jira outage blocks no
  work).
- Q: Where is the `**Jira**` line? → A: the first line of the `## Sources` section that the base
  preset appends: `**Jira**: KEY` or `**Jira**: –`. Spec Kit 1.4.5 cannot insert a header line
  without replacing the whole upstream template, which would drift at every pin.
- Q: Which key does the line name, and is it checked? → A: the key of the intake ticket the work
  comes from (the spec's issue → `From #N` → the marker `jira:start KEY` of intake issue #N), `–`
  otherwise. With `external-tracker: jira`, CI `Spec artefacts` and the router's offline gate
  `spec-artefacts` require the line in a new spec, naming keys of `jira.project` (comma-separated)
  or `–`; without the overlay the line is not checked. Its agreement with `From #N` is checked by
  the review's `spec` axis.
- Q: When does `af-roadmap` write `From #N`? → A: when a new row comes from intake issue #N (an
  intake session on #N, or the maintainer names it), the body of the row's issue starts with the
  line `From #N` (`From <owner>/<repo>#N` across repositories) and does not copy the `jira:` block;
  one intake per row. The bot then links the row's ticket "relates to" the intake ticket (spec 435).
- Q: Which requirements change? → A: a new FR (add), FR-56 "Agent side of the external tracker
  overlay", through CR-019 (add); FR-53 stays; no new ADR.

### Session 2026-12-10 (`/speckit-clarify`)

- Q: When the person confirms taking an intake over from another assignee, does the session
  replace the assignee? → A: yes: the previous assignee is removed and the person added, with a
  comment on the issue naming who took it over, so an intake has one owner at a time.
- Q: When is the local intake cache deleted? → A: `tracker_read.py` deletes the directory of a key
  whose intake issue is closed, at every `fetch` and `compare` in that repository, and its command
  `clean` deletes the repository's cache by hand; Jira data does not stay on the disk without end.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The router shows the bot's alarms at the start of a session (Priority: P1)

A maintainer starts a session in a repository with the Jira overlay. Before anything else the
router tells them what the bot could not do: tickets whose corrections stopped (the fuse), tickets
nobody can take, an unreadable register.

**Why this priority**: an alarm means a person must act (ADR-0081); FR-49 says the bot raises it
in the router, and today nothing shows it.

**Independent Test**: with a fake `gh` that lists a finished `tracker-sync` run whose report holds
one alarm and one warning, `factory_status.py --json` gives both under `github.tracker`, and the router's
answer names the alarm before the next step.

**Acceptance Scenarios**:

1. **Given** `external-tracker: jira` and a finished run whose report has alarms, **When** the
   status is read, **Then** `github.tracker` holds the run (number, conclusion, time, link) and its
   `alarms` and `warnings`, and the router shows the alarms first, then the warnings.
2. **Given** `external-tracker: none`, **When** the status is read, **Then** `github.tracker` is
   `null` and no call about the workflow is made.
3. **Given** the overlay is on but the repository has no `tracker-sync` workflow, no finished run,
   or a run without a report, **When** the status is read, **Then** `github.tracker` says which one, and
   nothing is read as "no alarm".
4. **Given** GitHub is unavailable, **When** the status is read, **Then** `github.tracker` is `null` with
   the reason, never an empty list of alarms.

---

### User Story 2 - An intake session claims its issue and caches the ticket outside the repository (Priority: P1)

A maintainer starts intake on an intake issue that came from Jira. The session assigns the issue
to them, which stops the bot from rewriting its block, and fetches the ticket's text, comments
and attachments into a cache outside the repository, with a snapshot.

**Why this priority**: ADR-0080 and FR-53: comments and attachments never go into the issue, and
the session needs them; the claim is what US-37's bot waits for.

**Independent Test**: against a fake Jira and a fake `gh`, the intake on intake issue #11 holding
`FM-9` assigns #11, writes `ticket.md`, `comments.md`, the attachments and `snapshot.json` under
the cache directory, and leaves `git status` clean.

**Acceptance Scenarios**:

1. **Given** an open intake issue with a Jira marker and no assignee, **When** an intake session
   starts on it, **Then** the issue is assigned to the person before the ticket is fetched, and the
   cache holds the ticket, its comments, its attachments and the snapshot.
2. **Given** the issue is assigned to someone else, **When** the session starts, **Then** it
   refuses and names the assignee, unless the person confirms taking the intake over; then the
   previous assignee is replaced by the person and a comment names the takeover.
3. **Given** an attachment over 25 MB, **When** the ticket is fetched, **Then** that file is
   skipped and `ticket.md` names it with its size; the others are fetched.
4. **Given** no `JIRA_READ_TOKEN`, **When** the session starts, **Then** the issue is still
   claimed, the fetch is reported as not done with the reason, and the issue's block is the text
   the session works from.
5. **Given** an intake issue written by hand (no marker), **When** the session starts, **Then** no
   claim and no fetch are needed: intake goes on as before.
6. **Given** a product, **When** the team wants an attachment kept, **Then** `af-intake` archives
   it from the cache into `docs/sources/` as any other material; in core nothing is archived.

---

### User Story 3 - `af-pr` stops when the ticket changed after the snapshot (Priority: P1)

Before the pull request of an intake issue, `af-pr` compares the ticket with the session's
snapshot. When someone changed the ticket in Jira meanwhile, the pull request waits until the
session fetches it again and the person confirms the work still fits.

**Why this priority**: ADR-0080 Confirmation: "a changed ticket is reported before the pull
request"; it keeps a pull request from recording an intake that no longer matches its ticket.

**Independent Test**: with a fake Jira whose ticket gains a comment after the fetch,
`tracker_read.py compare 11` exits with the change named (`comments`); with the ticket unchanged it
exits 0.

**Acceptance Scenarios**:

1. **Given** a branch whose issue is an intake issue with a Jira marker and a snapshot, **When**
   `af-pr` runs and the ticket is unchanged, **Then** it goes on.
2. **Given** the summary, description, attachments or comments changed, **When** `af-pr` runs,
   **Then** it stops and names what changed; after a new fetch and the person's confirmation it
   goes on.
3. **Given** no token, no snapshot or Jira cannot be read, **When** `af-pr` runs, **Then** it goes
   on and the description carries `Jira snapshot: not compared (<reason>)`.
4. **Given** a branch whose issue is not an intake issue from Jira, **When** `af-pr` runs,
   **Then** no comparison is made.

---

### User Story 4 - A Jira key in the chat resolves to its work (Priority: P2)

Someone says "withdraw AF-12" or "what is AF-31?". The router reads the ticket's registration and
names the issue or roadmap row it mirrors; an unregistered ticket is named as not platform work.

**Why this priority**: the withdrawal resolves only keys held by an intake issue today ("the Jira
lookup comes with core US-38").

**Independent Test**: against a fake Jira, `tracker_read.py ref AF-12` prints the Ref
`AdamixD/ai-factory-core/US-14` for a registered Story ticket, and "not registered" for a draft.

**Acceptance Scenarios**:

1. **Given** a registered ticket, **When** its key is named, **Then** the router names its Ref
   (an issue `#N` or a row ID) and goes on with the request on that subject.
2. **Given** a ticket registered to another repository, **When** its key is named, **Then** the
   router names that repository and does nothing here.
3. **Given** an unregistered ticket, **When** its key is named, **Then** the router says it is
   not platform work (a draft, or an intake candidate the bot has not taken yet).
4. **Given** no token or Jira cannot be read, **When** a key is named, **Then** the router looks
   for the `intake` issue whose marker holds the key and says that the registration was not
   checked.

---

### User Story 5 - "Check Jira" runs the bot now (Priority: P2)

A maintainer does not want to wait for the hourly schedule: they ask to check Jira, and the router
dispatches the bot, waits, and shows what it did.

**Why this priority**: ADR-0078 names the router's dispatch as one of the bot's triggers.

**Independent Test**: with a fake `gh`, "check Jira" dispatches `tracker-sync.yml` on `develop`
with `mode=full`, then reads that run's report.

**Acceptance Scenarios**:

1. **Given** the overlay on and a person with write access, **When** they ask to check Jira,
   **Then** the router dispatches the workflow in mode `full` on `develop`, waits for the run and
   shows its alarms, warnings and changes.
2. **Given** a person without write access, **When** they ask, **Then** the router refuses and
   changes nothing.
3. **Given** the overlay off, or no `tracker-sync` workflow in the repository, **When** they ask,
   **Then** the router says so and dispatches nothing.

---

### User Story 6 - A spec cites its intake ticket (Priority: P2)

A spec written for work that came from a Jira intake names that ticket in a `**Jira**` line, so a
reader can trace the work back to the request. With the overlay on, CI makes sure every new spec
has the line.

**Why this priority**: ADR-0079: a spec cites its ticket in a `**Jira**` field of `spec.md` only.

**Independent Test**: `check_spec_artifacts.py` on a branch with a new spec without the line fails
in a repository with `external-tracker: jira` and passes in one with `none`.

**Acceptance Scenarios**:

1. **Given** the base preset installed, **When** `/speckit-specify` writes a spec, **Then** its
   `## Sources` starts with a `**Jira**:` line to fill.
2. **Given** `external-tracker: jira`, **When** a new spec's Sources has no `**Jira**:` line, or
   one that names a key outside `jira.project`, **Then** CI `Spec artefacts` and the router's gate
   `spec-artefacts` fail and name the line.
3. **Given** `external-tracker: jira`, **When** the line is `**Jira**: AF-12` or `**Jira**: –`,
   **Then** the check passes.
4. **Given** `external-tracker: none`, **When** the line is missing, **Then** the check passes.
5. **Given** a spec whose issue starts with `From #N` and #N is an intake issue holding `AF-12`,
   **When** the spec is written, **Then** its line names `AF-12`.

---

### User Story 7 - A row from an intake links back to it (Priority: P3)

When the maintainer turns an intake into a roadmap row, the row's issue starts with `From #N`, and
the bot links the row's ticket to the intake ticket.

**Why this priority**: spec 435 built the link on the bot's side; the line has to be written.

**Independent Test**: an `af-roadmap` eval: a row created from intake issue #11 gets an issue whose
body starts with `From #11` and does not hold the `jira:` block.

**Acceptance Scenarios**:

1. **Given** a new row from intake issue #N, **When** `af-roadmap` creates its issue, **Then** the
   body starts with `From #N` and does not copy the block between the `jira:` markers.
2. **Given** a row that does not come from an intake, **When** its issue is created, **Then** no
   `From` line is written.

---

### Edge Cases

- The latest finished run failed before writing its report (a configuration error): `github.tracker`
  names the run and its conclusion and says the report is missing; a failure is never "no alarm".
- Several runs: the latest finished one counts, whatever its event (push, schedule, dispatch).
- "Check Jira" while a run is in progress: the dispatched run waits in the workflow's
  `concurrency` group; the router waits for the run it dispatched, not the earlier one.
- A ticket with several comments edited after the snapshot: the comment fingerprint changes, and
  the comparison names `comments`.
- A ticket that disappeared or that the token cannot see: `fetch` and `compare` report it as not
  readable, and `af-pr` records "not compared".
- The cache directory already holds an older fetch of the same key: a new fetch replaces it as a
  whole, so no stale attachment remains.
- An attachment whose file name holds a path separator or `..`: it is saved under a safe name
  inside `attachments/`, never outside the cache directory.
- An intake issue closes (handed over, withdrawn, not this product): its cache directory is deleted
  at the next `fetch` or `compare` in the repository, or by `clean`.
- The issue's assignee is the person themself already: the claim changes nothing and goes on.
- A key of a project other than `jira.project`: `ref` still reads it (one project may hold several
  repositories, other projects may not); the `**Jira**` line accepts only `jira.project`.
- The token is set but lacks a scope: Jira answers 401 or 403 and the fallback applies, with the
  status named, never the token.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `scripts/tracker_read.py` MUST read Jira only (no write operation of the gateway
  client), with `JIRA_READ_TOKEN` (Basic with `JIRA_READ_USER` when it is set, Bearer otherwise),
  through the same gateway and profile as `tracker_sync.py`, and MUST never print the token
  (GR-SEC-004). Without `external-tracker: jira` it MUST make no call to Jira.
- **FR-002**: `tracker_read.py ref KEY` MUST print the Ref of a registered ticket and the
  repository it belongs to, or that the ticket is not registered; its exit code MUST tell a
  registered ticket, an unregistered one and a read failure apart.
- **FR-003**: the router MUST resolve a Jira key named in the chat with `ref`; on a read failure or
  without the token it MUST fall back to the `intake` issue whose marker holds the key and say that
  the registration was not checked.
- **FR-004**: `factory_status.py` MUST add the key `tracker` under `github` (`github.tracker`: read
  from GitHub, so it follows `--offline`; the meaning of the other keys is unchanged): `null` without `external-tracker: jira`; otherwise the latest finished run of the
  workflow `tracker-sync.yml` (number, conclusion, time, link) with the `alarms` and `warnings` of
  its artifact `tracker-sync-report`, or a `reason` (offline, no workflow, no finished run, no
  report, an error), never an empty list in place of an unknown.
- **FR-005**: the router MUST show `tracker.alarms` before any other entry of its answer, then
  `tracker.warnings`.
- **FR-006**: on "check Jira" from a person with write access, the router MUST dispatch
  `tracker-sync.yml` on `develop` with `mode=full` and no dry-run, wait for that run and show its
  report; it MUST refuse without write access and when the overlay or the workflow is missing.
- **FR-007**: `af-intake` MUST be available in core and in products; its Jira intake part MUST,
  for an `intake` issue with a Jira marker, assign the issue to the person first and then fetch,
  and MUST refuse an issue assigned to someone else unless the person confirms the takeover, which
  replaces the previous assignee and comments on the issue who took it over.
- **FR-008**: `tracker_read.py fetch N` MUST write the ticket (`ticket.md`), its comments
  (`comments.md`), its attachments (`attachments/`, a file over 25 MB skipped with a note) and
  `snapshot.json` into `~/.cache/ai-factory/intake/<owner>/<repo>/<KEY>/` (`$XDG_CACHE_HOME`
  in place of `~/.cache` when set), replacing an earlier fetch, and MUST never write inside the
  repository. At every `fetch` and `compare` it MUST delete the cache directories of the
  repository's keys whose intake issue is closed, and `tracker_read.py clean` MUST delete the
  repository's whole cache.
- **FR-009**: `tracker_read.py compare N` MUST compare the ticket with `snapshot.json` and name the
  parts that changed (`summary`, `description`, `attachments`, `comments`), with exit codes that
  tell unchanged, changed and not compared apart.
- **FR-010**: `af-pr`, for a branch whose issue is an `intake` issue with a Jira marker, MUST run
  `compare` and stop on a change until a new fetch and the person's confirmation; when the
  comparison cannot run it MUST go on and write `Jira snapshot: not compared (<reason>)` into the
  description.
- **FR-011**: the base preset's spec template MUST start `## Sources` with a line
  `**Jira**: [KEY of the intake ticket, or –]`, and its version MUST be bumped in `preset.yml` and
  in every bundle that lists it.
- **FR-012**: with `external-tracker: jira`, `check_spec_artifacts.py` (CI `Spec artefacts` and the
  router's gate `spec-artefacts`) MUST fail a new spec whose `## Sources` has no `**Jira**:` line
  or one whose value is neither `–` nor keys `<jira.project>-<n>` separated by commas; without the
  overlay it MUST not check the line. The check MUST stay offline.
- **FR-013**: `/speckit-specify` (through the template's instruction) MUST fill the line with the
  intake ticket's key when the spec's issue starts with `From #N` and #N holds a Jira marker, and
  `–` otherwise; the review's `spec` axis checks the agreement.
- **FR-014**: `af-roadmap` MUST start the body of a new row's issue with `From #N` (`From
  <owner>/<repo>#N` across repositories) when the row comes from intake issue #N, and MUST not copy
  the `jira:` block.
- **FR-015**: `tracker_read.py` MUST be listed in `managed:` of `stacks/common/stack.yaml`, and the
  docs (`docs/tech.md`, `docs/architecture.md`, `docs/structure.md`,
  `docs/runbooks/jira-overlay.md`, the router's status reference) MUST describe the agent side and
  `JIRA_READ_TOKEN`.

### Key Entities

- **Ref**: the GitHub object a registered ticket mirrors, from the ticket's property `ai-factory`:
  `<owner>/<repo>#N` (an issue) or `<owner>/<repo>/<row ID>` (a roadmap row).
- **Intake cache**: the directory of one intake ticket outside the repository, with the ticket's
  text, comments, attachments and snapshot; personal to the machine.
- **Snapshot**: the fingerprints of the ticket's summary, description, attachments and comments
  at the last fetch, with the time.
- **Tracker report**: the JSON artifact `tracker-sync-report` of a `tracker-sync` run, whose
  `alarms` and `warnings` the router shows.
- **`**Jira**` line**: the first line of a spec's Sources, naming the intake ticket(s) of the work
  or `–`.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: An alarm of the latest bot run is shown at the start of every session in a
  repository with the overlay, before any proposed next step (router evals and status tests).
- **SC-002**: An intake session leaves no Jira comment or attachment in the repository: after it,
  `git status` shows nothing from the cache (eval).
- **SC-003**: Every change of a ticket's summary, description, attachments or comments after the
  snapshot is caught before the pull request (tests with each of the four changes).
- **SC-004**: No agent command writes to Jira: the read script's tests fail on any write operation,
  and the token it documents has read scopes only.
- **SC-005**: Every new spec in a repository with the overlay names its intake ticket or `–` (CI),
  and none is required in a repository without it.
- **SC-006**: A Jira key resolves to its issue or row in one step when the token is set, and the
  request still proceeds without it for keys held by intake issues.

## Assumptions

- The Jira site and project are the ones of `.factory/factory.yaml`; a personal scoped token reads
  them through the gateway like the bot's token (docs/runbooks/jira-overlay.md, step 1).
- Core has no `tracker-sync` workflow until T-50 stage 2: until then `github.tracker` reports "no
  workflow" and "check Jira" says it is not installed; tests use a fake `gh`.
- The artifact `tracker-sync-report` keeps the shape of spec 429 and 435 (`alarms`, `warnings`
  lists of strings); the router reads it with `gh run download`.
- `gh issue edit --add-assignee @me` works for a person with write access; a product's
  collaborators who can run intake have it.
- The fake Jira of `scripts/tests/` serves the reads `tracker_read.py` uses (issue with fields,
  properties, comments, attachment content), validated against the pinned OpenAPI extract.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #449 | issue body, 2026-12-10 | scope and acceptance of US-38 |
| US-38 | `docs/roadmap.md`, E8 | the roadmap item |
| FR-53 | `docs/requirements/requirements.md` | the intake session's fetch and comparison |
| FR-56, CR-019 | `docs/requirements/requirements.md`, `docs/requirements/changes.md` (proposed) | the agent side as a requirement |
| FR-49 | `docs/requirements/requirements.md` | the alarm "in the router" |
| ADR-0078 | accepted | agents read Jira only with `JIRA_READ_TOKEN`; the router's dispatch |
| ADR-0079 | accepted | Ref, the `**Jira**` field of `spec.md` |
| ADR-0080 | accepted | the cache, the snapshot and its comparison before the pull request |
| ADR-0081 | accepted | alarms (fuse) a person must act on |
| ADR-0083 | accepted | the label `intake` |
| specs/435-tracker-sync-intake-gate | spec.md, the hand-over of US-37 | the intake issue's shape and claim rule, `_text_prints`, the report's `warnings` and `alarms`, `From #N` |
| Spec Kit v1.4.5 | `docs/presets/developing.md` at 6ba8bee | preset strategies: append cannot place a header line |
