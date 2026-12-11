# Implementation Plan: The release builds the dashboard asset from the dashboard directory (#637)

**Branch**: `fix/637-release-npm-cwd` | **Date**: 2026-12-11 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/637-release-npm-cwd/spec.md`

## Summary

`build_dashboard` in `scripts/release.py` runs `npm --prefix <worktree>/dashboard ci --no-audit --no-fund` and
`npm --prefix <worktree>/dashboard run build` from the caller's directory. With npm 11.20.0 the `--prefix` form of
`npm ci` fails on the release's temporary worktree ("Missing: dashboard@0.0.0 from lock file") while `npm ci` from
the dashboard directory succeeds (#637). The fix runs both steps with `cwd=<worktree>/dashboard` through the
existing `run(..., cwd=...)` helper and drops `--prefix`; nothing else in the function changes. The fake `npm` of
`scripts/tests/test_release.py` records its working directory and refuses `--prefix`, and the publish test pins the
directory and the arguments of both calls.

## Technical Context

**Language/Version**: Python 3 (standard library only), as `scripts/release.py`

**Primary Dependencies**: Node 26 and npm on the maintainer's machine (unchanged)

**Storage**: N/A

**Testing**: `python3 -m unittest discover -s scripts/tests -p 'test_*.py'` (fake `node`, `npm`, `gh` on `PATH`)

**Target Platform**: the maintainer's machine (macOS, Linux) running `release.py publish`

**Project Type**: CLI script in core

**Performance Goals**: N/A

**Constraints**: minimal change; only `build_dashboard`'s npm calls and their tests (another session, #635, changes
other parts of `release.py` after `v0.4.0` is published)

**Scale/Scope**: one line of production code, the fake npm and one test assertion block

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status |
|---|---|
| I. Spec-driven | Full path: specify, clarify, plan, tasks, analyze, implement, each invoked as its skill. |
| II. Docs are the living state | `docs/tech.md` (the dashboard archive paragraph) names the working directory of the two npm steps. |
| III. Stable identifiers | Cites FR-32, FR-54, US-17, ADR-0060, ADR-0062; no new ID, no register change. |
| IV. No fork of Spec Kit | No Spec Kit file touched. |
| V. One source | No generated file touched. |
| VI. Guardrails are checks | The release test pins the working directory and the arguments (FR-003). |
| VII. Decisions recorded | No new decision: running npm from the package directory is the documented default. |
| VIII. English, attributed | Yes. |

Post-design re-check: unchanged, passes.

## Project Structure

### Documentation (this feature)

```text
specs/637-release-npm-cwd/
├── spec.md
├── plan.md
├── research.md
├── quickstart.md
├── tasks.md
├── checklists/requirements.md
└── review.md
```

No `data-model.md` and no `contracts/`: no data and no interface change (the CLI of `release.py` is unchanged).

### Source Code (repository root)

```text
scripts/release.py              # build_dashboard: the two npm calls get cwd=app, no --prefix
scripts/tests/test_release.py   # FAKE_NPM logs its cwd and refuses --prefix; the publish test pins cwd and args
docs/tech.md                    # the dashboard archive paragraph: npm runs in the worktree's dashboard/
```

## Complexity Tracking

None.
