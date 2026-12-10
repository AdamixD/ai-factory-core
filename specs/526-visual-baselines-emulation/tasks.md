---

description: "Tasks: Visual baselines under amd64 emulation on Apple silicon (#526)"
---

# Tasks: Visual baselines under amd64 emulation on Apple silicon (#526)

**Input**: Design documents from `specs/526-visual-baselines-emulation/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/e2e-update.md, quickstart.md

**Tests**: requested by spec FR-006 (the template's rule tests cover FR-001 to FR-003; core's tooling test
holds the dashboard's copies).

**Organization**: grouped by user story; the template is the source and the dashboard's copies follow.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3)

## Phase 1: Setup

- [X] T001 Install the template's packages for its rule tests: `npm ci --no-audit --no-fund` in `stacks/react/template/` (or reuse an existing install), and the dashboard's in `dashboard/`

---

## Phase 2: Foundational

No foundational work: the marker (data-model.md "Emulation marker") is introduced by US1's tasks.

---

## Phase 3: User Story 1 - Render baselines locally on Apple silicon (Priority: P1) 🎯 MVP

**Goal**: `e2e:update` on a non-x64 host passes the marker, the server gets 900 s, a failed emulated run
names the rerun and CI commands.

**Independent Test**: the template's rule tests with a fake `docker`; the configuration loaded with and
without `AF_E2E_EMULATED=1` (quickstart.md scenario 1).

### Tests for User Story 1

- [X] T002 [P] [US1] Add to `stacks/react/template/playwright.rules.test.ts`: the server's start limit is 60 000 ms without `AF_E2E_EMULATED`, 60 000 ms with a value other than `1`, and 900 000 ms with `AF_E2E_EMULATED=1` (data-model.md "Server start limit"; contracts/e2e-update.md `webServer.timeout`)
- [X] T003 [P] [US1] Add to `stacks/react/template/baselines.rules.test.ts`: `emulated()` for `arm64`, `x64`, `x64` with `AF_E2E_EMULATED=1` and with another value (data-model.md `emulated(arch, env)`); `update` with a fake `docker` that answers `info` and records the `run` arguments, run with host `AF_E2E_EMULATED=1` and the run failing: the arguments contain `-e AF_E2E_EMULATED=1`, stdout has the emulation note, stderr has `--last-failed --workers=1` and `npm run e2e:accept`; and `emulated()` false (`x64`, no marker) leaves the marker out – tested through `emulated()` since a child's `process.arch` cannot be set (research.md R5)

### Implementation for User Story 1

- [X] T004 [P] [US1] In `stacks/react/template/playwright.config.ts` set `webServer.timeout` to `process.env.AF_E2E_EMULATED === "1" ? 900_000 : 60_000` with a comment citing #526 and `scripts/baselines.mjs` (contracts/e2e-update.md)
- [X] T005 [P] [US1] In `stacks/react/template/scripts/baselines.mjs` export `emulated(arch, env)`; in `update` print the emulation note before `docker run`, add `-e AF_E2E_EMULATED=1` after `-e AF_BASELINES=1` when emulated, and on failure add the rerun and CI hint under emulation (contracts/e2e-update.md; usage comment in the header names `--last-failed --workers=1`)
- [X] T006 [US1] Copy T004 into `dashboard/playwright.config.ts` and T005 into `dashboard/scripts/baselines.mjs`, keeping only the stated differences (the web server command and the container mount)
- [X] T007 [US1] In `scripts/tests/test_dashboard_tooling.py` assert that both `playwright.config.ts` copies carry the same `timeout:` line in `webServer` (the comparison strips that block), and that no workflow (`.github/workflows/*.yml`, `stacks/react/managed/ci.yml`) sets `AF_E2E_EMULATED`, so CI fails fast (SC-002; analyze C2)
- [X] T008 [US1] Run the rule tests (`npx vitest run playwright.rules.test.ts baselines.rules.test.ts` in the template) and `python3 -m unittest discover -s scripts/tests -p 'test_dashboard_tooling.py'`

**Checkpoint**: US1 works and is tested.

---

## Phase 4: User Story 2 - Know when to take CI's images instead (Priority: P1)

**Goal**: the runbook prefers CI's images under emulation or for a few-pixel difference and documents
the rerun path.

**Independent Test**: quickstart.md scenario 4.

- [X] T009 [US2] Rewrite "Render them locally (Docker)" in `docs/runbooks/visual-baselines.md`: native amd64 renders CI's pixels; on Apple silicon the run is emulated (`AF_E2E_EMULATED`, server limit 900 s), slower, and may differ by a few pixels (PR #521) – prefer `npm run e2e:accept -- <run id>`; tests that time out: `npm run e2e:update -- --last-failed --workers=1`; the thresholds are never raised; add a Verification status line for this change
- [X] T010 [P] [US2] Update `docs/tech.md` "Visual baselines" (and the dashboard paragraph if it names the server) with the emulation marker and the 900 s / 60 s limits, citing #526
- [X] T011 [P] [US2] Add the rerun command to the products' command list in `stacks/react/sections/tech.md`

---

## Phase 5: User Story 3 - New products get the same behaviour (Priority: P2)

**Goal**: a product initialised from the template carries the change and its smoke passes.

**Independent Test**: quickstart.md scenario 1 (template smoke).

- [X] T012 [US3] Run the template smoke: `d="$(mktemp -d)/react"; uv run generator/factory_init.py --product smoke --stack react --skip-speckit "$d" && uv run generator/stack_smoke.py --stack react "$d"` (background; Node 26)

---

## Phase 6: Polish & Cross-Cutting Concerns

- [X] T013 Set the T-83 row of `docs/roadmap.md` to `done` with #526 and the spec reference
- [X] T014 Dashboard checks: `npm --prefix dashboard ci && npm --prefix dashboard run lint && npm --prefix dashboard run typecheck && npm --prefix dashboard test && npm --prefix dashboard run build`
- [X] T015 Manual check under emulation on this Apple silicon Mac with the pinned image already present (no pull; no images written): in `dashboard/`, `docker run` as `baselines.mjs` does with `-e AF_E2E_EMULATED=1` and `npx playwright test --project light <one spec> --update-snapshots=none`, recording the server start time; record the result in the runbook's Verification status (quickstart.md scenario 3); restore any file the run changes outside `test-results/`
- [X] T016 Core checks from AGENTS.md: `check_doc_ids.py --base origin/develop`, `check_sources.py`, `check_spec_artifacts.py`, the `scripts/tests` suite, `factory_sync.py --check`, `check_env_files.py`

---

## Dependencies & Execution Order

- T001 before T008, T012, T014.
- US1: T002–T005 in parallel (four files); T006 after T004 and T005; T007 after T006; T008 last.
- US2 (T009–T011) is independent of US1's code but describes it; T010 and T011 in parallel.
- US3 (T012) after US1.
- Polish: T013 any time; T014 after T006; T015 after T006; T016 last.

## Parallel Example: User Story 1

```text
T002 playwright.rules.test.ts | T003 baselines.rules.test.ts | T004 playwright.config.ts | T005 scripts/baselines.mjs
```

## Implementation Strategy

MVP is US1 (the server limit and the marker): it alone makes the local path usable on Apple silicon.
US2 makes the CI path the preferred one; US3 proves the template in a fresh product. One pull request.
