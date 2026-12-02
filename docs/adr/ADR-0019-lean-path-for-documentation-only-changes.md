---
status: accepted
date: 2026-11-29
decision-date: 2026-11-29
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0019 Lean path for documentation-only changes, full Spec Kit path for everything else

## Context and Problem Statement
Constitution I says every change to core goes through Spec Kit. ADR-0006 only
announces a "lean" path and says that the branch type (`fix/`, `chore/`) tells
the router which path to take. Practice has already diverged from both
statements, and no rule covers it:
- every core pull request so far used `chore/`, including F1.8, which added a CI
  check, so the branch type does not separate behaviour from paperwork;
- pull request #20 (accepting ADR-0018) changed only `docs/adr/` and had no
  `specs/` directory;
- `specs/016-commit-message-check/` has `spec.md` and `tasks.md` but no
  `plan.md`;
- the first commit of #17 skipped plan and analyze, which was found and fixed
  only later (`90250f5`).

A spec describes behaviour (user stories, requirements, success criteria). For a
change without behaviour, such as an ADR status change, new requirement rows or a
fixed link, a spec, a plan and tasks would be written only to satisfy the
template.

Which changes may skip the Spec Kit artefacts, what record do they leave, and
what does the full path require?

## Decision Drivers
- `specs/` stays a real record of how changes were decided and built, without
  ceremonial specs
- a rule an agent or a person cannot bend: decidable from the diff and checked
  in CI (constitution VI)
- no escape hatch for behaviour changes
- the router (FR-04) proposes the path with the same rule CI enforces

## Considered Options
1. Narrow lean path decided by changed paths (only `docs/**`), enforced by a CI
   check; every other change takes the full path
2. Lean path decided by branch type (`docs/`, `chore/`)
3. Lean path decided by the maintainer per issue (label `lean`)
4. No exceptions: every change, including requirement gathering and ADR status
   changes, goes through the full Spec Kit path

## Decision Outcome
Chosen option: "1".

**Lean path.** A pull request may skip the Spec Kit artefacts only when every
path it changes is under `docs/`. This covers three situations:
1. decisions: a new ADR (`proposed`), a status change or a supersession,
   without an implementation;
2. requirements and the product description: adding, changing or deprecating
   FR/NFR rows, vision, glossary, domain model. When requirements are added or
   changed, grilling (ADR-0012, product or epic level) is mandatory;
3. documentation fixes: typos, links, wording, and `docs/` catching up with
   behaviour already on `develop`.

Never lean: anything that is executed or loaded by agents. This includes
`scripts/`, `.github/`, `skills/`, `agents/`, `speckit/`, `.specify/` (the
constitution too), `.factory/`, `.claude/`, `AGENTS.md` and `CLAUDE.md`.

A lean change still has an issue and a `docs/<issue>-<slug>` branch, created with
the core extension's script directly, since there is no `/speckit-specify` to run
its hook. Its pull request description is the record. It has these sections:
- what and why;
- the cited IDs (FR, NFR, ADR);
- the grilling questions and answers, if there was grilling;
- how the change was checked.

A pull request template provides the sections.

**Full path.** Every other change runs every step: `/speckit-specify`,
`/speckit-clarify`, `/speckit-plan`, `/speckit-tasks`, `/speckit-analyze`,
`/speckit-implement`. The new `specs/<issue>-<slug>/` directory must contain
`spec.md`, `plan.md` and `tasks.md`. Clarify runs every time, but questions
already answered in grilling (recorded in the spec's Clarifications) are not
asked again. Clarify and analyze leave no file of their own, so review checks
that they ran.

**Enforcement.** The new CI check `Spec artefacts` decides as follows. If a
pull request into `develop` changes a path outside `docs/` and `specs/`, it must
add exactly one new `specs/` directory with `spec.md`, `plan.md` and `tasks.md`;
otherwise the check fails. The check does not apply to release pull requests
(`develop → main`) or sync pull requests (`sync/core-<version>`). The check is
built through the full path, together with:
- a requirement row;
- a MINOR amendment of constitution I that names the lean exception;
- the same rule in the router (FR-04).

### Consequences
- Good: no empty specs; `specs/` contains only changes with behaviour.
- Good: the boundary is mechanical, so "it is only a chore" cannot carry a
  behaviour change; the branch type no longer decides anything (refines
  ADR-0006).
- Good: requirement work stays cheap, but grilling keeps its value. The
  requirements still meet the full path when they are implemented: the spec
  cites their IDs and analyze checks them.
- Bad: a one-line fix in a script takes the full path. This is accepted: in core,
  scripts and skills are the product.
- Bad: constitution I and the process rule in `AGENTS.md` must change. The
  constitution amendment has to be sequenced with other open amendments (F1.5
  amends VI). The `AGENTS.md` rule changes when `AGENTS.md` becomes generated
  (F1.5), or in the check's pull request if that lands first.
- Neutral: existing history is not rewritten (`specs/016-*` without `plan.md`,
  PR #20 without `specs/`); the check applies to new pull requests only.

### Confirmation
- Tests of the `Spec artefacts` check cover:
  - a `docs/`-only diff without `specs/` passes;
  - a script change without `specs/` fails;
  - a new `specs/` directory missing `plan.md` fails;
  - release and sync pull requests are skipped.
- Pilot: no lean pull request changes behaviour, and no full-path spec is
  written for a change without behaviour.

## Pros and Cons of the Options

### 1. Narrow lean by changed paths, CI check
- Good: decidable from the diff; the router and CI use one rule.
- Good: covers the real cases (ADR status, requirement rows, doc fixes).
- Bad: one more CI check; a small script fix is not lean.

### 2. Lean by branch type
- Good: simple; announced in ADR-0006.
- Bad: `chore/` already carries behaviour changes in core (F1.8), so lean would
  cover CI checks and scripts.

### 3. Maintainer label per issue
- Good: flexible.
- Bad: not checkable; relies on judgement under time pressure.

### 4. No exceptions
- Good: one rule; uniform history.
- Bad: ceremonial specs for changes without behaviour (a plan to "change the
  status"), which teaches filling templates mechanically.
- Bad: requirement gathering happens before specify (ADR-0012, product level).
  Running specify on "add FR rows" duplicates the register in a spec.
- Bad: PR #20 would already be a violation.

## More Information
- Refines ADR-0006 (branch type no longer selects the path) and ADR-0012
  (clarify runs on every full-path feature).
- Related: constitution I and VI; FR-04 (router), FR-05 (grilling); NFR-07
  (pull request titles); roadmap F1.4.
- Decided in a grilling session with the maintainer and accepted on 2026-11-29.
- Note 2026-12-02 (issue #96, maintainer's decision): until product sync (F2.3)
  exists, no check skips a `sync/` head – `Spec artefacts`, `Review record` and
  `Catalogue` check it like any other branch, and the branch script no longer
  creates `sync/` branches, because the name alone switched the full path off.
  F2.3 brings the exception back only for a diff limited to managed files.
  The skip of release pull requests (`develop → main`) is unchanged.
