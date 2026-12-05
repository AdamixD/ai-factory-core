# Implementation Plan: Router `af-factory`, `factory status` and bug triage

**Branch**: `feat/65-router-status-triage` | **Date**: 2026-12-01 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/065-router-status-triage/spec.md`

## Summary

A standard-library script `scripts/factory_status.py` prints the repository
state (profile, product stage, branch, feature artefacts, review, gates, optional
GitHub data) and computes the current step and next command by fixed rules. It
is copied into products as a managed file. Two org skills read it: `af-factory`
(classify the request, name the path and the next step, refuse closed gates) and
`af-triage` (reproduce a bug, defect or requirements change, hand over a defect
grounded input for `/speckit-specify`). FR-21, FR-22, ADR-0033 and ADR-0034 are
added as `proposed`; core's `AGENTS.md` starts sessions with the router.

## Technical Context

**Language/Version**: Python 3.11+ (standard library only) for the script; Markdown skills

**Primary Dependencies**: none new; optional GitHub CLI `gh` at run time (already used by the merge train and `af-pr`)

**Storage**: none; the script only reads the repository and never writes

**Testing**: `unittest` in `scripts/tests/test_factory_status.py` (temporary git repositories, a `gh` stub on `PATH`); skill evals by hand (`evals/evals.json`, results in `evals-results.md` here); CI `Init smoke` runs the command in a fresh product

**Target Platform**: macOS and Linux, GitHub Actions; Claude Code for the evals

**Project Type**: process tooling (script, skills, docs)

**Performance Goals**: under 2 s offline on core; GitHub calls have a 20 s timeout each

**Constraints**: deterministic output (sorted keys and lists, no timestamps, no absolute paths); tool-neutral skill text (ADR-0008); `SKILL.md` under 500 lines; only Agent Skills frontmatter fields; nothing pushed without the maintainer's yes

**Scale/Scope**: 1 script (~400 lines) with tests, 2 skills with 3 references and evals, 1 eval fixture, 2 ADRs, 2 FR rows, docs

## Constitution Check

| Principle | Status |
|---|---|
| I. Spec-driven, built with itself | Pass – full path; the router enforces the same path (ADR-0019) |
| II. Specs are history, `docs/` is living state | Pass – `docs/tech.md`, `docs/structure.md`, `docs/architecture.md`, `docs/GLOSSARY.md`, register, ADR index, `AGENTS.md` and the product template's `AGENTS.md` in this PR |
| III. Stable identifiers | Pass – FR-21, FR-22, ADR-0033, ADR-0034 are the next free IDs on `develop` (`73a6547`); ADR-0006 is not rewritten, ADR-0034 replaces one sentence and ADR-0006's "More Information" gains a pointer, as for ADR-0002 and ADR-0004 |
| IV. No fork of Spec Kit | Pass – nothing under `.specify/` or `speckit/` changes; the defect path uses the resolved spec template |
| V. One source, two agents | Pass – skills name commands tool-neutrally (`speckit-plan`); the script runs in any terminal |
| VI. Guardrails are checks | Pass – the router's gates are guidance in front of the CI checks that already enforce them (`Spec artefacts`, `Review record`, `Roadmap`, `Sources`); no MUST relies on the router alone |
| VII. Decisions are recorded | Pass – ADR-0033, ADR-0034 (proposed) |
| VIII. English, attributed, reviewable | Pass |

Re-checked after design: no change.

## Design

### Command

`python3 scripts/factory_status.py [--json] [--offline] [--root <dir>]`

- Without `--json`: a short text summary (stage, step, next, gates) for people.
- `--root` defaults to the current directory; the script changes into it and
  reads `scripts/ci/check_roadmap.py` and `scripts/ci/check_review_record.py`
  next to it as modules (both are managed into products), so the roadmap and
  review rules exist once; after review round 3 also `check_spec_artifacts.py`
  (`classify`, the lean rule), whose check behaviour does not change
  (`scripts/tests/test_check_spec_artifacts.sh` passes unchanged).
- Exit 0 whenever the state was read (gates are data, not errors); exit 2 for
  a directory that is not a git repository or has no `.factory/factory.yaml`.
- `--offline`: no `gh` call; GitHub reported as `{"available": false, "reason": "offline"}`.

### State document (schema 1)

The canonical description is `skills/af-factory/references/status.md` (shipped
with the skill to every repository; `docs/tech.md` links it). Top-level keys,
always present, printed with sorted keys and two-space indentation:

| Key | Content |
|---|---|
| `schema` | `1` |
| `profile` | `kind`, `product`, `ui`, `stacks` from `.factory/factory.yaml` (line-based read, no YAML library) |
| `stage` | `current`, `gate`, `done_when` from the roadmap's Stage, or `current: null` with `reason` (`core has no product stages`, `no docs/roadmap.md`) |
| `roadmap` | `present`, `errors` (from `check_roadmap.check`), `ready` (Now items `ready`: `id`, `issue`), `due` (`needs-clarification` items whose `decide-at` stage is at or before the current one) |
| `sources` | `registered` (rows in `docs/sources/README.md`), `incoming` (sorted paths under `docs/sources/incoming/`); `null` in core |
| `requirements` | `accepted` (FR rows `accepted`, `implemented` or `verified`), `proposed` |
| `branch` | `name`, `type`, `issue`, `base` (`develop`, `main` for `hotfix`), `head` (short SHA), `uncommitted` (count of `git status --porcelain` lines), `changed` and `path` (lean or full from the paths the branch's commits change, ADR-0019; added after review round 1); `name: null` when detached |
| `feature` | `directory` (the `specs/<issue, 3 digits>-*` directory that is not on the merge base with the base branch), `artefacts` (`spec`, `plan`, `tasks`, `review` booleans), `tasks` (`done`, `total` checkboxes), `review` (`round`, `covers_head`, `blocking` IDs of open P0/P1); `null` without a full-path branch |
| `step` | one of the steps below |
| `next` | ordered list of `{"run": "<skill or command>", "why": "<one sentence>"}` |
| `gates` | sorted list of `{"id", "blocks", "reason"}` |
| `github` | `available`, `reason`, `pull_request` (`number`, `state`, `checks`: `success` / `failure` / `pending` / `none`), `open_pull_requests`, `open_issues` |

### Steps (first matching rule wins)

| Rule | `step` | `next` |
|---|---|---|
| detached HEAD or a name outside `<type>/<issue>-<slug>`, not `develop`/`main` | `no-feature` | create a work branch for an issue (`speckit-specify` hook or the extension script) |
| on `develop` or `main` | `no-feature` | by profile, see below |
| type `spike` | `spike` | `af-adr` or `af-requirements` for the outcome; never merged |
| type `sync` | `sync` | `af-merge` when checks pass |
| base branch or merge base missing locally (after review rounds 8 and 9) | `no-base` | `git fetch origin <base>`, or `git fetch --unshallow origin <base>` without a merge base (round 10) |
| pull request merged (checked before the lean and full-path rows, review round 3) | `done` | `af-factory` on `develop` for the next item |
| every changed path under `docs/` (or a `docs/` branch without changes; ADR-0019, amended after review round 1) | `lean` | `af-pr` (lean description) |
| no feature directory | `specify` | `af-grilling` (feature), `speckit-specify` |
| `spec.md` only | `clarify-plan` | `speckit-clarify`, `speckit-plan` |
| no `tasks.md` | `tasks` | `speckit-tasks` |
| no task checked | `analyze-implement` | `speckit-analyze`, `speckit-implement` |
| a task open | `implement` | `speckit-implement` |
| no round covers HEAD, or open P0/P1 | `review` | `af-code-review` (after fixes for blocking findings) |
| no pull request (or GitHub unavailable) | `pr` | `af-pr` |
| pull request open, checks `failure`, `pending` or `none` | `ci` | fix the failing check / wait |
| pull request open, checks `success` | `merge` | `af-merge` |

On `develop`/`main` (`no-feature`), products: files in `incoming/` → `af-intake`;
no roadmap → no registered source: `af-intake`; no accepted FR: `af-grilling`
(product level) then `af-requirements`; otherwise `af-roadmap`. With a roadmap:
due clarifications → `af-grilling` (product level) for those items; a `ready`
item → `af-grilling` (feature) for the first one; none → `af-roadmap` (refresh or
pass the gate named in Stage). Core: `af-grilling` (feature) for an open issue.

A review round covers HEAD when its SHA is an ancestor of HEAD and every
non-merge commit after it that is not on the base changes only `review.md` (the
rule of `check_review_record.py`, applied to the working repository).

### Gates

| `id` | `blocks` | When |
|---|---|---|
| `incoming-sources` | `new-work` | a product has files in `docs/sources/incoming/` (hidden files excluded after review round 7) |
| `not-lean` | `pr` | a `docs/` branch whose commits change paths outside `docs/` and `specs/` without a new spec directory (added after review round 1, narrowed after round 6) |
| `spec-artefacts` | `pr` | the commits change a spec directory on the base or a file directly under `specs/` (added after review round 4) |
| `base-missing` | `pr` | neither `origin/<base>` nor `<base>` exists, or it has no merge base with HEAD: path, feature and review are `null` and the step is `no-base` (added after review rounds 7 to 9) |
| `roadmap-invalid` | `new-work` | `check_roadmap` reports errors |
| `clarification-due` | `specify` | a `needs-clarification` item's `decide-at` is reached |
| `not-in-roadmap` | `specify` | a product `feat/` branch whose issue no roadmap item names, or a product without `docs/roadmap.md` (after review round 10) |
| `review-missing` | `pr` | all tasks checked and no round covers HEAD |
| `review-blocking` | `pr` | the covering round has open P0/P1 findings |
| `checks-failing` | `merge` | the pull request's checks report `failure` |

Gates that need judgement (open grilling decisions, a feature that is really a
change request) stay in the skill.

### GitHub (optional)

`gh pr view <branch> --json number,state,statusCheckRollup` (after review round 7:
`gh pr list --head <branch> --state all --limit 1 --json number,state,statusCheckRollup`,
so no message is parsed), `gh pr list --state open --json number --limit 200`,
`gh issue list --state open --json number --limit 200`, each with a 20 s timeout.
The `af-roadmap` eval stub filters `pr list` by `--head` for the first call
(review round 7).
`gh` missing, not authenticated, or any call failing → `available: false` with the
first line of the error as `reason`; the rest of the state is unchanged. Check
summary: `failure` if any conclusion is `FAILURE`, `CANCELLED`, `TIMED_OUT`,
`ACTION_REQUIRED`, `STARTUP_FAILURE` or (status contexts) `ERROR`; `pending` if any run is not completed;
`success` if all are `SUCCESS`, `NEUTRAL` or `SKIPPED`; `none` if there are none.
"No pull request for the branch" is not an error (`pull_request: null`).

### Skills

- `skills/af-factory/SKILL.md` (org): run the command; classify the request with
  the table in `references/paths.md` (kinds of work → path → skills → branch,
  from the scenario's router v3 table, with bugs routed to `af-triage`); apply
  the script's gates and the judgement gates; answer in the user's language with
  the stage or step, the next skill or command and why, and each closed gate with
  its reason; offer to start the named skill; never do its work.
  `references/status.md`: the schema above.
- `skills/af-triage/SKILL.md` (org): ground (status, register, the FR rows the
  report touches); reproduce (a failing command or test, or a precise reading of
  the code with file and line; otherwise ask for steps, data, environment and
  stop); classify (violated FR → defect; no FR or a wrong FR → requirements
  change); decide `fix/` vs `hotfix/` (a defect the maintainer wants fixed on
  `main`); hand over. `references/defect-spec.md`: the grounded input template
  (reproduction → user scenario, violated FR → requirement, regression test →
  success criterion, cause, first task = failing regression test) and the
  change-request hand-over. Issue creation only on the maintainer's yes.

### Evals

- `skills/af-factory/evals/fixture.py --state <s> <dir>`: wraps the
  `af-roadmap` fixture (`p0b`, `p1`) and adds feature states: `p1-plan`
  (branch `feat/<n>-…` with `spec.md` and `plan.md`), `p1-review` (all tasks
  checked, no review round), `p1-incoming` (a file in `incoming/`).
  `evals.json`: six cases, Polish and English (next step at P1, step after plan,
  PR refused without review, intake first, bug routed to `af-triage` without a
  fix, no roadmap at P0b → `af-roadmap`). After review round 1: state `core` (a
  clone of core on `develop` with a `gh` stub of open issues) and two more cases
  (open issues in core, a feature outside the roadmap).
- `skills/af-triage/evals/evals.json`: three cases on the `af-roadmap` fixture
  state `p2` (whose prototype has known gaps): a share with two decimals where
  FR-03 requires three (defect, `fix/`, regression test first), `inciName` up
  to 100 characters that no FR fixes (requirements change), "it crashes
  sometimes" without steps (asks for information, no branch). After review
  round 1: a hotfix case on `p2` with `main` created in the bare origin
  (`state_setup`).

### Distribution and docs

- `stacks/common/stack.yaml` `managed:` gains `scripts/factory_status.py`.
- `.github/workflows/ci.yml` `Init smoke`: run the command in the `ui: none`
  product offline and assert schema 1, kind `product`, and that it exits 0.
- `stacks/common/template/AGENTS.md`: the router runs the command; bugs go
  through `af-triage`.
- `AGENTS.md`: "Start every session" with `af-factory`.
- `docs/requirements/requirements.md`: FR-21, FR-22 (`proposed`).
- `docs/adr/ADR-0033-…`, `docs/adr/ADR-0034-…`, index rows; ADR-0006 "More
  Information" gains a bullet pointing to ADR-0034.
- `docs/tech.md` (skills row, a section on the command), `docs/structure.md`
  (script, skills), `docs/architecture.md` and `docs/GLOSSARY.md` where they
  describe the process (router, triage, defect).
- `generator/tests/test_init.py` if it lists the managed files.

## Project Structure

### Documentation (this feature)

```text
specs/065-router-status-triage/
├── spec.md
├── plan.md
├── tasks.md
├── checklists/requirements.md
├── evals-results.md     # recorded eval runs
└── review.md            # af-code-review rounds
```

### Source Code (repository root)

```text
scripts/
├── factory_status.py              # new, managed into products
└── tests/test_factory_status.py   # new
skills/
├── af-factory/                    # new: SKILL.md, references/{paths,status}.md, evals/{evals.json,fixture.py}
└── af-triage/                     # new: SKILL.md, references/defect-spec.md, evals/evals.json
.claude/skills/af-factory/, af-triage/   # generated by factory sync
stacks/common/stack.yaml, stacks/common/template/AGENTS.md
.github/workflows/ci.yml
AGENTS.md
docs/ (requirements, adr, tech, structure, architecture, GLOSSARY)
```

**Structure Decision**: the script sits beside the managed CI checks in
`scripts/` (not in `scripts/ci/`: it is not a check and never fails on gates);
the skills follow the existing `skills/<name>/` layout.

## Decisions taken in planning (for the maintainer's approval)

1. **The schema lives in the router's reference.** `skills/af-factory/references/status.md`
   travels with the skill into every repository, where the router reads it;
   `docs/tech.md` summarises and links it; the dashboard (F2.4) reads the same file.
2. **Triage evals reuse the `af-roadmap` fixture** (state `p2`, whose prototype has
   one gap against FR-03 and one gap no FR covers) instead of a new fixture.
3. **ADR-0006 gets a pointer, not an edit of its decision.** Its "More
   Information" already lists later refinements (ADR-0002, ADR-0004); one bullet
   names ADR-0034.

## Complexity Tracking

None.
