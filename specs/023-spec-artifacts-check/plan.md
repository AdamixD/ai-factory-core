# Implementation Plan: Spec artefacts check

**Branch**: `chore/23-spec-artifacts-check` | **Date**: 2026-11-29 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/023-spec-artifacts-check/spec.md` (issue #23, roadmap F1.4, ADR-0019)

## Summary

Add `scripts/ci/check_spec_artifacts.py`, a standard-library Python check in the
style of `check_commits.py`. It lists the paths a pull request changes against
its merge base and classifies them. Paths under `docs/` are lean. Paths under
`specs/<dir>/` belong to a new or an existing spec directory. Every other path
needs the full path. It then applies FR-001 to FR-004.

Wiring:
- a CI job `Spec artefacts`, pull requests only, head checkout with full
  history as in `Commit messages`;
- a bash test with a throwaway repository, run in CI `Shell scripts`.

Process and documentation:
- NFR-08 in the register;
- constitution I amended (1.1.0);
- `.github/pull_request_template.md`;
- `docs/tech.md` and `docs/structure.md` updated.

## Technical Context

**Language/Version**: Python 3 (standard library), bash for the test

**Primary Dependencies**: git (`diff --name-only --no-renames`, `ls-tree`, `cat-file`)

**Storage**: N/A

**Testing**: `bash scripts/tests/test_check_spec_artifacts.sh` (throwaway repository
per scenario); ShellCheck in CI `Shell scripts`

**Target Platform**: GitHub Actions `ubuntu-latest`, maintainer's macOS (local runs)

**Project Type**: CI check in a process repository

**Performance Goals**: N/A (a few git calls per pull request)

**Constraints**:
- no third-party packages (FR-006);
- `CLAUDE.md`, `generator/`, `policies/` and `check_skill_copies.py` are not
  touched (they belong to F1.5, which runs in parallel); `AGENTS.md` stays
  hand-written until F2.3, so this feature updates its process rule and Checks;
- register and index rows are appended at the end (ADR-0003).

**Scale/Scope**: one script (~120 lines), one test, one CI job, the constitution, a pull request template, three `docs/` files

## Constitution Check

| Principle | Check | Result |
|---|---|---|
| I Built with itself | branch from the core extension script; spec, clarify, plan, tasks, analyze, implement (ADR-0019); I itself amended (MINOR) | pass |
| II `docs/` living state | `docs/tech.md`, `docs/structure.md`, requirements register updated in this PR; `docs/roadmap.md` lists F1.4 under Done with its last pull request (the file has no `merge=union`, and F1.5 appends to it in parallel) | pass |
| III Stable IDs | NFR-08 is the next free ID on `develop` 94d8390 | pass |
| IV No fork | no Spec Kit file touched | pass |
| V One source, two agents | not affected | n/a |
| VI Guardrails are checks | the MUST of ADR-0019 gets a CI check | pass |
| VII Decisions recorded | ADR-0019 accepted by the owner; no new decision | pass |
| VIII English, attributed | English; commits with `#23` and `Co-Authored-By` | pass |

Re-check after design: unchanged. Constitution and `ci.yml` are also changed by
F1.5 (principle VI). The two pull requests are merged one after the other, and
the second one is updated by the merge train.

## Project Structure

### Documentation (this feature)

```text
specs/023-spec-artifacts-check/
├── spec.md
├── plan.md               # this file
├── research.md
├── quickstart.md
├── contracts/
│   └── check-cli.md      # arguments, output, exit codes
├── checklists/
│   └── requirements.md
└── tasks.md
```

`data-model.md` is not produced: the only entities (changed path, spec
directory) are defined in the spec.

### Source Code (repository root)

```text
scripts/ci/check_spec_artifacts.py          # new
scripts/tests/test_check_spec_artifacts.sh  # new
.github/workflows/ci.yml                    # job "Spec artefacts", test step
.github/pull_request_template.md            # new: lean record sections
.specify/memory/constitution.md             # I: lean exception, 1.1.0
AGENTS.md                                   # process rule (lean path), Checks
docs/tech.md                                # section "Lean and full path (NFR-08)", local setup
docs/structure.md                           # ci.yml job list, PR template
docs/requirements/requirements.md           # NFR-08
```

**Structure Decision**: the same layout as the other checks (`scripts/ci/` +
`scripts/tests/`).

## Complexity Tracking

No deviations.
