# Feature Specification: Dashboard application, local mode and CI snapshot

**Feature Branch**: `feat/235-dashboard-app`

**Created**: 2026-12-06

**Status**: Draft

**Input**: Issue #235 (type User Story, US-21 of core's roadmap, epic E3 #183). Implements the
application part of ADR-0062 (accepted 2026-12-06) for FR-33 on the contract of US-14
(`dashboard.json`, #241): a React application on core's design system with the views Overview,
Plan, Work in progress, Registers and My branch, the live local mode `factory dashboard` and the
CI snapshot on GitHub Pages. The graph tab is US-22 (#236).

## Clarifications

### Session 2026-12-06 (maintainer, feature grilling of #200)

- Q: What is the landing view? → A: Overview; locally a "My branch" card on top and a view of its
  own.
- Q: Which items does Plan show? → A: Now by default; a toggle for Next, Later and Done; items in
  other states sit in the nearest column with a badge.
- Q: What is a collision? → A: A conflict (same files or spec directory), union files only (usually
  no conflict), the same item (planned split or duplicated work).
- Q: Which language? → A: English with a Polish dictionary; the choice is remembered in the
  browser.
- Q: Which UI gates in CI? → A: The full set of stack `react`: lint, typecheck, Vitest, Playwright
  end-to-end tests with axe and visual baselines, in the dashboard's own workflow.
- Q: What does `factory dashboard` do without a built application? → A: Refuses to start and
  prints the build command.
- Q: How is the Pages snapshot triggered? → A (the maintainer asked for the better option with a
  reason, 2026-12-06): deploy only on a push to `develop` or `main` and on demand; pull request
  events (opened, updated, reopened, closed) build the snapshot as an artefact in `pull_request`
  with a read-only token. No `pull_request_target` and no `workflow_run`: a public repository lets
  anyone trigger them with a write token, they would publish untrusted titles under the
  maintainer's site, and their safety would rest on never checking out pull request code. The
  local mode shows open pull requests live; the Pages site follows each merge.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Where we are, what blocks us, what comes next (Priority: P1)

The maintainer opens the dashboard and sees the stage and its gate, the current epic and its
progress, the closed gates, failing pull requests and collisions, the router's next steps and
the ready items, and the latest release with the changes since it.

**Why this priority**: ADR-0062's three questions; the landing view.

**Independent Test**: `dashboard/src/app/App.test.tsx` (Overview) and `e2e/overview.spec.ts`.

**Acceptance Scenarios**:

1. **Given** a document at stage KM3 with two closed gates and two pull requests with failing
   checks, **When** the Overview opens, **Then** it marks KM3 among the stages, names the epic
   with "1 of 4 items done", lists both gates with what they block, the failing pull requests and
   a link to the collisions, the next steps, the ready items and "v0.1.0" with its changes since.
2. **Given** GitHub unavailable, **Then** the page says so with the reason and shows the rest.
3. **Given** the document cannot be read, **Then** the page says so and offers a retry.

### User Story 2 - The plan as a board (Priority: P1)

**Independent Test**: App test (Plan) and `e2e/plan.spec.ts`.

**Acceptance Scenarios**:

1. **Given** Now items in each state, **When** Plan opens, **Then** the columns planned, ready,
   in progress and done hold them, a dropped item sits in done with its state, and each card links
   its issue and pull requests.
2. **Given** the horizon Next is chosen, **Then** the URL keeps it and the board shows Next.

### User Story 3 - Work in progress with collisions (Priority: P1)

**Independent Test**: App test (Work in progress) and `e2e/work.spec.ts`.

**Acceptance Scenarios**:

1. **Given** four open pull requests, **When** the page opens, **Then** the collisions read
   "#30 and #31 change the same files", "#30 and #33 work on US-04" and "#31 and #32 share only
   union files", and the table shows CI state, review verdict, author, Spec Kit artefacts, item
   and update date, filterable by CI state in the URL.
2. **Given** no open pull request, **Then** the table says so.

### User Story 4 - Registers (Priority: P2)

**Independent Test**: App test (Registers) and `e2e/registers.spec.ts`.

**Acceptance Scenarios**:

1. **Given** the registers, **Then** Requirements, Decisions, Change requests and Deferred
   findings are data tables with search, status filters and links, each status with its label.

### User Story 5 - My branch, live (Priority: P1)

The developer runs `factory dashboard` and sees the current branch's Spec Kit step without a
reload.

**Independent Test**: App tests (My branch, refresh), `e2e/branch.spec.ts` and the local-mode
tests of `scripts/tests/test_factory_dashboard.py`.

**Acceptance Scenarios**:

1. **Given** a feature branch at the step `implement`, **Then** My branch marks Implement as the
   current step, lists the artefacts, the task progress, the review round and the next command.
2. **Given** the local mode, **When** 5 s pass with the tab visible, **Then** the page loads the
   document again; with the tab hidden it does not; a snapshot loads once.
3. **Given** `factory dashboard` in a repository with the application built, **Then** it serves
   the application and a `dashboard.json` built on each request on 127.0.0.1, GitHub at most once
   a minute; **Given** the application is not built, **Then** it exits 2 with the build command.
4. **Given** a snapshot, **Then** My branch is not in the navigation and its page says it exists
   only locally.

### User Story 6 - The CI snapshot (Priority: P1)

**Independent Test**: `.github/workflows/dashboard.yml` on this pull request; the contract check
`node scripts/check-contract.mjs`.

**Acceptance Scenarios**:

1. **Given** a pull request opens, updates, reopens or closes, **Then** the job `Dashboard
   snapshot` builds `dashboard.json`, checks it against the contract, builds the application with
   it and uploads it as an artefact; nothing is published.
2. **Given** a push to `develop` or `main` or a manual run in a public repository, **Then** the
   snapshot of `develop` is published to GitHub Pages; in a private repository it never is.
3. **Given** a document that breaks the contract, **Then** the job fails.

### Edge Cases

- A long title wraps in the tables; `code` spans in the repository's texts render as code.
- The Pages site lives under a sub-path: assets are relative and routes use the URL hash.
- The catalogue is copied at build time (`npm run catalogue`, git-ignored); Tailwind reads the
  catalogue directory for the classes, since it skips ignored files.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `dashboard/` MUST be a Vite React application built on the catalogue of
  `stacks/react/catalogue` (copied at build time), with the template's lint, typecheck, test,
  end-to-end and baseline tooling (ADR-0036, ADR-0037).
- **FR-002**: It MUST provide the views Overview (landing), Plan, Work in progress, Registers
  (four tables) and My branch (local only), in English and Polish (FR-33).
- **FR-003**: It MUST read `dashboard.json` next to the page, check its `schema`, show loading,
  error with retry and stale states, and refresh every 5 s while visible in the local mode.
- **FR-004**: `python3 scripts/factory_dashboard.py` without `--json` or `--output` MUST serve the
  built application and a fresh `dashboard.json` on 127.0.0.1 with a 60 s GitHub cache, and refuse
  to start without a built application, naming the build command.
- **FR-005**: `.github/workflows/dashboard.yml` MUST run the application's gates on pull requests,
  build and contract-check the snapshot on pull request events and pushes, and publish to Pages
  only on a push to `develop` or `main` or on demand, only from a public repository, never with a
  write token on a pull request event.
- **FR-006**: The review MUST select axis `ui` for the application (`.factory/factory.yaml`
  file class `ui`), and the Playwright pin test MUST cover the dashboard.
- **FR-007**: `docs/tech.md`, `docs/structure.md`, `AGENTS.md` (checks) and the visual baselines
  runbook MUST describe the application, the local mode and the workflow.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: In `dashboard/`, `npm run lint`, `npm run typecheck`, `npm test`, `npm run build` and
  `npm run e2e` pass; the baselines are rendered in the pinned container.
- **SC-002**: `python3 -m unittest discover -s scripts/tests -p 'test_*.py'` passes.
- **SC-003**: The workflow's jobs pass on this pull request.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| Maintainer | feature grilling of #200, 2026-12-06; Pages trigger chosen 2026-12-06 | views, language, gates, local mode, Pages |
| ADR-0062, FR-33 | `docs/adr/`, `docs/requirements/requirements.md` | the application, modes and publication |
| ADR-0036, ADR-0037, design/UX.md | `docs/adr/`, `design/` | catalogue, UX rules, `ui` review, baselines |
| Spec 200 (#241) | `specs/200-dashboard-contract/` | the contract `dashboard.json` |
| GitHub Actions security | https://securitylab.github.com/resources/github-actions-preventing-pwn-requests/ | why no `pull_request_target` |
