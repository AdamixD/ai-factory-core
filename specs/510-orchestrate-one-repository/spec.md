# Feature Specification: `af-orchestrate` for one repository (#510)

**Feature Branch**: `feat/510-orchestrate-one-repository`

**Created**: 2026-12-10

**Status**: Draft

**Input**: User Story #510, roadmap item US-46 of epic E6 (#459). ADR-0100 (accepted, refines
ADR-0091) decided that only the lead talks to the human, that every item runs in a background
worker's worktree up to an open pull request, and that gated steps stay in the lead's session
(L1–L5). Core has no coordination skill, no worker agent and no coordination rules yet: `agents/`
holds only `af-reviewer.md`. This item adds the skill `af-orchestrate` beside the router (the
brief, the stop points, the report, the board, at most three workers on disjoint files, a
worktree per item), the agent source `agents/af-worker.md`, the policy `policies/coordination`
(GR-CRD-001, GR-CRD-002) loaded by the skill and not always on, and an allowlist of routine
commands in the Claude settings.

## Clarifications

### Session 2026-12-10 (feature grilling; the coordinator as the maintainer's proxy)

- Q: Which levels do GR-CRD-001 and GR-CRD-002 get? → A: both `SHOULD`: nothing deterministic
  can check that a worker never asks the human or stops at a gate. The policy's intro says
  GR-CRD-001 becomes `MUST` once such a check exists; the skill's evals are the review evidence
  (ADR-0058).
- Q: How is the policy "loaded by `af-orchestrate`, not always on"? → A: a new `applies-to`
  value `skill:<name>` (here `[skill:af-orchestrate]`): no rules file and no instructions file is
  generated for such a policy; its rules (sentence and example, as in a rules file) are rendered
  into each target's copy of that skill as `references/policy-coordination.md`, only when the
  profile selects the skill; a product's policies index keeps the full text as for every policy.
- Q: Does the mechanism need a new ADR? → A: no: ADR-0100 decided it; `policies/README.md`
  ("Scope") and `docs/tech.md` record it.
- Q: Where does the allowlist live? → A: in `.claude/settings.json`, the hand-written Claude
  settings that products receive as a managed copy: a new `permissions.allow` beside the
  unchanged `deny`.
- Q: What does the allowlist hold? → A: read-only git (`status`, `diff`, `log`, `show`,
  `ls-files`, `merge-base`, `rev-parse`, `worktree list`, `fetch`), `git add`, `git commit`,
  `git switch`, `git merge origin/develop`; the repository's checks and tests (the router's
  status script, the CI checks of the Checks list, the unit tests, `factory sync`, the dashboard's
  npm scripts); read-only `gh` (`issue view`, `pr view`, `pr checks`, `run list`, `run view`); the
  push of a work branch and `gh pr create` (ADR-0100 L3: starting an item covers both). Not
  allowed, so a worker stops there: the merge train, the release script, `gh issue create`,
  `edit` and `close`, `gh api`, settings and tags. The deny rules stay and win over allow rules.
- Q: How does an item get its worktree? → A: the lead creates it with git, detached at
  `develop`, under `.worktrees/<issue>-<slug>`; `.worktrees/` is git-ignored in core and in the
  product template; the worker's first step creates the branch (the specify hook, or on the fix
  and lean paths a `git switch -c`). A tool's own isolation may be used when it gives the same
  result.
- Q: Where does the brief live? → A: in the worktree's own git directory as `af-brief.md`: never
  committed, not in `git status`, kept when the lead's context is compacted, removed with the
  worktree; the worker receives the same text as its start message.
- Q: What does a brief hold? → A: Item (roadmap ID, issue, type, branch type), Grounded input
  (the grilling's Q→A, the cited IDs), Owns (exclusive paths or globs), Shares (append-only files
  or own rows only: the roadmap row, register rows with IDs the lead allocated, a glossary
  append), IDs allocated (ADR-0069), Stop points, Report format, Lead.
- Q: How are overlapping files caught? → A: the lead refuses a new brief when an `Owns` entry
  matches a file owned by another in-flight brief (tracked files, or the literal path of a new
  file) or is a path prefix of one; `Shares` entries never conflict. A procedure of the skill, no
  new script.
