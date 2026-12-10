# Feature Specification: A pluggable measurement source for the execution record (#468)

**Feature Branch**: `feat/468-measurement-source`

**Created**: 2026-12-10

**Status**: Draft

**Input**: Task #468 (roadmap T-68, epic E6 #459, FR-38, CR-007): the execution record of US-20 (#238) reads
the coding agent's local session records through a pluggable source with one adapter per agent tool, so the
measurement works for Claude Code and for GitHub Copilot (ADR-0086, FR-58). The record itself
(`specs/<feature>/usage.json`, its format, the lean-path line, the call from `af-pr`) stays with US-20; this
item gives US-20 the measurements it writes and US-19 (#237, FR-37) the tool-neutral shape it reads. Acceptance
of the issue: a record can be produced from a Claude Code session and from a Copilot session (or names the
missing data for Copilot) through the same interface, with tests on recorded fixtures.

## Clarifications

### Session 2026-12-10 (feature grilling with the coordinating session, which answers for the maintainer under the delegation of 2026-12-09)

- Q: Is the decision recorded, and where? → A: This item writes one ADR, ADR-0095 (proposed), on the
  measurement source: one adapter per agent tool behind a common interface, what each adapter reads,
  unknown-not-zero and the time model. US-20's own ADR later decides the record's format and where and when
  it is written, and cites ADR-0095.
- Q: Where is the line between T-68 and US-20? → A: T-68 delivers the interface, the Claude Code and the
  Copilot adapters, the aggregation that turns the sessions of a branch into a tool-neutral summary and a
  command that prints that summary as JSON; it writes no file. US-20 owns `usage.json` (schema, version,
  path), the lean-path line, the fallback to the branch's commits, the call from `af-pr` and the delivery to
  products (`managed:` of `stacks/common/stack.yaml`).
- Q: How is the Copilot adapter built while no Copilot-harness session exists to inspect? → A: Against the
  record shape that third parties describe (`~/.copilot/session-state/<id>/events.jsonl`), defensively: an
  event or field it does not recognise gives an unknown value with a named gap, never zero. Its tests use
  synthetic fixtures labelled "assumed format". A follow-up Task of E6, T-73 (#495), verifies the adapter on a
  real VS Code Copilot-harness session and corrects the fixture.
- Q: How is work attributed to the branch? → A: An event counts for the branch when its record names the
  branch. Events of the same session before its first event on the branch are unattributed and reported
  apart. Where a tool records no branch, a session counts for the branch when its working directory is a
  worktree checked out on that branch; otherwise it is unattributed. Every worktree of the repository is
  scanned.
- Q: How are active and waiting time measured? → A: From the main thread's timestamps. Active is the time
  from a human prompt to the agent's last event before the next human prompt; waiting is the time from that
  last agent event to the next human prompt. A gap over 15 minutes is away and counts as neither. A
  subagent's time overlaps its parent and is not added; its tokens are added and marked as a subagent's.
- Q: Where do the Spec Kit step starts come from? → A: From the session's invocations of a `speckit-*` skill
  or command; the adapter reads only the step's name and the timestamp, and the earliest invocation of a step
  wins. Copilot: unknown, left to US-20's fallback to the commits.
- Q: How is an unknown value shown? → A: As `null`, with an entry `{tool, field, reason}` in a list of gaps;
  `0` only when it was measured as zero. A tool with no session for the branch is listed with zero sessions
  and every measure `null`.
- Q: Where does the code live? → A: A standard-library package `scripts/session_sources/` (the interface,
  the aggregation and the command; one module per adapter), tested with synthetic fixtures under
  `scripts/tests/`. It is not in `managed:` yet.

### Review round 1, 2026-12-10 (finding R1-4; the author's refinement, reported to the coordinating session)

- Q: Is a session that records no branch, in a linked worktree checked out on another branch, unattributed
  work of every branch its time overlaps? → A: No: it belongs to its worktree's branch only. The overlap rule
  for sessions with no recorded branch applies to the main worktree alone, whose checkout changes over time;
  otherwise every concurrent branch would report the same session as its own unattributed work. This narrows
  "otherwise it is unattributed" of the attribution answer above.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Measure a branch worked in Claude Code (Priority: P1)

The script of US-20 (and, until then, a maintainer at the terminal) asks the session source for the
measurements of a branch and gets, from the Claude Code session records, the models, the tokens and requests,
the active and the waiting time, the Spec Kit step starts and the work that came before the branch.

**Why this priority**: core and its products are worked in Claude Code today; without this the execution
record of US-20 has nothing to write.

**Independent Test**: a synthetic Claude Code record set of two sessions in two worktrees, one with a
subagent, one that starts on `develop` and moves to the branch; the command prints the expected summary.

**Acceptance Scenarios**:

1. **Given** a session whose lines name the branch, **When** the branch is measured, **Then** its tokens are
   summed per model, each API message once although it is written on several lines, and its requests are
   counted.
2. **Given** a session that worked on `develop` and then on the branch, **When** the branch is measured,
   **Then** the work before its first line on the branch is reported as unattributed, apart from the
   attributed work.
3. **Given** a session with a subagent, **When** the branch is measured, **Then** the subagent's tokens are
   added and shown as a subagent's, and its time is not added to the active time.
4. **Given** a session that invokes `speckit-specify`, then `speckit-plan` twice, **When** the branch is
   measured, **Then** the step starts are the first invocation of each step.
5. **Given** a human prompt, agent work for 4 minutes, a pause of 6 minutes and a pause of 40 minutes before
   the next prompts, **When** the branch is measured, **Then** active time is 4 minutes, waiting time is 6
   minutes and the 40 minutes count as neither.

### User Story 2 - Measure a branch worked in the Copilot harness (Priority: P1)

The same request gives, from the Copilot session records, what they hold, and names every measure that they
do not hold.

**Why this priority**: E6 makes Copilot a first-class tool (ADR-0086, FR-58); a record that is silent or zero
for Copilot work would mislead US-19's metrics.

**Independent Test**: synthetic Copilot records in the assumed format; the command prints the summary with
the gaps named.

**Acceptance Scenarios**:

1. **Given** a Copilot session in a worktree checked out on the branch, **When** the branch is measured,
   **Then** its models, tokens and requests are reported, and the step starts and the subagent split are
   `null` with a named gap.
2. **Given** a Copilot record that holds no usage events, **When** the branch is measured, **Then** its
   tokens are `null` with a named gap, never zero.
3. **Given** no Copilot record store on the machine, **When** the branch is measured, **Then** Copilot is
   listed as unavailable with zero sessions and every measure `null`.

### User Story 3 - One interface for every tool (Priority: P2)

A maintainer adding a third agent tool writes one adapter and registers it; the aggregation and the command
work for it unchanged.

**Why this priority**: US-20 and US-19 must not change when a tool is added or its record format changes.

**Independent Test**: a test adapter registered in a test produces a summary through the same aggregation.

**Acceptance Scenarios**:

1. **Given** an adapter that yields sessions of normalised events, **When** the branch is measured, **Then**
   the summary has the same shape for it as for the two built-in adapters.

### Edge Cases

- A record line that is not valid JSON, or an event of an unknown type: skipped, and counted in a gap when it
  would have carried a measure.
- Two sessions of the same tool on the branch at the same time: their times are added (the agent worked in
  both), their tokens are summed.
- A session that leaves the branch for another: its later events on the other branch are not counted.
- A worktree removed before the measurement, outside the repository's directory: its sessions are not found
  (US-20 measures while the branch's worktree exists).
- A Claude Code record that names no model or no usage on an assistant line: the line counts for time, not
  for tokens.
- The same branch name in another clone of the repository: not counted; only sessions whose working
  directory is the repository or one of its worktrees are read.
- A record line or event without a readable timestamp: skipped and counted in a gap; when it carries usage,
  the tokens and requests of its part are `null`. A session none of whose events has a readable timestamp,
  and a record file that cannot be opened, are named in a gap of the tool.
- A tool with only unattributed sessions for the branch: status `none`, its attributed part with zero
  sessions and every measure `null`, the unattributed part reported.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The session source MUST define one interface that every adapter implements: the tool's name,
  whether its records exist on this machine, and the sessions of a repository, each a list of normalised
  events (time, kind human / agent / subagent, the branch when recorded, the model and usage when recorded,
  the Spec Kit step when invoked) plus the gaps the adapter found.
- **FR-002**: The Claude Code adapter MUST read `<CLAUDE_CONFIG_DIR or ~/.claude>/projects/*/` session records
  and their `subagents/` records, only for sessions whose working directory is the repository or one of its
  worktrees, and MUST count each API message once.
- **FR-003**: The Copilot adapter MUST read `<COPILOT_HOME or ~/.copilot>/session-state/*/events.jsonl` in the
  assumed format of ADR-0095 and MUST report as unknown, with a gap, every measure the records do not hold.
- **FR-004**: The aggregation MUST attribute events to the branch by the rules of the Clarifications and
  report unattributed work apart. A session whose tool records no branch and whose working directory is the
  main worktree (whose checkout changes over time) is unattributed only when it overlaps the branch's
  lifetime (from the commit time of the branch's fork point from its base to the time of the measurement);
  otherwise it is ignored, so that every old session of the repository does not show up on every branch. A
  session with no recorded branch in a linked worktree of another branch belongs to that branch only.
- **FR-005**: The aggregation MUST compute active and waiting time from the main thread with a 15-minute away
  threshold, and MUST NOT add subagent time.
- **FR-006**: The summary MUST give per tool: status (measured: at least one session attributed to the
  branch; none; unavailable: no record store), number of sessions,
  models, tokens (input, output, cache read, cache write) and requests per model, with the subagents' share
  apart, active and waiting seconds, Spec Kit step starts, and the same usage and times for unattributed
  work; and a list of gaps `{tool, field, reason}`. An unknown value MUST be `null`, never `0`.
- **FR-007**: A command MUST print the summary of a branch as JSON on standard output and write no file; it
  takes the branch (default: the current one) and the tools (default: all).
- **FR-008**: No adapter, summary or test MUST carry a prompt, an answer, a tool input or output, or any other
  content of a session; only the names and values of FR-001.
- **FR-009**: The package MUST use only the Python standard library and run with `python3`.

### Key Entities

- **Session source (adapter)**: reads one agent tool's local session records into normalised sessions.
- **Normalised event**: time, kind, branch, model, usage, Spec Kit step – no content.
- **Usage**: input, output, cache-read and cache-write tokens and requests, each a count or unknown.
- **Branch summary**: the per-tool measurements of a branch and the gaps; the input of US-20's record.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: From the synthetic Claude Code fixture the command gives the expected tokens, requests, times,
  step starts and unattributed work exactly.
- **SC-002**: From the synthetic Copilot fixture the command gives the expected tokens and requests and names
  each missing measure; no Copilot measure is `0` unless the fixture records zero.
- **SC-003**: A third adapter is added in a test with no change to the aggregation or the command.
- **SC-004**: No output of the command and no fixture holds a sentinel text placed in the fixtures' prompts
  and answers.

## Assumptions

- The Copilot format is third-party described and unverified on a real VS Code Copilot-harness session; the
  follow-up Task T-73 (#495) checks it.
- Claude Code names a project directory after the working directory with every character other than a
  letter or a digit replaced by `-`; the adapter reads the directories of the repository and its worktrees
  and also checks the `cwd` of each line.
- Out of scope (US-20): `usage.json`, the lean-path line, the commit fallback, `af-pr`, delivery to products,
  cost in money. Out of scope (US-19): showing the record on the dashboard.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #468 | issue body, 2026-12-10 | scope and acceptance |
| #238 (US-20), #237 (US-19) | issue bodies | what the record holds and who reads it |
| #495 (T-73) | issue body, 2026-12-10 | the follow-up that verifies the Copilot format |
| FR-38, FR-37, CR-007 | `docs/requirements/`, accepted | the execution record's content, unknown-not-zero, unattributed work |
| FR-58, ADR-0086 | accepted | Copilot harness parity |
| ADR-0095 | proposed on this branch | the measurement source |
| Claude Code session records | metadata keys only, inspected 2026-12-10 | the Claude Code adapter |
| https://ccusage.com/guide/copilot/ | read 2026-12-10 | the assumed Copilot format |
| https://raw.githubusercontent.com/getagentseal/codeburn/main/docs/providers/copilot.md | read 2026-12-10 | the assumed Copilot format and location |
| https://docs.github.com/en/copilot/how-tos/copilot-sdk/features/usage-and-billing | read 2026-12-10 | Copilot usage events |
