# Feature Specification: The Copilot session source verified on a real Copilot-harness session (#495)

**Feature Branch**: `feat/495-copilot-verified-source`

**Created**: 2026-12-11

**Status**: Draft

**Input**: Task #495, roadmap item T-73 of epic E6 (#459). The execution record (FR-38, ADR-0096) measures
agent work through one session-source adapter per tool (ADR-0095, spec 468). The Copilot adapter reads an
*assumed* record format (spec 468 research R2): no Copilot-harness session existed on the machine that built
it. T-64 found the layout of a real VS Code Copilot-harness record (`docs/runbooks/copilot-harness-test.md`,
"The Copilot session record") but not its usage, step and subagent markers. T-73 verifies the adapter on one
real session, from a metadata-only skeleton of it that the maintainer produces on Windows (every prompt,
answer, tool argument and output redacted; event types, field names, times, models and token counts kept;
AI Factory skill and agent names and tag names kept inside redacted strings), and corrects the adapter, its
synthetic fixture, its tests, `docs/tech.md` and the runbook to the verified format. Since T-82 (#525,
FR-64, ADR-0107) CI `Review record` fails a Spec Kit step that no measured tool shows as invoked, and a
Copilot session's steps are only warnings because its adapter reports them unknown; where the real records
mark invocations, the adapter measures them.

## Clarifications

### Session 2026-12-11 (feature grilling; the coordinator as the maintainer's proxy for E6)

- Q: A new ADR for the corrected format? → A: no; a factual line in ADR-0095's More Information (T-73
  verified the format, the Copilot version, `docs/tech.md` holds it), unless the real format forces a change
  to a decision point of ADR-0095 (for example reading `session-store.db` instead of `events.jsonl`); then a
  short refining ADR with an ID the coordinator allocates.
- Q: What is a Copilot step invocation? → A: a slash command in a user message (`/speckit-<step>`, and
  `/af-code-review` as `review`) or a skill the model invokes through the harness's own marker (a skill tool
  call or a skill event naming `speckit-*` or `af-code-review`); never a plain file read of a `SKILL.md`.
- Q: What if only one of the two paths is marked? → A: steps are measured only when both paths (slash and
  model-invoked) are marked in the records; otherwise the steps stay unknown (a warning in the gate) with a
  reason that names the real record's gap.
- Q: Subagent calls? → A: an event carrying the subagent marker (`agentId`, or inside a subagent's span) is
  the subagent's (it adds tokens, not time), and the subagent gap goes, only if the real usage events carry
  that marker; otherwise the gap stays with a reason grounded in the real records.
- Q: Which usage source? → A: per-call usage from `events.jsonl`; totals at shutdown only when no per-call
  event exists; `session-store.db` is not read unless `events.jsonl` holds no usage at all, and then the
  decision is grilled again.
- Q: What if the records cannot show whether the input tokens include the cache buckets? → A: the input
  tokens are unknown (null with a gap), not guessed.
- Q: Model ids? → A: kept verbatim; a mismatch with the price table (ADR-0106) becomes a follow-up Task for
  aliases, not a mapping in the adapter.
- Q: What do requests count? → A: API calls (one per usage event), not Copilot premium requests.
- Q: Which branch does a session's work count for? → A: the branch of its start context, else the branch of
  the worktree of its working directory; a branch switch inside one session in the main worktree counts for
  the start branch, documented as a limit – unless the records carry a per-event branch or a context-change
  event, which the adapter then follows.
- Q: The fixture? → A: rebuilt synthetic to the verified shape (SENTINEL strings; only field names, types
  and model names taken from the skeleton), keeping the robustness cases (untimed lines, unreadable lines,
  another repository, another branch); the "assumed format" labels go.
- Q: ADR-0107's consequence "while Copilot's records show no invocation, a Copilot session's steps only
  warn"? → A: if Copilot steps become measured, its text is updated through `af-adr` (status stays
  `proposed`), and the pull request says that a Copilot session's unseen steps then fail the gate like
  Claude Code's.
