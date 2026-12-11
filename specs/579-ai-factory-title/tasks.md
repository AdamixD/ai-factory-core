---

description: "Tasks for #579: AI Factory in the sidebar header, the repository line under each page header"
---

# Tasks: "AI Factory" in the sidebar header, the repository in a line under each page header (#579)

**Input**: Design documents from `specs/579-ai-factory-title/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/shell.md, quickstart.md

**Tests**: requested by the spec (grilling Q5: a unit test of the content, an end-to-end check at
375 px) and by the project's quality gates (axe and visual baselines, ADR-0037).

**Organization**: by user story; paths are relative to the repository root.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can run in parallel (different files, no dependencies)
- **[Story]**: US1 sidebar header, US2 repository line, US3 document title

---

## Phase 1: Setup

**Purpose**: a working dashboard toolchain on the branch

- [X] T001 Install the dashboard's dependencies and copy the catalogue (`npm --prefix dashboard ci`, `npm --prefix dashboard run catalogue`), and confirm `npm --prefix dashboard test` is green on the branch before any change in dashboard/

---

## Phase 2: Foundational

**Purpose**: the product name every story uses

- [X] T002 Change `app.name` from "Dashboard" to "AI Factory" in dashboard/src/lib/text/en.ts and dashboard/src/lib/text/pl.ts (a product name, the same in both; research R6)

**Checkpoint**: the name exists; the stories can start

---

## Phase 3: User Story 1 - The sidebar names the tool, not the repository (Priority: P1) 🎯 MVP

**Goal**: the sidebar header reads "AI Factory" with the mode under it, never the repository name

**Independent Test**: open any page with a 60-character repository name; the sidebar header shows "AI Factory" and the mode, no name (contracts/shell.md, "Sidebar header")

### Tests for User Story 1

- [X] T003 [US1] Create dashboard/src/app/Shell.test.tsx with the sidebar header cases of contracts/shell.md: "AI Factory" over "Local mode", over "CI snapshot" for a snapshot, the Polish "Migawka z CI" / "Tryb lokalny", no second line before the document loads, and no repository name anywhere in the sidebar (`[data-sidebar="sidebar"]`); they fail before T004

### Implementation for User Story 1

- [X] T004 [US1] In dashboard/src/app/routes.tsx set the shell's `context.name` to `t.app.name` always, keeping the description as the mode once loaded (data-model.md, "Sidebar header")

**Checkpoint**: US1 passes its tests on its own

---

## Phase 4: User Story 2 - Every page names its repository and commit (Priority: P1)

**Goal**: one line under every routed page's header with the name (linked), branch @ commit and freshness; the header bar loses its freshness text

**Independent Test**: each routed page shows the line of contracts/shell.md; at 375 px a 60-character name wraps without sideways scroll

### Tests for User Story 2

- [X] T005 [US2] Add to dashboard/src/app/Shell.test.tsx the repository line cases: the snapshot line (name link to `repository.url` with `target="_blank"`, `develop` and the commit as code, "Generated <date time>"), the local "Updated <time>", the name as plain text without `repository.url`, each missing segment of data-model.md (`repository.name` null, `generated.branch` null, `generated.head` null, both null) dropped with its separator, the skeleton while loading, no line after a failed load, the line kept after a failed refresh, the line on each of the 11 routed pages (My branch locally), and no "Generated"/"Updated" text in the header bar; they fail before T006–T008
- [X] T006 [P] [US2] Create dashboard/e2e/shell.spec.ts: for every routed page at a 375×812 viewport with a 60-character `repository.name` (no spaces), assert the name is visible whole in the line (its link's accessible name), the "Generated"/"Updated" text is visible (SC-003), and `document.documentElement.scrollWidth <= clientWidth`; after review finding R1-1 also `checkState` of Overview on the phone and of a line without an address or a branch (a region)

### Implementation for User Story 2

- [X] T007 [US2] In dashboard/src/lib/view.tsx add `RepositoryLine` (segments, separators, states and freshness exactly as data-model.md's table: name from `repository.name`/`repository.url` with `wrap-anywhere`, revision from `generated.branch`/`generated.head` as code, freshness from `generated.mode`/`generated.at` and the last load; a skeleton one line high, aria-hidden, while loading; nothing on a failed load) and `PageHeading` (the catalogue `PageHeader`'s props; `PageHeader` then `RepositoryLine` in one column, research R1)
- [X] T008 [US2] Remove `Freshness` from dashboard/src/app/Header.tsx and from the shell's actions in dashboard/src/app/routes.tsx (research R2)
- [X] T009 [P] [US2] Use `PageHeading` instead of `PageHeader` in dashboard/src/features/overview/OverviewPage.tsx (keeping the description with the repository name, FR-010, wrapped anywhere like the line, FR-006), dashboard/src/features/plan/PlanPage.tsx and dashboard/src/features/work/WorkPage.tsx
- [X] T010 [P] [US2] Use `PageHeading` instead of `PageHeader` in dashboard/src/features/delivery/DeliveryPage.tsx, dashboard/src/features/delivery/ExecutionPage.tsx, dashboard/src/features/graph/GraphPage.tsx, dashboard/src/features/registers/RegisterPages.tsx and dashboard/src/features/branch/BranchPage.tsx

**Checkpoint**: US2 passes its unit and end-to-end tests

---

## Phase 5: User Story 3 - The browser tab names the tool and the repository (Priority: P2)

**Goal**: the document title reads `<page> · AI Factory · <repo>`

**Independent Test**: open Plan; the title is "Plan · AI Factory · demo-core" for the fixture's `acme/demo-core`

### Tests for User Story 3

- [X] T011 [US3] Add to dashboard/src/app/Shell.test.tsx the title cases of contracts/shell.md: "Plan · AI Factory · demo-core", "Plan · AI Factory · demo" for a name without a slash, and "Plan · AI Factory" with `repository.name` null; they fail before T012

### Implementation for User Story 3

- [X] T012 [US3] In dashboard/src/app/routes.tsx set `appName` to `AI Factory · <repository.name after its last "/">`, or `t.app.name` alone without a name (data-model.md, "Application name")

**Checkpoint**: all stories pass

---

## Phase 6: Polish & Cross-Cutting Concerns

- [X] T013 Run lint, typecheck, unit tests, build and the end-to-end run locally (quickstart.md steps 1 and 3), fixing what fails in the files above and in the existing tests that now find the branch twice (dashboard/src/app/App.test.tsx, dashboard/e2e/overview.spec.ts)
- [X] T014 [P] Add the sidebar header, the repository line and the document title to `docs/tech.md`'s "Dashboard application and local mode" paragraph (FR-33, ADR-0062)
- [X] T015 [P] Add the roadmap row T-91 (E7, FR-33, state `done`, #579) to docs/roadmap.md with the `af-roadmap` skill
- [X] T016 Retake the visual baselines in dashboard/e2e/__screenshots__/, every changed one and the two new `shell.spec.ts` states (Overview on a phone, the line without an address or a branch), with `npm --prefix dashboard run e2e:update` in the pinned container under amd64 emulation, since the branch is not pushed (docs/runbooks/visual-baselines.md); check a sample of each page against its previous baseline. The branch's first CI run confirms them; when `Dashboard app` reports a difference, take CI's images with `npm --prefix dashboard run e2e:accept -- <run id>` (a technical round). Screenshots for the `ui` review axis come from a local run with `AF_SCREENSHOTS` and from the before and after pairs
- [ ] T017 Run the repository checks of AGENTS.md that apply (`check_doc_ids.py`, `check_spec_artifacts.py`, `check_sources.py`, the unit tests under scripts/tests), then review with `af-code-review` (record in specs/579-ai-factory-title/review.md) and write the execution record with `scripts/execution_record.py write`

---

## Dependencies & Execution Order

- Setup (T001) → Foundational (T002) → US1, US2, US3.
- US1 (T003–T004), US2 (T005–T010) and US3 (T011–T012) touch `routes.tsx` and `Shell.test.tsx`
  together, so they run one after another in that order; within US2, T009 and T010 run in parallel
  after T007, and T006 in parallel with T005.
- Polish: T013 after all stories; T014 and T015 in parallel; T016 after every visible change, in
  the pinned container (locally the end-to-end run compares no baselines outside it), confirmed by
  the first CI run after the coordinator pushes; T017 last.

## Parallel Example: User Story 2

```text
T005 Shell.test.tsx line cases   |  T006 e2e/shell.spec.ts
T007 view.tsx RepositoryLine + PageHeading, T008 Header.tsx
T009 overview/plan/work pages    |  T010 delivery/execution/graph/registers/branch pages
```

## Implementation Strategy

MVP is US1 (the sidebar no longer shows the repository). US2 lands in the same pull request because
the repository name must not disappear from the screen; US3 follows. Baselines are retaken once, at
the end, since every one changes.
