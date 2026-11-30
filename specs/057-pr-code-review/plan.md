# Implementation Plan: Pull request and code review skills with the `af-reviewer` agent

**Branch**: `feat/57-pr-code-review` | **Date**: 2026-11-30 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/057-pr-code-review/spec.md`

## Summary

Two org skills and the first real agent source: `af-code-review` selects review
axes from the changed files, runs `af-reviewer` once per axis and appends a round
to `specs/<feature>/review.md`; `af-pr` drafts and, on a yes, opens the pull
request after a clean review. A deterministic check `Review record` enforces the
record in CI; the merge train writes the pull request description into the
squash commit body. File class `data` joins the common layer, and `factory sync`
publishes the profile's resolved file classes so the skill can select axes in any
repository. FR-19 and ADR-0030 are added as `proposed`.

## Technical Context

**Language/Version**: Markdown skills and agent; Python 3.11+ (checks, generator); Bash (merge train)

**Primary Dependencies**: none new (standard library for checks; PyYAML 6.0.4 and skills-ref 0.1.1 for the generator, as before)

**Storage**: files in the repository

**Testing**: `unittest` in `scripts/tests/` and `generator/tests/`; skill evals by hand (`evals/evals.json`, results in this spec directory)

**Target Platform**: macOS and Linux, GitHub Actions; Claude Code v2.1.332 for the agent load test

**Project Type**: process tooling (skills, agent, CI checks, generator)

**Performance Goals**: N/A

**Constraints**: skills written tool-neutrally (ADR-0008); agent frontmatter only the ADR-0029 fields; checks deterministic, standard library only; nothing pushed without the maintainer's yes

**Scale/Scope**: 2 skills with 4 + 1 references, 1 agent, 1 new CI check, 1 helper for the squash body, generator change (class `data`, `.factory/file-classes.json`), docs

## Constitution Check

| Principle | Status |
|---|---|
| I. Spec-driven, built with itself | Pass – full path; this pull request is the first one reviewed with `af-code-review` and checked by `Review record` |
| II. Specs are history, `docs/` is living state | Pass – `docs/tech.md`, `docs/structure.md`, `AGENTS.md`, requirements, ADR index, common template `AGENTS.md` in this PR |
| III. Stable identifiers | Pass – FR-19 and ADR-0030 are the next free IDs on `develop` (`427ebdf`) |
| IV. No fork of Spec Kit | Pass – nothing under `.specify/` changes |
| V. One source, two agents | Pass – neutral skill text; agent fields from ADR-0029; the sequential fallback covers tools without subagents |
| VI. Guardrails are checks | Pass – the review gate is enforced by `Review record`; the AI review itself stays advisory beside CI (ADR-0010 L4) |
| VII. Decisions are recorded | Pass – ADR-0030 (proposed) |
| VIII. English, attributed, reviewable | Pass |

Re-checked after design: no change.

## Decisions taken in planning (for the maintainer's approval)

1. **Products get `Review record` now.** The clarification said products get the
   check when their CI takes over `Spec artefacts`; the common CI
   (`stacks/common/managed/ci.yml`) already runs `Spec artefacts`, so the new
   script is added to the common `managed:` list and the common CI gets the job.
2. **Resolved file classes are published by sync.** Products do not contain
   `stacks/`, so a skill cannot read `stack.yaml` there. `factory sync` writes
   `.factory/file-classes.json` – the profile's resolved globs per class (with
   stack directory prefixes) – into every repository it syncs, and owns it like
   the other generated files (`--check`, CI `Generated files`). Core (`kind: core`,
   no stacks) gets empty classes, so its reviews run `spec` and `standards` only.

## Design

### 1. `skills/af-code-review/` (new, `org`)

`SKILL.md` (short; tool-neutral wording):
1. **Range.** Base = the pull request's base, else `develop` (`main` for
   `hotfix/`); range `$(git merge-base origin/<base> HEAD)..HEAD`. No commits →
   report "nothing to review" and stop.
2. **Path and inputs.** Full path = the branch adds `specs/<feature>/`; inputs
   for the reviewer: the range, `spec.md`, `plan.md`, `tasks.md`. Lean path: the
   range and the draft description. Nothing else (independence, FR-003).
3. **Axes.** Always `spec`, `standards`. Read `.factory/file-classes.json`;
   `contract` when a changed path matches a `contract` glob, `data` when it
   matches a `data` glob. `ui: web` in `.factory/factory.yaml` and a changed path
   matching a `source` glob under the UI stack's directory → report line
   "UI review: not run (no UI reviewer installed)".
4. **Run.** If subagents are available, start `af-reviewer` once per axis, in
   parallel, with: axis name, range, input files, the checklist path
   `references/axis-<axis>.md`. Otherwise review each axis yourself, reading only
   the same inputs and checklist.
5. **Merge** findings, drop duplicates, assign IDs `R<round>-<n>`, verdict:
   `blocked` (any open P0/P1), `pass with remarks`, `pass`.
6. **Record.** Full path: append a round to `specs/<feature>/review.md`
   (format in `references/review-record.md`) and commit it alone
   (`chore: #<issue> record review round <n>`, NFR-07); lean
   path: return the summary for the pull request description.
