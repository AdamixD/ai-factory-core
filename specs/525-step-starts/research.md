# Research: Better starts for Spec Kit steps measured from commits, and invoked steps enforced

## R1 Where the record's rules live

- **Decision**: a new standard-library module `scripts/ci/record_rules.py` holds the record's schema name,
  the versions and their step lists, `problems()` (validation), the evidence of invoked steps and the
  unverified steps. `execution_record.py` imports and re-exports what it used to define (`SCHEMA`,
  `VERSION`, `STEPS`, `problems`), so `factory_dashboard.py` keeps working unchanged.
- **Rationale**: CI `Review record` runs `check_review_record.py` from a copy in `$RUNNER_TEMP` with
  `process_rules.py` beside it (`review.yml`); it cannot import `execution_record.py`, which imports the
  session sources. A module beside the check, copied by the workflow, keeps one definition.
- **Alternatives**: the rules in `process_rules.py` (no workflow change, but it is the branch and path rules
  module of ADR-0065, not a record schema); the check reimplementing the validation (two definitions);
  copying `execution_record.py` and `session_sources/` into the temporary directory (heavy, couples CI to the
  measurement).

## R2 Evidence of an invoked step

- **Decision**: a Spec Kit step is invoked when it is a key of the `steps` object of a tool whose `status`
  is `measured`. It is unverified when not invoked and some `measured` tool has `steps: null`. Otherwise it
  is not invoked. The same rule reads versions 1 and 2.
- **Rationale**: the tool objects are the summary's raw evidence (ADR-0095): each lists the earliest
  invocation per step over its sessions, both parts of a session included (clarify Q1). A tool with status
  `none` has no session on the branch; its steps (from sessions overlapping the branch's life without a
  branch) do not count – "a session that never touches the branch contributes nothing". The timeline's
  `source` is not the evidence: specify can take a session tool's time through the feature hook while not
  invoked.
- **Alternatives**: an `invoked` flag per step written by the writer (redundant with the evidence; one more
  field to keep consistent); reading `source` (wrong for the hook fallback).

## R3 Better starts from commits

- **Decision**: for specify, plan and tasks, the artefact commit is the first commit of the branch adding
  the file; for implement, the first commit at or after the tasks commit changing a path outside the spec
  directory (ADR-0096 point 2, unchanged). The step's start is the author time of the branch commit just
  before that commit (the first commit's own time when it is the first), then raised to the latest start of
  an earlier step in the timeline, then capped at the artefact commit's own time.
- **Rationale**: the commit before the artefact commit is where the previous piece of work ended; the clamp
  keeps the timeline in order and the cap keeps a start no later than the evidence of the step's end (SC-003).
- **Alternatives**: the session's first write of the artefact (grilling Q6 option B: the adapter would read
  tool input paths); the previous step's artefact commit (equal to the previous commit in most branches, but
  skips commits in between such as a clarify commit).

## R4 Specify's fallback start: the feature hook

- **Decision**: when no session shows `specify` but a measured tool's `steps` holds `ai-factory-feature`,
  specify starts at the earliest such invocation with `source: "hook"`; otherwise R3.
- **Rationale**: the hook is specify's first action (it creates the branch); the source keeps it apart from
  an invocation of specify itself (clarify: the hook does not count).

## R5 The review step

- **Decision**: the Claude Code adapter maps the skill `af-code-review` (a `Skill` call or the command
  `/af-code-review`) to the step `review`. The record's `review` step is the earliest such invocation over the
  measured tools when it is not before implement's start; else the author time of the commit named by the
  first `## Round 1 – … – \`<sha>\`` heading of the feature's `review.md` (`source: "review.md"`); else null
  with a gap.
- **Rationale**: the invocation is the exact start of the review; round 1's commit is the head the review
  started from. An invocation before implement (a review of a spec) does not mark the review of the change.
  Only the earliest invocation per step is kept in the tool objects, so a later one cannot be picked; the
  round fallback covers that case.
- **Alternatives**: the date of round 1 (a day, not a time); the review record's commit (marks the round's
  end).

## R6 Version 2

- **Decision**: `version: 2`; `steps` lists specify, clarify, plan, tasks, analyze, implement, review. Readers
  accept version 1 (six steps) and 2 (seven); any other version or step list is invalid ("no data").
  `summary_version` stays 1: the tool objects only gain a step name (`review`), which version 1 of the summary
  already allows (`steps` is an open map of step names).
- **Rationale**: the step list is checked exactly by version 1 readers, so a seventh step is a breaking change
  of the envelope (ADR-0096 point 1); writer and reader reach a product together, and core's readers accept
  both.

## R7 The gate in CI `Review record`

- **Decision**: in `check_dir`, after the round checks: `usage.json` at the head must exist and be valid
  (`record_rules.problems`); every Spec Kit step not invoked fails unless `review.md` has
  `## Spec Kit steps` with `- <step>: overridden: <reason>`; unverified steps print a GitHub warning
  annotation (`::warning title=Review record::…`) and do not fail. Malformed lines in the section, an
  unknown step, an empty reason or a duplicate fail. An override of an invoked step prints a note. The
  `## Spec Kit steps` heading ends the last round's body (`rounds()` already stops at `## `).
- **Rationale**: CI is where the merge is blocked; `review.md` at the head is what the check already reads; a
  commit changing only `review.md` keeps the round (ADR-0096 point 5).
- **Alternatives**: the gate in `check_spec_artifacts.py` (it does not read `review.md`); a line in the
  description (the full path's record is the spec directory).

## R8 What the writer prints

- **Decision**: after writing, `execution_record.py write` prints to stderr one line per step not invoked
  (`execution_record: step plan was not invoked (from commits); invoke /speckit-plan and write the record
  again, or record the maintainer's override in review.md (## Spec Kit steps)`) and one per unverified step;
  exit 0. `line` (lean path) prints nothing of the kind.
- **Rationale**: the record never holds the pull request back by itself (ADR-0096 point 4); `af-pr` reads the
  lines and stops (FR-006).

## R9 Products and breaking change

- **Decision**: `scripts/ci/record_rules.py` is a managed file (`stacks/common/stack.yaml`); `review.yml` (the
  managed workflow, ADR-0098) copies it in both jobs that copy `check_review_record.py`. The pull request is
  `feat!`: a product's full-path pull request now needs a valid execution record and invoked steps (or
  overrides). Spec directories merged before the sync are never checked again.
- **Rationale**: ADR-0074 – the gate changes what a product must do before it merges.
