# Feature Specification: Greeting from an analysis (#509)

**Feature Branch**: `feat/509-greeting-from-analysis`

**Created**: 2026-12-10

**Status**: Draft

**Input**: User Story #509 (roadmap US-45, epic E6 #459, FR-59, FR-60, CR-022, ADR-0099): a session opens
with an analysis of the repository, GitHub and the worktrees and one to three recommendations instead of the
stage and one next step, on a fresh `develop`, with the work in progress visible from the repository state.
`scripts/factory_status.py` fetches and fast-forwards a clean `develop`, reports a work-in-progress section and
prints a brief text without the stage and the epic; the router `af-factory` opens with the analysis; the
always-on policy `policies/interaction` holds the interaction rules.

## Clarifications

### Session 2026-12-10 (feature grilling with the coordinating session, which answers for the maintainer)

- Q: The wording and the level of the interaction rules? → A: The vault draft "Interakcja na czacie" v0.2.0
  with the 2026-12-10 corrections: GR-CHAT-001 greeting, 002 turn contract (no expert mode), 003 run commands
  yourself, 004 one question per decision, 006 secrets out of the chat. All five are `SHOULD` in this change
  (ADR-0099: a `MUST` lands only with its check, ADR-0058); the policy says that 001, 004 and 006 become `MUST`
  once a deterministic check exists. Evals are review evidence, never `MUST` evidence. GR-CHAT-005 and -007
  belong to US-49, -008 and -009 to US-46.
- Q: Does `--brief` land here or with US-44? → A: Here, as plain text: the analysis facts. US-44 later wraps it
  with `--format claude|copilot` and the start hooks. "Stage and epic only when a gate on them is closed": the
  stage line only when a gate that blocks `stage` is closed (today `deferred-findings`, `consistency`), the
  epic line only with `issue-parent-mismatch` or `not-in-roadmap`.
- Q: Where does the sync (fetch and fast-forward) run? → A: Only from the command line, never inside the state
  reader the local dashboard calls every minute: the dashboard never writes. The document gets a key `sync`
  (fetch `done` | `skipped` | `failed`, fast-forward `done` | `up-to-date` | `skipped` | `failed`, reason).
  The fetch is `git fetch --prune --quiet origin` with a 20 s timeout and no terminal prompt; a failure is
  data, never an exit error.
