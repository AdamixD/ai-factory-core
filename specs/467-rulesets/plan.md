# Implementation Plan: GitHub rulesets on `main` and `develop`

**Branch**: `feat/467-rulesets` | **Date**: 2026-12-10 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/467-rulesets/spec.md`

## Summary

A new script `scripts/setup_rulesets.py` (managed into products) builds the two rulesets of ADR-0089 – one per
protected branch – from the repository's workflows and creates or updates them through the administrator's `gh`,
idempotently, with `--dry-run` (read only) and `--disable` (the emergency). It derives the required checks from
the jobs of `pull_request` workflows (research R2), refuses path filters and names it cannot know, and exits 0 on
a plan without rulesets. The product template's bootstrap runbook gets the step inside step 6 and the emergency
step; core's merge-train runbook gets a `Rulesets` section (apply, re-run, emergency) that the setup list's
`rulesets` step now links to; the step leaves `PENDING` in `scripts/factory_status.py`. Tests run on recorded API
answers only; CI runs them through `uv` with PyYAML.

## Technical Context

**Language/Version**: Python 3.12 (as core's other scripts), Bash for nothing new.

**Primary Dependencies**: PyYAML 6.0.4 (pinned, through `uv run --no-project --with pyyaml==6.0.4`; clarified),
`gh` (the administrator's signed-in CLI: `gh api`); standard library otherwise.

**Storage**: N/A (reads `.github/workflows/*.yml`; writes only to GitHub through `gh api`).

**Testing**: `unittest` in `scripts/tests/test_setup_rulesets.py` with an injected `gh` runner that replays
recorded answers; skipped without PyYAML, run by a new CI step through `uv` (job `Generated files`, beside
`MUST coverage`); the existing `scripts/tests/test_factory_status.py` for the setup list change.

**Target Platform**: macOS and Linux administrator machines; products through the managed copy.

**Project Type**: CLI tool of a developer process.

**Performance Goals**: one list call, at most two create/update calls (one per branch), no call per check.

**Constraints**: never touches a token (FR-010); `--dry-run` only reads; refuses before any write when the
workflows are unfit (FR-005); deterministic request bodies (sorted check names) so a re-run compares equal.

**Scale/Scope**: two rulesets; core today derives 25 required checks on `develop` and on `main` (research R2).

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Check | Result |
|---|---|---|
| I Spec-driven | full path: spec, plan, tasks in `specs/467-rulesets/` | pass |
| II `docs/` living state | `docs/tech.md` (branch protection layers, the script, the setup list line), `docs/structure.md` (the script), `docs/runbooks/merge-train.md`, template `bootstrap.md`, roadmap T-67 in this change | pass (tasks) |
| III Stable IDs | cites ADR-0089, ADR-0088, ADR-0002, ADR-0042, ADR-0061, ADR-0066, NFR-03, NFR-04; no new ID | pass |
| IV No fork of Spec Kit | nothing under `.specify/` changes | pass |
| V One source, two agents | no skill, policy or agent file changes; `skills/af-setup/` untouched (Bug #568) | pass |
| VI Guardrails are checks | no policy change; GR-GIT-004 gains a server-side layer, its existing checks stay | pass |
| VII Decisions recorded | ADR-0089 (accepted) covers the decision; no status change | pass |
| VIII English, attributed | all artefacts in English | pass |

Post-design re-check: unchanged. One new managed file (`scripts/setup_rulesets.py`) is added to the common layer;
no existing managed path changes, so it is not breaking (ADR-0074, S2 is about a path that goes).

## Project Structure

### Documentation (this feature)

```text
specs/467-rulesets/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── cli.md
└── tasks.md
```

### Source Code (repository root)

```text
scripts/setup_rulesets.py            new: derive checks, build, compare, create/update/disable through gh
scripts/tests/test_setup_rulesets.py new: recorded answers, workflow fixtures in a temporary directory
scripts/factory_status.py            `rulesets` leaves PENDING; runbook -> docs/runbooks/merge-train.md#rulesets
scripts/tests/test_factory_status.py the T-67 expectations
stacks/common/stack.yaml             managed: scripts/setup_rulesets.py
stacks/common/template/docs/runbooks/bootstrap.md   step 6 sub-step and the emergency step
docs/runbooks/merge-train.md         section Rulesets: apply, re-run, emergency
docs/tech.md, docs/structure.md      the rulesets layer, the script, the setup list line
.github/workflows/ci.yml             a step running the new tests through uv with PyYAML
docs/roadmap.md                      T-67 done with #467 (acceptance met by the merge plus the maintainer's step)
```

**Structure Decision**: one script beside the other setup and process scripts in `scripts/`, tests in
`scripts/tests/`, as for `factory_status.py` and `merge-pr.sh`.

## Complexity Tracking

No violations.
