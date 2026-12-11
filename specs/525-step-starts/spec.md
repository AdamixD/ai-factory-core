# Feature Specification: Better starts for Spec Kit steps measured from commits, and invoked steps enforced (#525)

**Feature Branch**: `feat/525-step-starts`

**Created**: 2026-12-10

**Status**: Draft

**Input**: Task #525, roadmap item T-82 of epic E7 (#379). A Spec Kit step measured from commits (ADR-0096
step rule 2) takes the commit that adds its artefact as the step's start, although that commit marks its end.
US-19's execution record (`specs/237-delivery-metrics/usage.json`) shows specify, plan, tasks and implement
from commits seconds apart (14:21:47, 14:24:02, 14:24:25, 14:24:34 local time), analyze unknown and only
clarify from the session, and implement absorbs the review rounds and the baseline rendering. The maintainer
(2026-12-10) requires that Spec Kit steps are really invoked as skills, not written by hand, so that the
metrics can be collected: a step done by hand must block the pull request unless the maintainer overrides it.

## Clarifications

### Session 2026-12-10 (feature grilling; the coordinator as the maintainer's proxy)

- Q: Does a step that was not invoked fail the check or only warn in the first release? → A: it fails: a
  Spec Kit step not invoked blocks the pull request unless the maintainer's override is recorded.