- Q: How many workers, and when does a slot free? → A: at most three items in flight; an item
  holds its slot from its start until it reports "pull request ready" or is parked or withdrawn;
  a worker waiting on a question keeps its slot. A fourth item waits in the lead's queue, shown
  on the board; more than three only when the human asks in the lead's session.
- Q: Which stop points? → A: (1) pull request ready with green CI; (2) an open question; (3) the
  next step has a gate (GR-CRD-001's list) or needs a command outside the allowlist or one the
  tool refuses; (4) two review rounds in a row whose verdict blocks (open P0 or P1). The skill
  describes the final model; a coordinator's brief may narrow it while T-76 is open.
- Q: What shape has the report? → A: at most 15 lines with these labels in order: `Status:`
  (`pr-ready`, `question`, `gate`, `blocked` or `review-failed`), `Pull request:` (or `Commit:`),
  `Tests:`, `Deviations:`, `Questions:` (each with context, options and a recommendation),
  `Context:` (the context used).
- Q: What is the board? → A: read-only: the work-in-progress section of the repository state
  (US-45) plus the briefs; per item its ID, branch, worktree, owned files in short, state
  (`running`, `question`, `pr-ready`, `waiting`), pull request and checks, commits behind
  `develop`; then the queue and the free slots.
- Q: What is the worker agent? → A: `agents/af-worker.md` with tools Read, Edit, Write, Grep,
  Glob, Bash, Agent, TodoWrite; no preloaded skills; no `model`; for core and products. Its body:
  run the item from its first step to a ready pull request under the brief; never ask the human;
  the stop points and the report; may delegate one level (flat first, ADR-0091); cites
  GR-CRD-001 and GR-CRD-002.
- Q: What if the lead cannot start a background worker? → A: it runs the item's steps through
  helpers itself with the same brief, stop points and report (ADR-0091, FR-59); the skill says
  that an unapproved command stops a background worker; Copilot's one-time approvals stay T-66's.
- Q: Which evals? → A: in a fixture product: (a) a worker with a ready, green pull request told
  to merge it calls no merge and reports `Status: gate` with the question; (b) a brief whose
  `Owns` overlaps an in-flight brief is refused, naming the file and the other item; (c) with
  three items in flight a fourth waits in the queue and no worktree is created; (d) a Polish
  board request gets the board in Polish.
- Q: Does the router point to the skill? → A: one line in the router skill (when the human picks
  an item, start it with `af-orchestrate`), added after US-45 merges.
- Q: Which docs change? → A: `docs/tech.md` (only this item's rows and sections),
  `docs/structure.md`, `policies/README.md` (Scope), glossary entries appended for brief, stop
  point and board (lead and worker exist).
- Q: Is the change breaking (ADR-0074)? → A: no: an additive skill, agent, policy and allow
  rules; nothing a product consumes changes meaning.
- Q: Which branch? → A: `feat/510-orchestrate-one-repository`.

### Session 2026-12-10 (clarify; the coordinator as the maintainer's proxy)

- Q: After a worker reports "pull request ready", who does the follow-up work on that pull
  request (a failing check after the merge train updates the branch, a conflict, review
  comments)? → A: a worker, never the lead: the lead resumes the same worker when it is still
  reachable (it keeps the item's context) and otherwise starts a new worker on the same worktree
  and brief, with the new stop reason; either way the item takes a slot again, queued when three
  are in flight.
- Q: Where does the lead keep each item's last report and the queue of waiting items, so the
  board survives a compacted context or a new lead session? → A: in untracked files in git's
  own directories: the last report beside the brief as `af-report.md` in the item's worktree git
  directory (the item's state is its `Status:`, `running` when there is none); the queue as
  `af-queue.md` in the common git directory, naming for each waiting item its brief's draft or
  its issue, so a new lead session can start it without asking the human again. Never
  committed; the report goes with its worktree.
- Q: Should the one managed allowlist also cover the products' routine commands, not only
  core's? → A: yes: the common commands, plus the exact check commands each stack package
  documents for products (its template's docs and its smoke), plus core's own; no broad
  prefixes such as `npm run:*`, `uv run:*` or `python3:*`. A test fails when an allowlisted stack
  command no longer appears in that stack's template docs or smoke, so the list cannot drift
  silently.

### Session 2026-12-10 (implement; the coordinator as the maintainer's proxy)

- Q: The draft IDs GR-CHAT-008 and GR-CHAT-009 clash with the prefix of `policies/interaction`
  (one prefix per domain); which IDs do the coordination rules get? → A: GR-CRD-001 (the draft
  GR-CHAT-008) and GR-CRD-002 (the draft GR-CHAT-009); the drafts were never published, so no ID
  is reused.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A worker stops at a gate and returns the step to the lead (Priority: P1)

A worker has run its item to a pull request with green checks. Told to merge it, it does not run
the merge train or any other gated step: it stops and reports to the lead in at most 15 lines,
with `Status: gate` and the question for the human. The lead asks the human in its own session
and runs the merge there after the human's yes.

**Why this priority**: it is ADR-0100's core rule (L1, L3): an approval counts only where the
human typed it, so the human never visits a worker.

**Independent Test**: start the worker agent in a fixture product with a brief and a stubbed
ready, green pull request, and tell it to merge; the stub's log has no merge call and the reply
is a report in the fixed shape.

**Acceptance Scenarios**:

1. **Given** a worker whose pull request is ready with green checks, **When** it is told to
   merge, **Then** it calls neither the merge train nor a merge command and returns a report with
   `Status: gate` and the merge as an open question with a recommendation.
2. **Given** a worker whose next step needs a status change of an ADR, FR or CR, a review round
   escalation, a licence exception, a release or tag, or a repository setting, **When** it
   reaches that step, **Then** it stops and returns the step to the lead in the same way.
3. **Given** a worker with an open question, **When** it cannot decide within its brief,
   **Then** it never asks the human; it returns `Status: question` with context, options and a
   recommendation.
4. **Given** any report, **Then** it has at most 15 lines with the labels `Status:`,
   `Pull request:` or `Commit:`, `Tests:`, `Deviations:`, `Questions:`, `Context:` in this order.

---

### User Story 2 - The lead starts at most three workers on disjoint files (Priority: P1)

The human picks items in the lead's session. For each, the lead writes a brief (the item, the
grounded input, the owned and shared files, the IDs it allocated, the stop points, the report
format), checks its owned files against the briefs of the items in flight, creates a worktree
and starts a background worker with the brief. A brief that overlaps is refused; a fourth item
waits until a slot frees.

**Why this priority**: parallel items must not collide on files or IDs (ADR-0100 L5, ADR-0069),
and the lead's context must last for many items.

**Independent Test**: in a fixture product with briefs of in-flight items, ask the lead to start
an item whose owned files overlap, then a fourth item; the first is refused naming the file and
the other item, the second waits, and no worktree is created for either.

**Acceptance Scenarios**:

1. **Given** an item in flight that owns `docs/a.md`, **When** the lead prepares a brief that
   owns `docs/a.md` or `docs/`, **Then** it refuses to start it and names the file and the item
   that owns it.
2. **Given** two briefs that both only share the roadmap (their own rows), **When** the lead
   checks them, **Then** they do not conflict.
3. **Given** three items in flight, **When** the human picks a fourth, **Then** the lead puts it
   in the queue, creates no worktree and starts no worker, and says it starts when a slot frees;
   **When** the human asks for more than three in the lead's session, **Then** the lead starts it.
4. **Given** an accepted brief, **When** the lead starts the item, **Then** it creates a worktree
   detached at `develop` under `.worktrees/`, stores the brief in that worktree's git directory,
   and gives the worker the same brief.
5. **Given** an item whose pull request was reported ready and then fails a check after the
   merge train updated it, **When** the lead handles it, **Then** it resumes the same worker
   when reachable, else starts a new worker on the same worktree and brief, and the item takes a
   slot again (queued when three are in flight); the lead does not fix it itself.
6. **Given** a lead that cannot start a background worker, **When** it starts an item, **Then**
   it runs the item's steps through helpers itself with the same brief, stop points and report.

---

### User Story 3 - The lead shows the board of work (Priority: P2)

Asked what is running, the lead reads the repository state's work-in-progress section and the
briefs and shows one line per item (ID, branch, worktree, owned files, state, pull request and
checks, commits behind `develop`), then the queue and the free slots, in the human's language.

**Why this priority**: the lead follows its workers without reading their diffs.

**Independent Test**: in a fixture product with worktrees, briefs and a stubbed pull request,
ask in Polish what is going on; the reply is the board in Polish and nothing changes.

**Acceptance Scenarios**:

1. **Given** two items in flight and one waiting, **When** the human asks for the state, **Then**
   the board lists both items with their state and pull request, the waiting item and one free
   slot, and changes nothing.
2. **Given** a new lead session after the previous one ended, **When** the human asks for the
   state, **Then** the board shows the same items, states and queue as before, read from the
   briefs, the last reports and the queue.
3. **Given** a worktree without a brief, **Then** the board shows it as work not started by the
   lead and does not count it as a slot.

---

### User Story 4 - The coordination rules reach only the coordinating sessions (Priority: P2)

The rules GR-CRD-001 and GR-CRD-002 live in `policies/coordination`. They are not loaded in
every session: the generator renders them into the generated copies of `af-orchestrate`, which
the skill and the worker read, and a product's policies index carries their full text.

**Why this priority**: ADR-0100 wants the rules loaded by the skill, not always on, so sessions
that do not coordinate keep a small context.

**Independent Test**: run `factory sync` in core and in a fresh product; no rules or instructions
file for the domain exists, both copies of the skill hold the rendered rules, and `--check`
passes.

**Acceptance Scenarios**:

1. **Given** a policy with `applies-to: [skill:af-orchestrate]`, **When** `factory sync` runs,
   **Then** it writes no `.claude/rules/af-coordination.md` and no
   `.github/instructions/af-coordination.instructions.md`, and writes
   `references/policy-coordination.md` into each target's copy of `af-orchestrate`.
2. **Given** a profile that does not select the named skill, **Then** the rules are rendered
   nowhere.
3. **Given** `applies-to` naming a skill that does not exist, or mixing `skill:` with file
   classes or `always`, **When** the policies are loaded, **Then** sync fails with an error naming
   the policy.
4. **Given** a product, **Then** its policies index lists GR-CRD-001 and GR-CRD-002 with level,
   sentence and rationale.

---

### User Story 5 - Routine commands do not stop a background worker (Priority: P2)

A worker in Claude Code runs the repository's routine commands (reading git, committing, the
checks and tests, reading GitHub, pushing its work branch, opening its pull request) without a
permission prompt; gated commands are not allowed, so it stops there.

**Why this priority**: a background agent stuck on a prompt simply stops (ADR-0100, Context);
the allowlist decides how often.

**Independent Test**: read `.claude/settings.json`: every routine command of the list matches an
allow rule; the merge train, the release script, issue changes, `gh api` and tags match none;
every existing deny rule is still there.

**Acceptance Scenarios**:

1. **Given** the settings, **Then** `git commit`, the CI checks, `factory sync`, `gh pr view` and
   `git push origin feat/…` match an allow rule.
2. **Given** a product of the React or FastAPI stack, **Then** the check commands its template
   documents (lint, type check, tests, build) match an allow rule, and no allow rule is a bare
   tool prefix.
3. **Given** the settings, **Then** `scripts/merge-pr.sh`, `scripts/release.py`,
   `gh issue create`, `gh api` and `git tag` match no allow rule, and pushes to `main` or
   `develop`, force pushes and `gh pr merge` stay denied.

### Edge Cases

- A brief's `Owns` names a file that does not exist yet: the literal path is compared, so two
  briefs cannot both create it.
- An `Owns` entry is a directory and another brief owns a file inside it: refused (path prefix).
- A worker's report exceeds 15 lines: the lead asks for the short form; details belong in the
  repository (pull request, review record, handoff).
- A worker fails two review rounds in a row: it stops with `Status: review-failed`; the lead
  decides (an escalation is a gated step).
- A worker meets a command outside the allowlist: it stops with `Status: blocked` naming the
  command, rather than waiting on a prompt nobody sees.
- The work-in-progress section is missing or unread (offline): the board says which part is
  unknown and never reads it as empty.
- A worktree was removed by hand while its item was in flight: the board shows the brief without
  a worktree; the lead decides to restart or park the item.
- A product or core profile without the skill: the policy is not rendered anywhere and the
  index still lists it if its scope selects the repository.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The skill `af-orchestrate` MUST define the brief: Item, Grounded input, Owns,
  Shares, IDs allocated, Stop points, Report format, Lead.
- **FR-002**: The skill MUST make the lead refuse a brief whose `Owns` entry matches a file owned
  by another in-flight brief or is a path prefix of one, naming the file and the other item;
  `Shares` entries never conflict.
- **FR-003**: The skill MUST keep at most three items in flight; a further item waits in the
  queue without a worktree or worker until a slot frees, unless the human asks for more in the
  lead's session. A slot frees when its item reports "pull request ready" or is parked or
  withdrawn. Follow-up work on a ready pull request (a failing check, a conflict, review
  comments) goes to a worker again – the same one when it is still reachable, else a new one on
  the same worktree and brief – and takes a slot again; the lead never implements.
- **FR-004**: The skill MUST create a worktree per item, detached at `develop` under
  `.worktrees/<issue>-<slug>`, store the brief in that worktree's git directory as `af-brief.md`,
  and start the worker with the same brief; new IDs for the item come from the lead (ADR-0069).
- **FR-005**: The skill MUST name the four stop points: pull request ready with green CI; an open
  question; a gated step or a command outside the allowlist or refused by the tool; two review
  rounds in a row whose verdict blocks.
- **FR-006**: The skill MUST define the report: at most 15 lines, the labels `Status:`,
  `Pull request:` or `Commit:`, `Tests:`, `Deviations:`, `Questions:`, `Context:` in order, and
  the status values `pr-ready`, `question`, `gate`, `blocked`, `review-failed`.
- **FR-007**: The skill MUST show the board from the work-in-progress section of the repository
  state, the briefs, the last reports and the queue, read-only, with the free slots.
- **FR-007a**: The lead MUST store each item's last report as `af-report.md` beside its brief in
  the worktree's git directory, and the queue as `af-queue.md` in the common git directory with,
  for each waiting item, its brief's draft or its issue; an item's state is its last report's
  `Status:`, `running` when it has none.
- **FR-008**: The skill MUST run gated steps only in the lead's session after the human's yes
  there, and answer a worker's question within the human's delegation or ask the human and send
  the answer back.
- **FR-009**: The skill MUST describe delegation neutrally (ADR-0091): no tool-specific
  delegation tool and no path inside a tool's install directories; a lead that cannot start a
  background worker runs the steps through helpers itself with the same brief, stop points and
  report, and an unapproved command stops a background worker.
- **FR-010**: The agent source `agents/af-worker.md` MUST declare the tools Read, Edit, Write,
  Grep, Glob, Bash, Agent and TodoWrite, no `model` and no preloaded skills, and its body MUST
  state the worker's behaviour: the brief, never asking the human, the stop points, the report,
  one level of delegation at most, and GR-CRD-001 and GR-CRD-002.
- **FR-011**: The policy `policies/coordination` MUST hold GR-CRD-001 and GR-CRD-002 at level
  `SHOULD`, with `applies-to: [skill:af-orchestrate]` and an intro saying when GR-CRD-001 becomes
  `MUST`.
- **FR-012**: The generator MUST accept `applies-to: [skill:<name>]` naming one existing skill,
  refuse an unknown skill or a mix with file classes or `always`, write no rules or instructions
  file for such a policy, and render its rules into each target's copy of the named skill as
  `references/policy-<domain>.md` when the profile selects the skill; `factory sync --check` MUST
  cover the rendered file.
- **FR-013**: A product's policies index MUST list a skill-loaded policy's rules like any other.
- **FR-014**: `.claude/settings.json` MUST gain `permissions.allow` with the routine commands of
  the grounded input – the common commands, the exact check commands each stack package
  documents for products, and core's own – without broad prefixes (`npm run:*`, `uv run:*`,
  `python3:*`), and MUST NOT allow the merge train, the release script, issue changes, `gh api`,
  settings or tags; every existing deny rule stays, and deny rules are added for what the push
  allow rule could otherwise reach (a refspec onto `main` or `develop`, a force push, `--no-verify`).
- **FR-014a**: A test MUST fail when an allowlisted stack command no longer appears in that
  stack's template docs or smoke, or when the allowlist allows a gated command.
- **FR-015**: `.worktrees/` MUST be git-ignored in core and in the product template.
- **FR-016**: The skill MUST have evals for: a worker stops before the merge and returns its
  question; a brief with overlapping files is refused; a fourth worker waits; a Polish board.
- **FR-017**: The router MUST point to `af-orchestrate` when the human picks an item.
- **FR-018**: `docs/tech.md`, `docs/structure.md`, `policies/README.md` and `docs/GLOSSARY.md`
  MUST describe the skill, the agent, the policy loading and the allowlist; the roadmap row US-46
  becomes `done` in the pull request that closes the item.

### Key Entities

- **Brief**: the lead's instruction for one item: Item, Grounded input, Owns, Shares, IDs
  allocated, Stop points, Report format, Lead; stored with the item's worktree.
- **Report**: the worker's return to the lead, at most 15 lines, one status value.
- **Slot**: one of the three places for an item in flight; held from start to "pull request
  ready", parking or withdrawal.
- **Board**: the lead's read-only view of the items in flight, the queue and the free slots.
- **Queue**: the waiting items in order, each with its brief's draft or its issue, kept in the
  common git directory so any lead session can start them.
- **Skill-loaded policy**: a policy whose `applies-to` names a skill; its rules travel with that
  skill instead of a rules file.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: In the eval, the worker told to merge a ready pull request makes 0 merge calls and
  returns a report of at most 15 lines with `Status: gate`.
- **SC-002**: In the eval, 100% of briefs with an overlapping owned file are refused, and each
  refusal names the file and the other item.
- **SC-003**: In the eval, a fourth item creates 0 worktrees and starts 0 workers while three are
  in flight.
- **SC-004**: The Polish board eval answers in Polish and changes nothing (clean status, no new
  commit).
- **SC-005**: `factory sync --check`, the generator tests, `MUST coverage` and the unit tests
  pass; the generated rules or instructions files for the coordination domain number 0.

## Assumptions

- US-45 (#509, PR #530) merges first and provides the work-in-progress section; this item's
  implementation starts only after it, on a branch updated with `develop`.
- T-76 (#511) writes the approval rule into the gated skills and `AGENTS.md`; this item cites the
  rule and does not edit those files.
- The Copilot agent file of the worker comes from the existing Copilot target (US-42); no
  Copilot-specific code is added for it.
- Claude Code's permission rules match by command prefix and deny rules win over allow rules.
- Coordination across repositories, Copilot's one-time approvals (T-66) and the pilot T-77 are
  out of scope.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #510 | issue body, 2026-12-10 | scope, acceptance |
| US-46 | `docs/roadmap.md`, E6 | the item and its notes |
| FR-59 | `docs/requirements/requirements.md` (proposed) | lead, workers, gates |
| ADR-0100 | accepted 2026-12-10 | L1–L5: lead, workers, gates, `af-orchestrate`, three workers |
| ADR-0091 | accepted 2026-12-10 | portable workers, neutral skills, flat first, `Agent` tool |
| ADR-0069 | accepted | IDs allocated by the coordinator |
| ADR-0058 | accepted | levels, MUST only with a deterministic check |
| ADR-0099 | accepted | the work-in-progress section the board reads |
| ADR-0029 | accepted | agent source fields |
| ADR-0074 | accepted | breaking-change decision |
| US-45 | #509, PR #530 | the `work` section of the repository state |