7. **Fix loop.** Fixes are new commits; then a new round. A finding the
   maintainer rejects is `overridden: <reason>` – only on the maintainer's words.

Severity table and the finding format live in `SKILL.md` (both the agent and the
fallback need them).

References (loaded per axis):
- `axis-spec.md` – tasks done and nothing beyond them; each acceptance scenario
  has a test or a recorded manual check; cited FR/NFR/ADR exist and are not
  deprecated / superseded (read the register and ADR frontmatter); `docs/`
  updated for changed behaviour (principle II); clarifications honoured; lean:
  the description's IDs and decisions match the diff.
- `axis-standards.md` – `AGENTS.md` rules, constitution, every
  `.claude/rules/af-*` whose `paths` match a changed file (read the changed file
  first so path rules load, ADR-0017) and always-on rules; tests meaningful
  (fail without the change, no tautologies); secrets; generated or installed
  files not edited by hand; English. Do not repeat CI checks.
- `axis-contract.md` – breaking changes in `contracts/openapi.yaml` (removed
  operation, field, enum value; narrowed type; new required input) need a major
  version or an ADR; drafts under `specs/*/contracts/` mirrored in the canon
  (NFR-09); `info.version` bumped; consumers named.
- `axis-data.md` – entities and attributes trace to `docs/domain-model.md`,
  `docs/GLOSSARY.md` and FRs; keys, cardinality, nullability, naming; PII
  marked; schema changes backward-compatible or migrated (stack rules add the
  stack's specifics).
- `review-record.md` – the record format below.

**Record format** (`specs/<feature>/review.md`, parsed by the check):

```markdown
# Review record: <feature>

## Round 1 – 2026-11-30 – `abc1234`

Axes: spec, standards, contract
UI review: not run (no UI reviewer installed)

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | docs/tech.md:12 | II | … | fixed in `def5678` |
| R1-2 | P2 | standards | scripts/x.py:3 | GR-GIT-001 | … | open |

Verdict: pass with remarks
```

A round without findings has the line `No findings.` instead of the table.
Status: `open`, `fixed in <sha>`, `overridden: <reason>`.

`evals/evals.json` + `evals/fixture.py` (builds on
`skills/af-roadmap/evals/fixture/fixture.py`): states `defects` (a feature branch
with spec, plan, tasks and four seeded defects: a cited FR that does not exist, a
behaviour change without `docs/`, an operation removed from
`contracts/openapi.yaml`, `docs/data-model.md` contradicting
`docs/domain-model.md`), `clean` (a correct small feature), `lean` (docs-only
branch). Cases: EN defects, PL defects, EN clean, PL lean, independence (the
prompt carries an author's rationale that excuses a defect; the defect is still
reported).

### 2. `skills/af-pr/` (new, `org`)

Steps: path (lean = only `docs/` changed); title `<type>: #<issue> <description>`
from the branch name; description from `.github/pull_request_template.md` (full:
`Spec:` line, short sections, review line; lean: every section, review summary),
drafted before the review so a lean review checks it against the diff (changed in
implementation after review round 5); review gate (the last round in `review.md`
names HEAD or only `review.md` changed after it; otherwise run `af-code-review`;
open P0/P1 → stop, list them, continue only on the maintainer's explicit override,
recorded in the round as `overridden: <reason>`); run
`check_commits.py --title … --range origin/<base>..HEAD` and
`check_spec_artifacts.py`; show the draft; on an explicit yes push the branch and
`gh pr create --base <base> --title … --body-file …` (never `--draft`); report the
URL and name `af-merge`. Evals (with the same fixture): EN full path asks and
stops without a yes, PL lean draft, EN open P1 blocks, EN missing review runs it
first.

### 3. `agents/af-reviewer.md` (new, `org`)

```yaml
---
name: af-reviewer
description: "Review one axis of a change (spec, standards, contract or data) in a fresh context and return findings. Started by af-code-review once per axis; read-only."
tools: Read, Grep, Glob, Bash
skills:
  - af-code-review
---
```

Body: you review exactly the axis named in the task; read only the inputs listed
there and the axis checklist; you never see and do not ask for the author's
reasoning; never edit, create or delete files, never commit, push or change git
state (Bash only for `git diff`, `git log`, `git show` and read-only checks); do
not start the orchestration steps of `af-code-review`; return a table of
findings in the record format (no IDs; the orchestrator numbers them) or
`No findings.`

### 4. Generator

- `generator/factory/policies.py`: `FILE_CLASSES = ("source", "contract", "data")`.
- `generator/factory/targets/claude.py`: also renders `.factory/file-classes.json`
  (`{"schema": 1, "classes": {<class>: [globs]}}`, sorted keys, trailing newline);
  `existing()` includes it. (Neutral content; when F2.5 adds Copilot it moves to a
  shared step.)
- Tests in `generator/tests/`: the file for core (empty classes), for a product
  with `react` (prefixed globs and common classes), `--check` drift, class `data`
  accepted in `stack.yaml` and `applies-to`.

### 5. Common layer

- `stacks/common/stack.yaml`: `data: ["docs/data-model.md", "docs/domain-model.md"]`;
  `managed:` adds `scripts/ci/check_review_record.py` and `scripts/squash_body.py`.
- `stacks/common/managed/ci.yml`: job `Review record`.
- `stacks/common/template/AGENTS.md`: review before a pull request (`af-code-review`,
  `af-pr`).

### 6. `scripts/ci/check_review_record.py` (new)

Same skip rules and new-directory detection as `check_spec_artifacts.py`
(target `develop`, `sync/` heads skipped, no new spec directory → pass). For each
new spec directory: `review.md` exists at head; parse rounds (`## Round <n> – <date>
– \`<sha>\``); last round's SHA resolves and is an ancestor of head; every
non-merge commit in `<sha>..head` changes only that `review.md`; last round's
findings: no P0/P1 with status `open`, every `overridden:` has a reason, every
status is one of the three forms. Messages prefixed `Review record:`; exit 0/1/2.
Tests: `scripts/tests/test_check_review_record.py` (temporary git repositories):
lean pass, missing record, open P1, override without reason, code commit after the
round, only `review.md` and merge commits after the round pass, unknown SHA.

### 7. Squash body

`scripts/squash_body.py`: reads a description on stdin, removes complete HTML
comments, collapses runs of blank lines, strips; prints it. `scripts/merge-pr.sh`
(squash only): `gh pr view --json body --jq .body | python3 scripts/squash_body.py`
into a temporary file, passed as `--body-file` to `gh pr merge`; release merges
unchanged. Tests: `scripts/tests/test_squash_body.py`.

### 8. Docs and registers

- `docs/requirements/requirements.md`: FR-19 (proposed), EARS: WHEN a pull
  request adds a spec directory THE SYSTEM SHALL require a review record whose
  last round covers the head and has no open P0 or P1 finding.
- `docs/adr/ADR-0030-review-axes-with-a-generic-reviewer-and-a-review-record.md` +
  index row (proposed).
- `docs/tech.md`: section "Code review and pull requests (FR-19, ADR-0030)";
  generator bullets (class `data`, `.factory/file-classes.json`); merge train
  squash body; check list.
- `docs/structure.md`: `agents/` (now `af-reviewer`), skills list, `.factory/file-classes.json`,
  new scripts, CI job list, `specs/<feature>/review.md`.
- `AGENTS.md`: review before a pull request; checks list adds
  `check_review_record.py` and the new tests.
- `docs/GLOSSARY.md`: review axis, review round, review record.

### 9. Verification

Every check in `AGENTS.md`; Init smoke (the product has `af-reviewer`, both skills,
`.factory/file-classes.json` with `data`); template smoke; the agent loads in
Claude Code (`claude -p` in the worktree asks the agent to run; transcript shows
the subagent); evals run by hand → `evals-results.md`; `af-code-review` on this
branch → `review.md`; `Review record` green on the pull request.

## Project Structure

### Documentation (this feature)

```text
specs/057-pr-code-review/
├── spec.md
├── plan.md
├── tasks.md
├── checklists/requirements.md
├── review.md            # review record of this feature (dogfooding)
└── evals-results.md     # hand-run eval results
```

### Source Code (repository root)

```text
agents/af-reviewer.md
skills/af-code-review/{SKILL.md,references/,evals/}
skills/af-pr/{SKILL.md,evals/}
generator/factory/{policies.py,targets/claude.py}, generator/tests/
scripts/ci/check_review_record.py, scripts/squash_body.py, scripts/merge-pr.sh
scripts/tests/{test_check_review_record.py,test_squash_body.py}
stacks/common/{stack.yaml,managed/ci.yml,template/AGENTS.md}
.github/workflows/ci.yml
.claude/{agents,skills}/af-* and .factory/file-classes.json (generated)
docs/…, AGENTS.md
```

**Structure Decision**: existing layout; one new top-level source file
(`agents/af-reviewer.md`) in the directory ADR-0029 defined.

## Complexity Tracking

None.