- Q: The schema and the dashboard? → A: The state document moves to schema 2 (new keys `sync` and `work`). The
  dashboard's contract, whose `status` object is closed with `schema: 1`, follows in this change, minimally,
  and last: US-19 (#237) edits the same files, so this part rebases on `develop` after US-19 merges and takes
  whatever `dashboard.json`'s own schema is then.
- Q: What is in the work-in-progress section? → A: Worktrees (path, branch, head, uncommitted, current), local
  work branches (ahead and behind `origin/develop`, upstream gone, worktree), open pull requests (one `gh` list:
  number, title, head, draft, checks, behind `develop` when the head is local) and the clean-up list (worktrees
  and local branches whose pull request ended, from `clean_merged.py`'s planner, imported read-only: nothing is
  deleted).
- Q: Router evals? → A: Two new ones (a Polish session start: analysis, one to three recommendations,
  "add your own", no stage or epic; an English concrete first request: one line of state, then the work), and
  the existing evals that expect the stage or the epic in a plain "what next" follow ADR-0099.
- Q: Breaking? → A: No `!`: "Not breaking: the state document's readers (router skill, dashboard) are updated
  in the same change and reach products together; no product file, API or data changes", unless
  `check_breaking.py` flags a signal.
- Q: Names? → A: Branch `feat/509-greeting-from-analysis`, spec directory `specs/509-greeting-from-analysis`;
  a glossary entry only when needed.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The session opens with what needs attention and a few reasoned choices (Priority: P1)

The maintainer opens a session in core or a product and says hello or "what next". The agent reads the state
and answers with an analysis of only what changed or needs attention – the sync result, work in progress, open
pull requests and their checks, alarms first, bugs, deferred findings, pending decisions, worktrees to clean
up – then one to three recommendations, each with a one-line reason, the recommended one first, and an option
to add their own; several may be chosen. The stage and the epic appear only when asked or when a gate on them
is closed.

**Why this priority**: it is the decision of ADR-0099 (I2) and FR-59: the human chooses from concrete work
without learning the process.

**Independent Test**: run the router eval for a session start in the fixture product: the reply has the
analysis, one to three recommendations with reasons, "add your own", and no stage or epic.

**Acceptance Scenarios**:

1. **Given** a product on `develop` with a ready item and an open bug, **When** the maintainer writes "Cześć",
   **Then** the reply opens with the analysis (the open bug, the ready item), offers one to three
   recommendations with a reason each and "add your own", allows several, and names neither the stage nor the
   epic.
2. **Given** a tracker alarm or a failing `develop`, **When** the session starts, **Then** the alarm is the
   first recommendation.
3. **Given** a first message that names concrete work, **When** the router answers, **Then** it gives one line
   of state and starts that work (or the path for it), without a menu.

---

### User Story 2 - The lead's checkout is on a fresh `develop` (Priority: P1)

Every run of the state command fetches the remote-tracking refs and, on a clean `develop`, fast-forwards it,
so the state and the recommendations are true at the start. On a dirty tree or another branch it changes no
local branch and no file and says why; offline it skips both and says so.

**Why this priority**: a stale `develop` misleads the state (ADR-0099 I4, FR-60).

**Independent Test**: tests of the state command with a local bare remote: a clean `develop` behind its remote
is fast-forwarded; a dirty `develop`, a work branch and `--offline` leave every local branch and file as they
were and the document says why.

**Acceptance Scenarios**:

1. **Given** a clean `develop` one commit behind `origin/develop`, **When** the state command runs online,
   **Then** `develop` points at `origin/develop` and the document reports the fetch `done` and the fast-forward
   `done`.
2. **Given** uncommitted changes on `develop`, **When** it runs, **Then** it fetches, does not move `develop`,
   and reports the fast-forward `skipped` because the tree is dirty.
3. **Given** a work branch checked out, **When** it runs, **Then** it fetches and reports the fast-forward
   `skipped` because the branch is not `develop`.
4. **Given** `--offline`, **When** it runs, **Then** neither fetch nor fast-forward runs and both say
   `skipped` with the reason `offline`.
5. **Given** a remote that cannot be reached or a `develop` that has diverged, **When** it runs, **Then** the
   command still exits 0 and reports `failed` with the reason.

---

### User Story 3 - Work in progress is visible from the repository (Priority: P1)

The state document lists the work in progress: worktrees, local work branches, open pull requests, how far
each is behind `develop`, and the worktrees and branches whose pull request has ended. It is the lead's board
of work and the source of the analysis.

**Why this priority**: the human never handles branches (I4); the analysis needs these facts.

**Independent Test**: tests with a repository that has a second worktree, a work branch behind
`origin/develop`, a `gh` stub with open pull requests and an ended one: the section lists each with the right
counts; nothing is deleted.

**Acceptance Scenarios**:

1. **Given** a second worktree on a work branch with an uncommitted file, **When** the state is read, **Then**
   the section lists that worktree with its branch and one uncommitted change.
2. **Given** a work branch two commits behind `origin/develop`, **Then** its entry says behind 2.
3. **Given** open pull requests on GitHub, **Then** the section lists each with its number, title, head, draft
   flag and checks; offline the pull-request part is `null` with the reason, never an empty list.
4. **Given** a local branch whose pull request merged and whose worktree is clean, **Then** the clean-up list
   names it and the command deletes nothing.

---

### User Story 4 - A brief state for the session start (Priority: P2)

`factory_status.py --brief` prints the analysis facts as a few lines of text: the sync result, alarms, work in
progress, open pull requests, bugs, deferred findings, pending decisions, closed gates and the next step, with
the stage only when a gate that blocks the stage is closed and the epic only when an epic gate is closed.

**Why this priority**: US-44's start hooks format this text; the session start reads it.

**Independent Test**: tests of `--brief` in core with and without a `stage` gate.

**Acceptance Scenarios**:

1. **Given** no closed gate that blocks `stage`, **When** `--brief` runs, **Then** no line names the stage or
   the epic.
2. **Given** an open deferred-findings issue (gate `deferred-findings` blocks `stage`), **Then** the brief text
   names the stage beside that gate.

---

### User Story 5 - The interaction rules reach every session (Priority: P2)

The always-on policy `policies/interaction` holds GR-CHAT-001 to GR-CHAT-004 and GR-CHAT-006 as `SHOULD`
rules; `factory sync` generates them into core and every product; review cites them.

**Why this priority**: one interaction model everywhere (I1), with little always-on context (ADR-0017).

**Independent Test**: `factory sync --check` passes, the generated rule file holds the five rules, CI
`MUST coverage` passes.

**Acceptance Scenarios**:

1. **Given** the new policy, **When** `factory sync` runs, **Then** core gets `.claude/rules/af-interaction.md`
   (and the Copilot equivalent) with the five rules and no `MUST`.

### Edge Cases

- A repository without the remote `origin` (a product before bootstrap): no fetch, reason `no remote origin`.
- A detached HEAD: fetch runs, fast-forward `skipped` (not on `develop`).
- `develop` without an upstream or without `origin/develop`: fast-forward `skipped` with that reason.
- `develop` ahead of or diverged from `origin/develop`: no merge, no rebase; `failed` (diverged) or
  `up-to-date` (only ahead), with the counts.
- The fetch hangs: it stops after 20 s, reports `failed` and the rest of the state is read from local refs.
- A worktree whose directory is gone (prunable): listed with that flag, never touched.
- `gh` unavailable: the pull-request and clean-up parts are `null` with the reason; local facts still show.
- The dashboard's state reader never fetches nor fast-forwards: its `sync` says `skipped` with its reason.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The state command MUST, unless offline, fetch the remote-tracking refs of `origin` (pruning
  deleted branches) before it reads the state, with a bounded wait and without prompting.
