---
status: accepted
date: 2026-12-10
decision-date: 2026-12-10
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines:
---
# ADR-0095 The execution record measures agent work through one session-source adapter per tool

## Context and Problem Statement
FR-38 (CR-007) wants an execution record of a branch – the tool, the models, the tokens or requests, the
active and the waiting time, the start of each Spec Kit step – measured from the coding agent's local
session records, never written by the agent, unknown and not zero when a tool cannot be measured, and work
before the branch existed reported as unattributed. US-20 (#238) writes that record at `af-pr`; US-19
(#237, FR-37) shows it on the dashboard. With E6 (ADR-0086, FR-58) a branch may be worked in Claude Code or
in the VS Code Copilot harness, and their records differ:

- Claude Code writes `~/.claude/projects/<encoded cwd>/<session>.jsonl` (and the session's
  `subagents/agent-*.jsonl`); every line has its time, working directory and `gitBranch`, and assistant
  lines the model and the usage of the API message, written once per content block (spec 468 research R1).
- For Copilot no harness session was available on the maintainer's machine; third parties describe
  `~/.copilot/session-state/<session>/events.jsonl` with per-call usage events and totals at shutdown, but
  not the branch, the timestamp field or subagent calls (spec 468 research R2).

Where does the measurement come from, how does one record cover both tools, and what does it say when a
tool's records lack a measure?

## Decision Drivers
- One record for both tools (FR-58): US-20 and US-19 must not change when a tool is added or its records
  change.
- Measured, never self-reported (FR-38); unknown is shown as unknown, never as zero.
- No content of a session leaves the machine's record store: prompts and answers may hold anything.
- No new dependency: core's scripts use the standard library.
- A format nobody has verified must not pass for verified.

## Considered Options
1. One adapter per agent tool behind a common interface of normalised events, a shared aggregation, and
   explicit gaps.
2. One parser of the Claude Code format; Copilot work reported as unknown until its format is verified.
3. Agent-side reporting: the agent writes its usage into the record at the end of each step.
4. Telemetry exports (OpenTelemetry) of each tool as the source.

## Decision Outcome
Chosen option: "1", because it gives both tools one record now and keeps every tool difference inside one
small module. Decided on 2026-12-10 in the feature grilling of #468 (T-68), answered by the coordinating
session as the maintainer's proxy; awaiting the maintainer's acceptance.

1. **Interface.** An adapter (`scripts/session_sources/`, spec 468 data-model.md) names its tool, says
   whether its record store exists on the machine, and returns the sessions of the repository as
   normalised events: time, kind (human, agent, subagent), the recorded branch, the working directory, the
   model, the usage of one API call (input, output, cache-read and cache-write tokens and requests) and the
   Spec Kit step invoked. Adapters are registered by name; a new tool is one new module.
2. **What an adapter reads.** Only those fields. A step is taken from the name of an invoked `speckit-*`
   skill or command; no prompt, answer, tool input or output is returned or stored. Claude Code: as above,
   each API message counted once. Copilot: the assumed format of spec 468 research R2, labelled as such in
   the code and the fixtures, until T-73 (#495) verifies it on a real session.
3. **Unknown, not zero.** A measure a tool's records do not hold is `null` with a gap `{tool, field,
   reason}`; a sum with an unknown part is unknown; a tool with no store is `unavailable`, one with no
   session attributed to the branch is `none`; a part with no session has every measure `null`. A record
   that cannot be read, or an event without a readable time, is named in a gap, never silently dropped.
4. **Attribution.** An event counts for the branch when its record names the branch, or, when it names
   none, when its working directory is a worktree checked out on the branch. Events of a session before its
   first event on the branch are unattributed. A session that records no branch, runs in the main worktree
   and has no event on the branch is unattributed when it overlaps the branch's life (from the fork point
   from its base), and not counted otherwise; one in a linked worktree of another branch belongs to that
   branch only.
5. **Time.** On the main thread, a gap up to 15 minutes that ends at a human prompt is waiting, any other
   such gap is active; a longer gap is away. Subagent work adds tokens (marked as a subagent's), not time;
   parallel sessions add their times.
6. **Output.** A versioned, tool-neutral branch summary (spec 468 data-model.md) printed by
   `python3 scripts/session_sources`; it writes no file. US-20's own ADR decides the record's format, path
   and when it is written, and builds it from this summary.

### Consequences
- Good: Claude Code and Copilot work land in one record with one shape; a third tool needs one adapter.
- Good: a missing measure is visible as a gap instead of a misleading zero.
- Good: no session text reaches the repository, the record or the dashboard.
- Bad: the Copilot adapter rests on an unverified format until T-73; its numbers may be
  wrong or missing until then (shown as gaps where fields are missing, not where they are misread).
- Bad: the record depends on the records of the machine that runs it: work done on another machine or in a
  worktree removed before the measurement is not found.
- Bad: the 15-minute away threshold and "active" are an approximation of effort, not a time sheet.

### Confirmation
- `scripts/tests/test_session_sources.py` on synthetic fixtures (`scripts/tests/fixtures/session_sources/`):
  the measures per tool, the gaps, the attribution, the time model, a third adapter, and a sentinel check
  that no fixture text reaches the output.
- T-73 (#495) checks the Copilot adapter against a real Copilot-harness session.
- Review axis `spec` of US-20 checks that its record is built from this summary.

## Pros and Cons of the Options

### 1. Adapters behind one interface
- Good: one record for both tools; the aggregation is written and tested once.
- Good: each tool's format changes touch one module.
- Bad: one more layer than a single parser.

### 2. Claude Code only, Copilot unknown
- Good: nothing rests on an unverified format.
- Bad: Copilot work is invisible in the metrics until someone writes the second parser, and US-20 is
  built on a Claude-shaped interface that may need rework.

### 3. Agent-side reporting
- Good: works for any tool that can follow an instruction.
- Bad: self-reported, which FR-38 forbids; an agent cannot see its own token usage reliably.

### 4. Telemetry exports
- Good: vendor-defined token counts.
- Bad: opt-in per machine and per tool (environment variables, settings); the export is absent for most
  sessions, and the formats differ again per tool.

## More Information
- Related: FR-38, FR-37, CR-007, FR-58, ADR-0086; roadmap T-68 (#468), T-73 (#495), US-20 (#238), US-19 (#237); spec 468.
- T-73 (#495, spec 495) verified the Copilot record format on 2026-12-11, on Copilot runtime 1.0.122 in VS Code
  1.150.0; the format point 2 calls assumed is now the verified one, `docs/tech.md` holds it, and the decision
  is unchanged.
