# Feature Specification: The execution record at af-pr (#238)

**Feature Branch**: `feat/238-execution-record`

**Created**: 2026-12-10

**Status**: Draft

**Input**: User Story #238 (roadmap US-20, epic E7 #379, FR-38, CR-007): when a pull request is prepared, a
script writes the branch's execution record – the agent tool, the models, the tokens or requests, the active
and the waiting time and the start of each Spec Kit step – measured from the agent's local session records
through the measurement source of T-68 (#468, ADR-0095) and from the branch's commits, into
`specs/<feature>/usage.json` (lean path: a line of the description). The record is never written by the
agent, says unknown rather than zero, reports work before the branch existed as unattributed and does not
make a new review round necessary. US-19 (#237, FR-37) reads it for the dashboard's execution card.

## Clarifications

### Session 2026-12-10 (feature grilling with the coordinating session, which answers for the maintainer under the delegation of 2026-12-09)

- Q: What is the record's format? → A: An envelope of its own, `schema: "af-execution-record"`, `version: 1`,
  with the feature, the branch, the base, the measured head, the measurement time, the away threshold and the
  version of the T-68 branch summary it was built from; the summary's tool objects are copied unchanged, the
  summary's gaps are kept and the record adds its own. There are no totals across tools: tokens of different
  tools and models, and Copilot's requests, do not add up cleanly, and the reader sums what it shows. The
  version moves only on a breaking change of the envelope.
- Q: How is the step timeline built, and what is the commit fallback? → A: `steps` lists the Spec Kit steps
  in order (specify, clarify, plan, tasks, analyze, implement), each `{step, at, source}`. `at` is the
  earliest invocation any tool's sessions show (`source` names that tool). A step no session shows falls back
  to the branch's commits (`source: "commits"`, author dates, because a rebase rewrites committer dates):
  specify, plan and tasks start at the first commit that adds `spec.md`, `plan.md` and `tasks.md` of the
  feature; implement starts at the first commit, at or after the tasks commit, that changes a path outside the
  feature's spec directory (any such commit when there is no tasks commit). Clarify and analyze leave no file:
  without a session they are `at: null, source: null` with a gap.
- Q: Where and when is it written? → A: `specs/<feature>/usage.json`, the spec directory the branch adds, at
  `af-pr` after the review gate passes and before the checks. Running `af-pr` again (after a new round)
  rewrites it, so the record measures the branch up to the last preparation. A commit that changes only
  `review.md` and/or `usage.json` of the spec directory keeps the last round valid (CI `Review record` and the
  state's `covers_head`), and a `fixed in` commit that changes only those files fixes nothing.
- Q: Who writes and commits it? → A: A new script, `scripts/execution_record.py write`, builds and writes it;
  the agent never edits it (FR-38). `af-pr` commits it alone as `chore: #<issue> record the execution record`.
  The script refuses `develop`, `main` and a branch without a spec directory (exit 2), and never fails because
  nothing was measured: it then writes a record of tools `none` or `unavailable` with the commit fallback.
- Q: What does the lean path record? → A: `scripts/execution_record.py line` prints one description line,
  `Usage: …`, readable by a program (US-19); `af-pr` puts it under "How it was checked" on both paths (the
  file stays the full path's source of truth). CI does not require the line (FR-38 is a Should).
- Q: Does CI validate the record? → A: Not now. The script is its only producer; US-19 treats a missing record
  or one of an unknown schema or version as "no data". The script has a `check` command for tests and local
  use.
- Q: Does the record reach products? → A: Yes, now: `scripts/session_sources/` and
  `scripts/execution_record.py` become managed files of every product, because `af-pr`'s new step runs there.
  Only counts, models, step names and timestamps of the session records reach the file – no prompt, answer,
  session id or path outside the repository. The pull request says `Not breaking:`, since products only gain
  files and a step.
- Q: Which base gives the fork point? → A: The pull request's base, passed by `af-pr` as
  `--base origin/<base>` (`main` for a hotfix into `main`) and recorded in the record.
- Q: The roadmap row's After names T-21, the spike on formula-maker's contract. → A: Unrelated; the row drops
  it when it is set `done`. Whether US-19's row names T-21 for the same wrong reason is left to its hand-over.
- Q: The Jira key for the Sources? → A: `–`.
- Q: Is the decision recorded? → A: ADR-0096 (proposed) records the format, the path, when the record is
  written and committed, the commit fallback and the delivery to products, and cites ADR-0095 as its
  measurement source.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Record a feature branch at af-pr (Priority: P1)

The agent preparing a pull request on the full path runs one command after the review gate; the command
writes `specs/<feature>/usage.json` with what the session records and the commits show, and the agent
commits that file alone. The review round stays valid.

**Why this priority**: without the record, US-19's execution card has no step durations or agent usage, and
FR-38 is unmet.

**Independent Test**: a temporary repository with a feature branch whose commits add `spec.md`, `plan.md`,
`tasks.md` and code, with synthetic Claude Code records; `write` produces the expected record, and
`check_review_record.py` accepts a round followed by the record's commit.

**Acceptance Scenarios**:

1. **Given** a branch with a spec directory and Claude Code sessions on it, **When** `write` runs, **Then**
   `specs/<feature>/usage.json` holds the envelope, the tool objects of the branch summary unchanged, the step
   timeline and the gaps.
2. **Given** sessions that invoked `speckit-specify` and `speckit-plan` but no other step, **When** `write`
   runs, **Then** specify and plan come from the sessions, tasks and implement from the commits, and clarify
   and analyze are `null` with a gap each.
3. **Given** no record store of any tool on the machine, **When** `write` runs, **Then** it succeeds, every
   tool is `unavailable` and the steps that commits show still have their start.
4. **Given** a last review round at commit X and, after it, one commit that changes only `usage.json`,
   **When** CI `Review record` and the state check the branch, **Then** the round still covers the head.
5. **Given** `develop`, `main`, or a branch that adds no spec directory, **When** `write` runs, **Then** it
   exits 2 with a message and writes nothing.

---

### User Story 2 - Record a lean-path branch in its description (Priority: P2)

On the lean path there is no spec directory; the agent puts the `Usage:` line the command prints under "How
it was checked".

**Why this priority**: FR-38 asks for the lean path's line; lean pull requests are short and usually carry
little agent work.

**Independent Test**: `line` on a branch with synthetic records prints the expected line; with nothing
measured it prints the `unknown` form.

**Acceptance Scenarios**:

1. **Given** one measured tool, **When** `line` runs, **Then** it prints one line naming the tool, its models,
   its tokens and requests, its active and waiting time and its unattributed active time.
2. **Given** a measure that is `null`, **When** the line is printed, **Then** that measure reads `unknown`,
   never `0`.
3. **Given** no measured tool, **When** `line` runs, **Then** it prints `Usage: unknown (` followed by each
   tool and its status.

---

### User Story 3 - The record in every product (Priority: P2)

A product's agent runs the same `af-pr` step: the scripts arrive through product sync like the other managed
scripts.

**Why this priority**: `af-pr` is a product skill; a step whose script is missing would fail in every
product.

**Independent Test**: the init smoke of a new product finds `scripts/execution_record.py` and
`scripts/session_sources/` and runs `execution_record.py --help`.

**Acceptance Scenarios**:

1. **Given** a product created by `factory init`, **When** it is inspected, **Then** it holds the scripts as
   managed files, and product sync keeps them.

---

### Edge Cases

- A summary of another version than the record knows: the script stops (exit 2) instead of writing a record
  it cannot describe.
- The branch's commits were rebased: the commit fallback uses author dates, which a rebase keeps.
- A spec file added, deleted and added again: the first adding commit counts.
- A step that both the sessions and the commits show: the sessions win, because they show the invocation,
  which comes before the commit.
- Two tools show the same step: the earliest invocation wins and names its tool.
- `af-pr` runs twice: the second run rewrites the file; its commit again changes only the record.
- A branch that adds two spec directories: the script refuses (exit 2) and names them, as `af-pr`'s full path
  expects one feature per branch.
- A merge of the base after the record: the record keeps its `head`; the reader sees that it measured an
  earlier head.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The script MUST build the record from the branch summary of ADR-0095 for the branch and the
  pull request's base, and MUST NOT read session records itself.
- **FR-002**: The record MUST be the JSON object `{schema: "af-execution-record", version: 1, feature,
  branch, base, head, measured_at, away_minutes, summary_version, tools, steps, gaps}`; `tools` MUST be the
  summary's tool objects unchanged and `gaps` the summary's gaps followed by the record's own.
- **FR-003**: `steps` MUST list specify, clarify, plan, tasks, analyze and implement in that order, each with
  `at` (UTC, `Z`, or `null`) and `source` (a tool name, `commits` or `null`), by the rules of the
  Clarifications; each step without a start MUST add one gap.
- **FR-004**: `write` MUST write `specs/<feature>/usage.json` of the single spec directory the branch adds,
  formatted deterministically (sorted keys are not required; two-space indent, trailing newline), print the
  `Usage:` line, and exit 0 whenever the record was written; it MUST exit 2, writing nothing, on `develop`,
  `main`, a detached head, no or several spec directories, or a git error.
- **FR-005**: `line` MUST print the `Usage:` line without writing a file: per tool with status `measured`,
  `<tool> <models comma-joined> <tokens> tokens, <requests> requests, active <h>h<mm>m, waiting
  <h>h<mm>m, unattributed <h>h<mm>m`, the segments joined by `; `, tokens the sum of the attributed `all`
  tokens, any `null` printed `unknown`; with no measured tool `Usage: unknown (<tool> <status>, …)`.
- **FR-006**: `check` MUST report whether a file is a record of this schema and version with the fields of
  FR-002, exiting 1 when it is not.
- **FR-007**: CI `Review record` and the state's `covers_head` MUST treat a commit that changes only the spec
  directory's `review.md` and/or `usage.json` as a record commit, and a `fixed in` commit that changes only
  those files as fixing nothing.
- **FR-008**: `af-pr` MUST run `write` (full path) or `line` (lean path) with `--base origin/<base>` after
  the review gate, commit the record alone on the full path as `chore: #<issue> record the execution record`,
  and put the `Usage:` line under "How it was checked"; the step MUST NOT stop the pull request when nothing
  is measured.
- **FR-009**: The scripts MUST be managed files of every product (`stacks/common/stack.yaml`).
- **FR-010**: The record MUST hold only counts, model names, step names, timestamps, statuses, the reasons of
  gaps and the branch's names and SHA – no content of a session, no session id and no path outside the
  repository.

### Key Entities

- **Execution record**: one branch's measured usage and step timeline, the file `usage.json` of its spec
  directory.
- **Step start**: a Spec Kit step's start, with the source it was taken from.
- **Gap**: a measure a source could not give, with the reason.
- **Usage line**: the record's one-line form in a pull request description.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: On the synthetic fixture branch, the written record equals the expected record exactly.
- **SC-002**: On the same branch with no record store, the record has every tool `unavailable`, the four
  commit-backed steps from the commits and two gaps for clarify and analyze.
- **SC-003**: A review round followed only by a record commit passes CI `Review record`; one followed by a
  record commit that also changes another file fails it.
- **SC-004**: No record or line produced from the fixtures holds the fixtures' sentinel text or a session id.
- **SC-005**: A new product holds the scripts after `factory init`, and the init smoke passes.

## Assumptions

- The machine that runs `af-pr` is the one that did the work (ADR-0095's limit); work on another machine is
  missing, not zero, only where a tool's store is missing altogether.
- The record measures the branch up to the moment `af-pr` runs; review rounds after it are not in it until
  `af-pr` runs again.
- Out of scope: showing the record (US-19), a CI check of the record, cost in money, verifying the Copilot
  format (T-73).

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #238 (US-20) | issue body, 2026-12-10 | scope |
| #237 (US-19) | issue body, 2026-12-10 | the reader of the record |
| FR-38, FR-37, CR-007 | `docs/requirements/`, accepted | what the record holds, unknown-not-zero, unattributed work, no new review round |
| FR-48 | `docs/requirements/requirements.md`, implemented | the review record rules the record commit must keep |
| ADR-0095, spec 468 | proposed; `specs/468-measurement-source/data-model.md` | the measurement source and the branch summary v1 |
| ADR-0096 | proposed on this branch | the record's format, path, timing and delivery |
| ADR-0041, ADR-0071 | accepted | which commits keep a review round valid |
| ADR-0021, ADR-0022 | accepted | managed files reach products |
| roadmap US-20, T-68, T-73 | `docs/roadmap.md`, 2026-12-10 | order and dependencies |