- Q: What counts as invoked? → A: only the step's own skill or command shown by some tool's session records
  (the record's tool objects list the step). A step timed from commits or not timed at all is not invoked;
  clarify and analyze are included. The feature hook (`speckit-ai-factory-feature`) does not count as
  specify.
- Q: What about steps the measurement cannot see? → A: a step is "unverified" – a warning, not a failure –
  only when it is not shown and an attributed, measured tool cannot show steps at all (its steps are
  unknown: Copilot today, until T-73 or later shows its invocations). When no tool is measured at all, the
  steps fail like steps done by hand.
- Q: Where does the gate run? → A: in CI `Review record` (`scripts/ci/check_review_record.py`, a managed
  file of every product), on the full path only: it requires a valid `specs/<feature>/usage.json` and checks
  its steps. `execution_record.py write` prints the steps not invoked, and `af-pr` stops on them at its
  execution-record step: the step is redone through its skill and the record written again, or the
  maintainer overrides it. The lean path has no Spec Kit steps and is not checked.
- Q: Where is the override recorded? → A: in `specs/<feature>/review.md`, a section `## Spec Kit steps`
  with one line per step, `- <step>: overridden: <the maintainer's words verbatim>`, given by the maintainer
  in the lead's session (ADR-0100) and quoted in their language (ADR-0037). A commit that changes only
  `review.md` keeps the review round (ADR-0096 point 5).
- Q: How does a step measured from commits get a better start? → A: from the commits: it starts at the
  author time of the branch's commit just before its artefact commit (where the previous step ended), but
  never before an earlier step's known start. Specify without its own invocation starts at the earliest
  feature-hook invocation a session shows, else at its `spec.md` commit. The card labels these starts
  "from commits, approximate" (and "feature hook, approximate").
- Q: How are the review rounds measured apart from implement? → A: the record gains a seventh step,
  `review`, after implement: the earliest `af-code-review` invocation the sessions show (the adapter
  recognises it), else the author time of the commit that review round 1 names. Implement then ends where
  review starts. The record moves to version 2; its readers accept versions 1 and 2. Baseline rendering is
  not measured apart: no record holds a signal of it; it is stated as a limit.
- Q: Which records does the decision need? → A: one ADR, ADR-0107 (proposed), refining ADR-0096 points 2
  and 3, and one requirement, FR-64 (proposed), for the enforcement. FR-38 stays accepted (T-73 is open).
- Q: Is it breaking for products (ADR-0074)? → A: yes: the gate changes what a product must do before its
  pull request merges. The pull request is `feat!` and says what a product does about it.

### Session 2026-12-10 (clarify; the coordinator as the maintainer's proxy)

- Q: Does a step count as invoked when its skill call happened in the session before the branch existed (the
  session's unattributed part)? → A: yes: any invocation in a session that has events on the branch counts,
  attributed or not; a session that never touches the branch contributes nothing.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A Spec Kit step done by hand blocks the pull request (Priority: P1)

The maintainer wants every full-path pull request to show that its Spec Kit steps (specify, clarify, plan,
tasks, analyze, implement) were invoked as skills or commands, so that the execution record measures each
step. When the record shows a step that was not invoked, the pull request cannot merge until the step is
redone through its skill, or the maintainer records an override with a reason.

**Why this priority**: it is the maintainer's explicit requirement and the reason the metrics exist; without
it the timeline stays a guess.

**Independent Test**: run the review-record check on a temporary repository whose spec directory holds an
execution record with one step timed from commits; it fails naming that step; add the override line to
`review.md` and it passes.

**Acceptance Scenarios**:

1. **Given** a full-path branch whose execution record lists all six Spec Kit steps among a measured tool's
   invocations, **When** CI `Review record` runs, **Then** the step gate passes.
2. **Given** a record whose plan step is timed from commits, **When** the check runs, **Then** it fails and
   names plan as not invoked, with the remedy (invoke `speckit-plan` and write the record again, or the
   maintainer's override in `review.md`).
3. **Given** the same record and a `review.md` with `## Spec Kit steps` and
   `- plan: overridden: <reason>`, **When** the check runs, **Then** it passes and prints the override.
4. **Given** an override line without a reason, or naming a step that is not a Spec Kit step, **When** the
   check runs, **Then** it fails naming the line.
5. **Given** a full-path branch without `usage.json`, or with an invalid one, **When** the check runs,
   **Then** it fails and says to run `af-pr`'s execution-record step.
6. **Given** a record whose only attributed, measured tool cannot show steps (its steps unknown), **When**
   the check runs, **Then** the steps it does not show are reported as unverified warnings and the check
   passes.
7. **Given** a record in which no tool is measured, **When** the check runs, **Then** every Spec Kit step
   fails as not invoked unless overridden.
8. **Given** US-19's record as a fixture, **When** the gate is evaluated on it, **Then** specify, plan,
   tasks, analyze and implement are not invoked and clarify is.
9. **Given** a lean-path pull request, **When** the check runs, **Then** no step gate applies.
10. **Given** `execution_record.py write` on a branch with steps not invoked, **When** it finishes, **Then**
    it has written the record, names the steps not invoked and the remedy, and exits 0.

---

### User Story 2 - Steps measured from commits start where the previous step ended (Priority: P2)

Someone reading the execution card of a pull request whose step was overridden sees durations that cover
the step's work, not the seconds between two artefact commits.

**Why this priority**: it repairs the timeline of overridden or older work; once steps are invoked, the
sessions give exact starts and this fallback is rare.

**Independent Test**: compute the timeline from US-19's commits and record; plan, tasks and implement start
at the commit before their artefact commit, and no start lies before an earlier step's start.

**Acceptance Scenarios**:

1. **Given** a branch with commits A (adds spec.md), B (changes spec.md), C (adds plan.md) and no session,
   **When** the record is written, **Then** plan starts at B's author time, from commits.
2. **Given** a commit-measured step whose previous commit is older than an earlier step's known start,
   **When** the record is written, **Then** the step starts at that earlier step's start.
3. **Given** a branch whose first commit adds spec.md and a session showing the feature hook but not
   `speckit-specify`, **When** the record is written, **Then** specify starts at the hook's invocation with
   the source "feature hook", and it still counts as not invoked.
4. **Given** a branch whose first commit adds spec.md and no session, **When** the record is written,
   **Then** specify starts at that commit.
5. **Given** a step invoked in a session, **When** the record is written, **Then** its start is the
   invocation, unchanged by these rules.
6. **Given** the execution card of a record with commit-measured starts, **When** it is shown, **Then** each
   such start is labelled "from commits, approximate".

---

### User Story 3 - Review rounds are measured apart from implement (Priority: P2)

Someone reading the execution card sees how long implementation took and how long the review rounds (and
their fixes) took, instead of one implement duration up to the merge.

**Why this priority**: review rounds are a large share of a pull request's time and the main signal of
review cost.

**Independent Test**: write a record on a branch with a `review.md` round; the record has a `review` step at
the round's commit time; the card shows implement ending where review starts.

**Acceptance Scenarios**:

1. **Given** a session that invoked `af-code-review`, **When** the record is written, **Then** the `review`
   step starts at the earliest such invocation at or after implement's start, with the tool as its source.
2. **Given** no session showing `af-code-review` and a `review.md` whose round 1 names commit X, **When**
   the record is written, **Then** the `review` step starts at X's author time, from the review record.
3. **Given** neither, **When** the record is written, **Then** the `review` step is unknown with a gap.
4. **Given** a version 2 record, **When** the dashboard reads it, **Then** the card lists seven steps and
   implement's duration ends at review's start; review runs to the merge, or to the measurement while the
   pull request is open.
5. **Given** a version 1 record (US-19 and earlier), **When** the dashboard reads it, **Then** it is shown as
   before, with six steps, and is not "no data".

---

### Edge Cases

- `speckit-specify` is invoked before its hook creates the branch: the invocation lies in the session's
  unattributed part and counts (FR-001).
- A step invoked twice, or invoked after its artefact was committed: the earliest invocation is its start;
  it counts as invoked.
- A record written by an older `execution_record.py` (version 1) in a pull request opened after this change:
  the gate reads its tool objects the same way; a new `af-pr` run rewrites it as version 2.
- The record's tools hold a step name that is not a Spec Kit step (`ai-factory-feature`, `review`): it never
  makes a Spec Kit step invoked.
- `review.md` has `## Spec Kit steps` but the step is invoked anyway: the override line is ignored, with a
  note.
- A step overridden twice: the check fails and names the duplicate line.
- The `## Spec Kit steps` section follows the last round: it does not change the round's findings or
  verdict parsing.
- A spec directory added before this change and already merged is never checked again (CI checks only the
  spec directory a pull request adds).
- A sync pull request from core into a product is skipped as today (ADR-0064).
- The record cannot be written (`execution_record.py` exits 2): the full path then has no valid record and
  the gate fails; the lean path is unaffected.
- A `review.md` round whose commit is not on the branch any more (rewritten history): the review step falls
  back to unknown with a gap rather than a wrong time.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The execution record MUST mark which Spec Kit steps were invoked only from the step names the
  tools' session records show (the record's tool objects); a step started from commits, from the feature
  hook or unknown is not invoked. An invocation counts in any session that has events on the branch, in its
  attributed or its unattributed part (before the branch existed); a session without events on the branch
  contributes nothing.
- **FR-002**: CI `Review record` MUST, on the full path, require `specs/<feature>/usage.json` that passes the
  record's own validation (versions 1 and 2), and fail when it is missing or invalid.
- **FR-003**: CI `Review record` MUST fail, on the full path, for every Spec Kit step (specify, clarify,
  plan, tasks, analyze, implement) that the record does not show as invoked, unless `review.md` holds an
  override line for that step with a non-empty reason in a `## Spec Kit steps` section.
- **FR-004**: The check MUST report a step as an unverified warning, not a failure, when it is not shown and
  an attributed, measured tool of the record cannot show steps; when no tool is measured, FR-003 applies.
- **FR-005**: The check MUST fail an override line that is malformed, has no reason, or names a step that is
  not a Spec Kit step, and report a duplicate override of the same step.
- **FR-006**: `execution_record.py write` MUST print, after writing the record, each Spec Kit step not
  invoked and each unverified step with the remedy, and still exit 0; `af-pr` MUST stop at its
  execution-record step while a step is not invoked and not overridden.
- **FR-007**: A step started from commits MUST start at the author time of the branch commit just before
  its artefact commit, never before the start of an earlier step that has one and never later than its
  artefact commit; a step whose artefact commit is the branch's first commit starts at that commit.
- **FR-008**: Specify without its own invocation MUST start at the earliest feature-hook invocation a session
  shows when there is one, with a source that says so, and otherwise follow FR-007.
- **FR-009**: The record MUST hold a seventh step, `review`, after implement: the earliest `af-code-review`
  invocation the sessions show at or after implement's start, else the author time of the commit that the
  first round of `review.md` names, else unknown with a gap.
- **FR-010**: The Claude Code session source MUST recognise an `af-code-review` skill call or command as the
  step `review`, keeping no other session content.
- **FR-011**: The record MUST be version 2; its validation and the dashboard MUST accept versions 1 (six
  steps) and 2 (seven steps) and show "no data" for any other.
- **FR-012**: The execution card MUST show the `review` step's row, and label starts from commits "from
  commits, approximate", starts from the feature hook "feature hook, approximate" and the review start
  from the review record "review record, approximate", in English and Polish.
- **FR-013**: The review-round counting, the card's Review table and the review metrics MUST stay unchanged.
- **FR-014**: The change MUST be recorded in ADR-0107 (proposed, refining ADR-0096) and FR-64 (proposed),
  in `docs/` where the execution record and the review gate are described, in `af-pr` and in the roadmap
  row T-82 (done, #525).
- **FR-015**: The pull request MUST be marked breaking (`feat!`) and say what a product does: invoke every
  Spec Kit step through its skill, run `af-pr`'s execution-record step, or record the maintainer's override.

### Key Entities

- **Execution record, version 2**: the envelope of ADR-0096 with seven steps (specify, clarify, plan, tasks,
  analyze, implement, review), each `{step, at, source}`; `source` is a tool, `commits`, `hook` or
  `review.md`, or null with `at`.
- **Invocation evidence**: the step names each tool object of the record lists (the earliest invocation per
  step); the only evidence of an invoked step.
- **Step override**: a line `- <step>: overridden: <reason>` in the `## Spec Kit steps` section of
  `review.md`.
- **Unverified step**: a Spec Kit step not shown while an attributed, measured tool cannot show steps.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: On US-19's record the gate reports exactly five steps not invoked (specify, plan, tasks,
  analyze, implement) and clarify invoked.
- **SC-002**: Every full-path pull request merged after this change has either all six Spec Kit steps shown
  as invoked or one override line with a reason per step that is not.
- **SC-003**: No step started from commits has a start later than its artefact commit or earlier than the
  start of a step before it.
- **SC-004**: On a record with review rounds, implement's shown duration ends where review's starts, and
  the two add up to the time from implement's start to the merge or measurement.
- **SC-005**: Every version 1 record in the repository still shows its steps on the card (none becomes
  "no data").

## Assumptions

- The session records of the machine that runs `af-pr` are the only invocation evidence (ADR-0095,
  ADR-0096); work done on another machine needs the override.
- Copilot's records show no Spec Kit invocation today (spec 468, assumed format); T-73 or a later item may
  change that, and its steps then become verifiable without a change here.
- An agent could still edit `usage.json` by hand; CI does not recompute it (ADR-0096 consequence, unchanged).
- Writer and reader of the record reach a product in the same sync, so a product never reads a version it
  does not know.
- Baseline rendering is not measured apart: no session or commit signal distinguishes it today.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #525 | issue body, 2026-12-10 | scope, the two open questions |
| T-82 | `docs/roadmap.md`, E7 (#379) | roadmap item, its order after US-51 |
| FR-38 | `docs/requirements/requirements.md` (accepted) | the execution record and its step timeline |
| FR-37 | `docs/requirements/requirements.md` (implemented) | the execution card that shows the steps |
| FR-48 | `docs/requirements/requirements.md` | the review record checked by CI `Review record` |
| FR-64 | allocated by the coordinator, 2026-12-10 | the new enforcement requirement |
| ADR-0096 | accepted | the record's envelope, step rule 2, point 3 (no CI check), point 5 (record-only commits) |
| ADR-0107 | allocated by the coordinator, 2026-12-10 | the new ADR refining ADR-0096 |
| ADR-0097 | accepted | the dashboard computes durations from the record |
| ADR-0106 | proposed | the record's additive fields stay version 1; the cost is unaffected |
| ADR-0095 | accepted | the session sources and the branch summary |
| ADR-0041 | accepted | rounds and which commits keep a round |
| ADR-0037 | accepted | overrides quoted verbatim in the maintainer's language |
| ADR-0074 | accepted | what is breaking for products |
| ADR-0100 | accepted | approvals and overrides only in the lead's session |
| `specs/237-delivery-metrics/usage.json` | head 47815cb | the fixture of the gate and of the timeline |
| Feature grilling | 2026-12-10, the coordinator as the maintainer's proxy | the decisions under Clarifications |
