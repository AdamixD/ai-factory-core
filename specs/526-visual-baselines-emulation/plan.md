# Implementation Plan: Visual baselines under amd64 emulation on Apple silicon (#526)

**Branch**: `feat/526-visual-baselines-emulation` | **Date**: 2026-12-10 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/526-visual-baselines-emulation/spec.md`

## Summary

`scripts/baselines.mjs` (template and dashboard copy) gains an exported `emulated(arch, env)`: true when
the host's architecture is not `x64` or the host's environment sets `AF_E2E_EMULATED=1`. `update` then
passes `-e AF_E2E_EMULATED=1` to `docker run`, says before the run that amd64 is emulated (slower, images
may differ from CI's by a few pixels), and on a failed run prints `npm run e2e:update -- --last-failed
--workers=1` and `npm run e2e:accept -- <run-id>`. `playwright.config.ts` (template and dashboard) sets
`webServer.timeout` to 900 000 ms when `AF_E2E_EMULATED` is `1`, else 60 000 ms. The template's rule tests
(`playwright.rules.test.ts`, `baselines.rules.test.ts`) cover both; `scripts/tests/test_dashboard_tooling.py`
keeps the copies equal apart from the stated differences and checks the dashboard's timeout line.
`docs/runbooks/visual-baselines.md`, `docs/tech.md`, `stacks/react/sections/tech.md` and the T-83 roadmap
row follow.

## Technical Context

**Language/Version**: Node 26 ESM (`scripts/baselines.mjs`), TypeScript (Playwright configuration and
Vitest rule tests), Python 3.11+ standard library (`scripts/tests/test_dashboard_tooling.py`).

**Primary Dependencies**: `@playwright/test` 1.65.1 (pinned with the container digest, unchanged), Docker
for `e2e:update`; no new dependency.

**Storage**: N/A.

**Testing**: Vitest rule tests in `stacks/react/template/` (run in the template smoke and in core's
`Template smoke` job); `unittest` in `scripts/tests/`; the dashboard's lint, typecheck, Vitest, build; one
container run under emulation on this Apple silicon Mac with the pinned image already present (no pull).

**Target Platform**: macOS on Apple silicon and x64 developer machines, CI (Ubuntu amd64, container).

**Project Type**: developer tooling of the `react` stack template and core's dashboard.

**Performance Goals**: CI still fails a server that never starts within 60 s (SC-002); under emulation
the server has 900 s (the US-19 workaround's value).

**Constraints**: comparison thresholds, per-test time limits, baseline images and dashboard sources
unchanged (FR-007); `dashboard/` copies differ from the template only in the web server command and the
container mount; no image pulled beyond the pinned one (disk).

**Scale/Scope**: 4 tool files (2 × 2 copies), 2 rule test files, 1 Python test, 4 documents.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Check | Result |
|---|---|---|
| I Spec-driven | full path: spec, plan, tasks in `specs/526-visual-baselines-emulation/` | pass |
| II `docs/` living state | `docs/runbooks/visual-baselines.md`, `docs/tech.md` (Visual baselines), `stacks/react/sections/tech.md` (products' commands), roadmap T-83 `done` in this change | pass (tasks) |
| III Stable IDs | cites FR-24, ADR-0037, ADR-0053, ADR-0061; no new FR, ADR or CR | pass |
| IV No fork of Spec Kit | nothing under `.specify/` changes | pass |
| V One source, two agents | no skill, agent or instruction changes | pass |
| VI Guardrails are checks | no policy changes; the protected end-to-end gates (ADR-0037) stay protected and gain rule tests | pass |
| VII Decisions recorded | feature-scoped decisions in the spec's Clarifications; no ADR needed (no change to ADR-0037's pinned container or thresholds) | pass |
| VIII English, attributed | all artefacts in English | pass |

Post-design re-check: unchanged (no new dependency, no policy, no generated file edited by hand).

## Project Structure

### Documentation (this feature)

```text
specs/526-visual-baselines-emulation/
├── plan.md              # This file
├── research.md          # Phase 0
├── data-model.md        # Phase 1 (the marker and the limits; no stored data)
├── quickstart.md        # Phase 1
├── contracts/
│   └── e2e-update.md    # Phase 1: the command-line and environment contract
└── tasks.md             # Phase 2 (/speckit-tasks)
```

### Source Code (repository root)

```text
stacks/react/template/
├── playwright.config.ts          # webServer.timeout by AF_E2E_EMULATED
├── playwright.rules.test.ts      # + the two limits
├── scripts/baselines.mjs         # emulated(), -e AF_E2E_EMULATED=1, the hints
└── baselines.rules.test.ts       # + emulated(), the marker and the hints with a fake docker
dashboard/
├── playwright.config.ts          # the same timeout (copy)
└── scripts/baselines.mjs         # the same detection and hints (copy; its own mount)
scripts/tests/test_dashboard_tooling.py   # the dashboard's timeout line checked
docs/runbooks/visual-baselines.md
docs/tech.md
stacks/react/sections/tech.md
docs/roadmap.md                   # T-83 done
```

**Structure Decision**: the template is the source; the dashboard's copies follow it with their two
stated differences, held by `test_dashboard_tooling.py`, so the template's rule tests prove both.

## Complexity Tracking

No violations.