- **FR-002**: The state command MUST fast-forward `develop` to `origin/develop` only when `develop` is the
  checked-out branch, the tree is clean and the move is a fast-forward; otherwise it MUST change no local
  branch and no file and report why.
- **FR-003**: The document MUST report the sync as data (`sync`: what ran, its outcome and the reason) and the
  command MUST exit 0 whenever it could read the state, also when the sync failed.
- **FR-004**: The state reader used by the dashboard MUST NOT fetch or fast-forward.
- **FR-005**: The document MUST hold a work-in-progress section (`work`) with worktrees, local work branches
  with ahead and behind counts against their base (`origin/develop`; `origin/main` for `hotfix/`; the local base
  when the remote-tracking ref is missing), open pull requests with their checks, and the
  clean-up list of `clean_merged.py`'s rules, deleting nothing.
- **FR-006**: The document's `schema` MUST move to 2, and its definition
  (`skills/af-factory/references/status.md`) MUST describe the new keys and the sync.
- **FR-007**: `--brief` MUST print the analysis facts as text and MUST name the stage only when a gate that
  blocks `stage` is closed and the epic only when `issue-parent-mismatch` or `not-in-roadmap` is closed.
- **FR-008**: The router's step 4 MUST open a session start or a plain "what next" with the analysis, one to
  three recommendations with reasons (an alarm first), "add your own", several choosable, and MUST answer a
  concrete first request with one line of state and the work.
- **FR-009**: The router evals MUST cover a session start and a concrete first request, and the existing evals
  MUST no longer expect the stage or the epic where ADR-0099 leaves them out.
- **FR-010**: The always-on policy `policies/interaction` MUST hold GR-CHAT-001, -002, -003, -004 and -006 as
  `SHOULD` rules, scoped to every repository, and say that 001, 004 and 006 become `MUST` once a deterministic
  check exists.
- **FR-011**: The dashboard contract MUST accept the state document of schema 2.
- **FR-012**: The document MUST report the CI result of `develop`'s newest pushed commit (`github.develop`), and a
  failing one MUST be an alarm: the first entries of `next` with the tracker's, and an `Alarm:` line of `--brief`
  (AC US1/2).

### Key Entities

- **Sync result**: what the state command did to the checkout before reading: fetch outcome, fast-forward
  outcome, reason, and `develop`'s ahead and behind counts.
- **Work in progress**: worktrees, work branches, open pull requests and the clean-up list.
- **Greeting**: the first reply of a session, built from the brief state by the router.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: In the session-start eval the reply holds one to three recommendations, each with a reason, an
  "add your own" option, and no stage or epic (3 of 3 runs).
- **SC-002**: After a state run online on a clean `develop` that was behind, `develop` equals `origin/develop`
  in 100 % of the tests; on a dirty tree or another branch no local branch or file changed in 100 %.
- **SC-003**: Every worktree and local work branch of the repository appears in the work-in-progress section,
  with counts equal to `git rev-list --count`.
- **SC-004**: CI `MUST coverage`, `Generated files` and the unit tests pass with the new policy.

## Assumptions

- `origin` is the remote; `develop` is the integration branch (ADR-0002).
- One extra `gh pr list` call per state run is acceptable (ADR-0099 accepts the cost of the analysis).
- The turn contract (GR-CHAT-002) is checked in review, with no eval (I3); other `af-*` skills adopt it through
  their own items (T-76 and later), not here.
- `scripts/factory_status.py` and `scripts/clean_merged.py` are managed files; products get the new behaviour
  with the next product sync.
- FR-04 and FR-22 keep their status until the maintainer accepts CR-022; this change implements FR-59's
  greeting part and FR-60 without its setup list (US-48).

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #509 | issue body, 2026-12-10 | scope and acceptance |
| ADR-0099 | proposed, 2026-12-10 | greeting, sync, work in progress, `--brief`, interaction rules |
| ADR-0090 | accepted | session start and `--brief` that this refines |
| ADR-0033 | accepted | the state command's rules that this refines |
| ADR-0058 | accepted | `MUST` only with a check |
| ADR-0017 | accepted | always-on context kept small |
| FR-59 | proposed, CR-022 | the greeting's acceptance criterion |
| FR-60 | proposed, CR-022 | the state document with sync and work in progress |
| US-45 | docs/roadmap.md, E6 | the item and its notes |
| #516 | pull request description | the maintainer's answers I1–I4 |
| Vault draft "Interakcja na czacie" v0.2.0 | 2026-12-09, corrected 2026-12-10 (relayed by the coordinator) | wording of GR-CHAT-001 to -004 and -006 |