- Q: Is the skeleton tool committed? → A: no; the runbook's "The Copilot session record" section gets the
  verified facts, the versions and a one-line note on the metadata-only method.
- Q: Requirements? → A: no FR or NFR change; FR-38 and FR-64 already cover measured and unverified steps.

### Session 2026-12-11 (clarify; the coordinator as the maintainer's proxy for E6)

- Q: If the T-73 session shows no harness skill marker for the model-invoked path (the model read a
  `SKILL.md` with a file tool, or did not load the skill), is that path "not marked"? → A: yes; Copilot
  steps stay unknown (a gate warning) with a reason saying the T-73 session showed no skill marker; steps
  are not measured from slash commands alone, no rerun is asked for now, and the runbook notes that a later
  session showing a marker re-opens the question.

### Session 2026-12-11 (coordinator update, after the plan)

- Q: ADR-0107 was accepted on 2026-12-11 (pull request #589); how is Q11 done now? → A: ADR-0107's text is not
  changed; since Copilot steps are measured, a short proposed ADR-0108 (`refines: ADR-0107`, ID from the
  coordinator) records that Copilot steps are gated like Claude Code's.
- Q: The price-table aliases of Q7? → A: Task T-92 (#590), after the v0.4.0 release; this pull request says
  that Copilot costs show as unknown until T-92.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Copilot work on a branch is measured from the real records (Priority: P1)

A maintainer finishes a branch on which work was done in the VS Code Copilot harness. When the execution
record is written, Copilot is reported `measured` with its models and its tokens or requests, as the real
records hold them; every measure the real records do not hold is named with a reason grounded in those
records, never zero and never guessed.

**Why this priority**: it is the acceptance of #495; without it Copilot work in the record rests on a format
that may not exist.

**Independent Test**: run the session source on the synthetic fixture rebuilt to the verified shape and
compare the Copilot tool object with the expected models, tokens, requests, times and gaps.

**Acceptance Scenarios**:

1. **Given** a session record of the verified shape in a worktree of the repository on the branch, **When**
   the branch summary is computed, **Then** Copilot is `measured`, its models are the record's model ids
   verbatim, its tokens and requests are the sum of the per-call usage events (one request per event), and
   its active and waiting time come from the session's human and agent activity.
2. **Given** the same record, **When** the summary is printed, **Then** no prompt, answer, tool argument or
   output (no SENTINEL string of the fixture) appears in it.
3. **Given** a usage event whose counts do not show whether the input includes the cache buckets, **When**
   the summary is computed, **Then** the input tokens are `null` with a gap naming that reason.
4. **Given** a record with no per-call usage event but with totals at shutdown, **When** the summary is
   computed, **Then** the totals are used, and with neither the tokens and requests are `null` with a gap.

---

### User Story 2 - Spec Kit steps invoked in Copilot count for the gate (Priority: P2)

A maintainer runs the Spec Kit steps of a feature in the Copilot harness, by slash command or through a
skill the model invokes (a worker's step). When the record is written and CI `Review record` checks it, each
step invoked in Copilot counts as invoked, as it does for Claude Code, so a Copilot feature needs no override
and its steps are no longer only warnings.

**Why this priority**: since FR-64 a step that is not shown as invoked blocks the pull request; Copilot work
is either blocked or only warned about until its invocations are read.

**Independent Test**: run the session source on fixture sessions that invoke steps by both paths and check
the `steps` of the Copilot tool object.

**Acceptance Scenarios**:

1. **Given** the real records mark both slash commands and model-invoked skills, **When** a fixture session
   invokes `/speckit-plan` by slash and `speckit-tasks` through the model, **Then** Copilot's `steps` hold
   `plan` and `tasks` at the times of those invocations, and `af-code-review` gives `review`.
2. **Given** the same records, **When** a session only reads a `SKILL.md` file, **Then** no step is taken
   from it.
3. **Given** the real records mark only one of the two paths, **When** the summary is computed, **Then**
   Copilot's `steps` are `null` with a gap whose reason names which path the records do not mark, and the
   gate keeps warning.

---

### User Story 3 - Subagent work in Copilot is told apart (Priority: P3)

A maintainer delegates to a worker subagent in the Copilot harness. When the record is written, the
subagent's calls add to the subagent share of the tokens and add no time, as for Claude Code.

**Why this priority**: workers (ADR-0091) do much of the work; without the split the main share is
overstated, but the totals are right either way.

**Independent Test**: run the session source on a fixture session with a subagent and check the `subagent`
totals and the absence of the subagent gap.

**Acceptance Scenarios**:

1. **Given** the real usage events carry the subagent marker, **When** a fixture session holds a subagent's
   usage events, **Then** they count under `subagent`, add no active time, and no subagent gap is reported.
2. **Given** the real usage events do not carry the marker, **When** the summary is computed, **Then** the
   subagent share is `null` with a gap grounded in the real records, and all calls stay in `main`.

---

### User Story 4 - The verified format is documented (Priority: P3)

A maintainer or a later session reads which Copilot version the adapter was verified on, what the record
holds and what it lacks, and how to repeat the verification without moving session text off the machine.

**Why this priority**: the next Copilot update may change the format; the check must be repeatable.

**Independent Test**: read `docs/tech.md`, the runbook and ADR-0095's More Information.

**Acceptance Scenarios**:

1. **Given** the change is merged, **When** a reader opens `docs/tech.md`'s session-source section, **Then**
   it names the VS Code and Copilot versions checked and no longer calls the Copilot format assumed.
2. **Given** the runbook, **When** a reader opens "The Copilot session record", **Then** it lists the
   verified usage, step, subagent and branch markers and the one-line metadata-only method, and, where a
  marker was not seen, that a later session showing it re-opens the question.

### Edge Cases

- A record line without a readable time: skipped and counted, as today; a usage event without one makes the
  tokens and requests unknown with a reason.
- An unreadable line or file: skipped and reported, as today.
- A session of another repository or of another branch: not counted, or unattributed by the existing rules.
- A session that holds only a start event and no user message (an empty new chat): not counted.
- A subagent's usage event without a time: as any untimed usage event.
- A model id that the price table does not know: kept verbatim; the cost shows it as unpriced (ADR-0106).
- A skill name that is not a Spec Kit step or `af-code-review` (for example `af-factory`): no step.
- The feature hook `speckit-ai-factory-feature`: never a step (ADR-0107).
- The real session loaded a skill by reading its `SKILL.md`, with no harness skill marker: the model-invoked
  path counts as not marked, and steps stay unknown (FR-005).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The Copilot adapter MUST read the record format verified on a real VS Code Copilot-harness
  session: the record files, event types and field names the skeleton shows.
- **FR-002**: The adapter MUST take per-call usage from the session's event log, one request per usage
  event, with the record's model id verbatim; it MUST fall back to totals at shutdown only when no per-call
  usage event exists.
- **FR-003**: The adapter MUST report a token count as unknown with a reason when the records do not hold
  it or do not show its meaning (the input tokens' cache accounting included); never zero, never a guess.
- **FR-004**: When the real records mark both slash commands and model-invoked skills, the adapter MUST
  report each invoked `speckit-*` step (without the prefix) and `af-code-review` as `review` at its first
  time; it MUST NOT take a step from a file read, from another skill, or from the feature hook.
- **FR-005**: When the real records mark only one path or neither, the adapter MUST report steps as unknown
  with a reason naming the path the records do not mark; a model-invoked path the T-73 session did not show
  through a harness skill marker counts as not marked.
- **FR-006**: When the real usage events carry a subagent marker, the adapter MUST report those calls as a
  subagent's; otherwise it MUST report the subagent share unknown with a reason grounded in the real
  records.
- **FR-007**: The adapter MUST attribute a session's events to the branch the records give (per event when
  they hold one, else the session's start context), else to the branch of the worktree of its working
  directory.
- **FR-008**: The adapter MUST keep no text of a session: no prompt, answer, tool argument or output reaches
  its result.
- **FR-009**: The synthetic Copilot fixture MUST have the verified shape, hold only SENTINEL strings, and
  cover a measured session, steps by both paths (if measured), a subagent (if told apart), untimed and
  unreadable lines, another repository and another branch; no "assumed format" label remains.
- **FR-010**: `docs/tech.md` MUST name the VS Code and Copilot versions checked and describe the verified
  format; the runbook MUST record the verified markers and the metadata-only method; ADR-0095's More
  Information MUST note the verification.
- **FR-011**: If Copilot steps become measured, a proposed ADR refining ADR-0107 (ADR-0108, through `af-adr`)
  MUST record that Copilot steps are gated like Claude Code's; ADR-0107's text stays as accepted.

### Key Entities

- **Copilot session record**: one session's event log and workspace file under the Copilot home; events
  with a type, a time and data.
- **Usage event**: one API call's model and token counts.
- **Step invocation**: a slash command or a model-invoked skill naming a Spec Kit step or `af-code-review`.
- **Subagent marker**: what tells a subagent's events and calls apart from the lead's.
- **Metadata-only skeleton**: the redacted copy of the real record that is the evidence of this feature;
  it stays outside the repository.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: On the fixture of the verified shape, the Copilot tool object matches the expected models,
  tokens, requests, times, steps and gaps exactly.
- **SC-002**: 0 SENTINEL strings appear in any output of the session source or the execution record.
- **SC-003**: Every Copilot gap reason in the result names a fact of the real records; none says "assumed".
- **SC-004**: If the records mark both invocation paths, a Copilot-only feature whose six steps were invoked
  shows all six as invoked and passes the step gate with no override.
- **SC-005**: Every existing check of core passes unchanged, apart from tests that described the assumed
  format.

## Assumptions

- One real session of Copilot runtime 1.0.12x in VS Code 1.150 on Windows represents the format; the
  maintainer's later sessions use the same runtime line.
- The record layout found in T-64 (the event log and the workspace file per session) holds; T-73 checks the
  usage, step, subagent and branch markers.
- The skeleton's redaction keeps every field name, type, time, model and count, so no fact the adapter needs
  is lost; the kit v2 keeps factory skill and agent names inside redacted strings for the step and subagent
  markers.
- Copilot CLI outside VS Code, premium-request billing and price-table aliases are out of scope.
- No new requirement: FR-38 and FR-64 cover the behaviour.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #495 | issue body, 2026-12-11 | scope and acceptance |
| FR-38 | requirements register, accepted | measured, never self-reported; unknown, not zero |
| FR-64 | requirements register, proposed | invoked steps gate; unverified steps warn |
| ADR-0095 | accepted | one adapter per tool; the assumed Copilot format |
| ADR-0096 | accepted | the execution record |
| ADR-0107 | accepted 2026-12-11 (#589) | step evidence and the Copilot warning consequence |
| ADR-0108 | proposed | Copilot steps gated like Claude Code's (refines ADR-0107) |
| #590 | T-92, 2026-12-11 | the follow-up for Copilot model ids in the price table |
| ADR-0106 | proposed | the price table's model ids |
| ADR-0086 | accepted | the VS Code Copilot harness |
| T-64 | `docs/runbooks/copilot-harness-test.md`, "The Copilot session record" | the record layout and event types found on 2026-12-10 |
| spec 468 | research R2, data-model.md | the assumed format and the summary shape |
| spec 525 | spec.md | the step gate on the execution record |
| the T-73 skeleton | the maintainer's metadata-only skeleton, kept outside the repository | the verified format |
