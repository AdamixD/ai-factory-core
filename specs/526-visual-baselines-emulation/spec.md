# Feature Specification: Visual baselines under amd64 emulation on Apple silicon (#526)

**Feature Branch**: `feat/526-visual-baselines-emulation`

**Created**: 2026-12-10

**Status**: Draft

**Input**: Task #526, roadmap item T-83 of epic E7 (#379). On Apple silicon, rendering the visual
baselines locally (`npm run e2e:update` in `dashboard/`, and in a product's `web/`) runs the pinned
Playwright container under linux/amd64 emulation. The application's server does not answer within
the end-to-end runner's default 60-second start limit, so the run stops before any test, and a
baseline rendered under emulation once differed by 2 pixels from the one CI renders (PR #521, run
48575762770). The US-19 session worked around it with an uncommitted 900-second limit. FR-24,
ADR-0037, ADR-0053 and ADR-0061 are unchanged; this Task makes the local path they rely on work on
Apple silicon and says when to prefer CI's images.

## Clarifications

### Session 2026-12-10 (feature grilling, `af-grilling`; the coordinator as the maintainer's proxy, 2026-12-10)

- Q: How is emulation detected? → A: the baselines script (`scripts/baselines.mjs`, `npm run
  e2e:update`) passes `AF_E2E_EMULATED=1` into the container when the host's architecture is not
  x64; the end-to-end configuration (`playwright.config.ts`) then allows the server 900 seconds to
  start, and 60 seconds everywhere else, so CI (native amd64) still fails fast on a broken server.
- Q: Per-test time limits under emulation? → A: unchanged. The runbook documents, and the script
  prints when a run under emulation fails, `npm run e2e:update -- --last-failed --workers=1` (rerun
  only the failed tests, one at a time) and `npm run e2e:accept -- <run-id>` (take CI's images).
- Q: May this item edit `dashboard/scripts/baselines.mjs` while US-51 (#524) works in `dashboard/`?
  → A: yes; this item owns it and its template copy. No dashboard source and no baseline image
  changes.
- Q: What about existing products? → A: the fix reaches new products only (`template/` is copied
  once at init; these two files are not managed). Existing products follow the runbook's
  `e2e:accept` path. The follow-up – moving `web/playwright.config.ts` and
  `web/scripts/baselines.mjs` to `managed:` – goes in the pull request's follow-ups; the coordinator
  files its issue at merge.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Render baselines locally on Apple silicon (Priority: P1)

A maintainer on an Apple silicon Mac changes a screen of core's dashboard (or a product developer
changes a screen of `web/`) and renders the new baselines locally in the pinned container. The run
starts the application under emulation, waits long enough for it, and runs the tests.

**Why this priority**: today the local path stops before any test on every Apple silicon Mac; the
runbook's Docker path is unusable there.

**Independent Test**: start the baselines script on an arm64 host with a stand-in container runtime
that records its arguments; the container receives the emulation marker. Load the end-to-end
configuration with and without the marker; the server's start limit is 900 s and 60 s.

**Acceptance Scenarios**:

1. **Given** an arm64 host, **When** the maintainer runs `npm run e2e:update`, **Then** the container
   runs with `AF_E2E_EMULATED=1` and the configuration allows the server 900 seconds to start.
2. **Given** an x64 host or CI, **When** the end-to-end tests run, **Then** the marker is absent and
   the server's start limit is 60 seconds.
3. **Given** a run under emulation in which some tests failed (for example on a time limit),
   **When** the script stops, **Then** it names the command that reruns only the failed tests one at
   a time and the command that takes CI's images instead.

---

### User Story 2 - Know when to take CI's images instead (Priority: P1)

A maintainer whose emulated run is slow, or whose rendered images differ from CI's by a few pixels,
reads the runbook and takes the baselines from the failed CI run instead.

**Why this priority**: images rendered under emulation are not guaranteed to equal CI's; the runbook
says today that they are identical, which misled the US-19 session.

**Independent Test**: read `docs/runbooks/visual-baselines.md`: it prefers `e2e:accept` from CI
when emulation is slow or images differ by a few pixels, documents the `--last-failed --workers=1`
path, and no longer claims the local output is identical to CI's on every host.

**Acceptance Scenarios**:

1. **Given** the runbook, **When** a maintainer on Apple silicon reads the local section, **Then** it
   says the run is emulated, slower, may differ from CI by a few pixels, and points to `e2e:accept`.
2. **Given** a baseline that differs from CI's by a few pixels, **When** the maintainer follows the
   runbook, **Then** the images committed are CI's, not the emulated ones.

---

### User Story 3 - New products get the same behaviour (Priority: P2)

A product created from the `react` stack after this change has the same server start limit and the
same script behaviour in `web/` as core's dashboard.

**Why this priority**: the products' template uses the dev server, which is even slower to start
under emulation; but existing products are only reached by a later item.

**Independent Test**: the template smoke passes; core's tooling test keeps the dashboard's
configuration and script equal to the template's except for the stated differences.

**Acceptance Scenarios**:

1. **Given** a product initialised from the template, **When** its end-to-end configuration loads
   with and without the marker, **Then** the server's start limits are 900 s and 60 s.
2. **Given** the dashboard's and the template's copies, **When** core's tooling test runs, **Then**
   they differ only in the web server command and the container mount.

### Edge Cases

- A host whose architecture is neither x64 nor arm64: treated as emulated (anything not x64 runs the
  amd64 image under emulation).
- The marker set by hand in the host's environment (for example a Node translated by Rosetta, which
  reports x64): the script forwards it into the container; its only effect is the longer start limit
  and the emulation hints.
- A run under emulation that fails for a reason other than a time limit: the printed hints still
  apply; the script never retries on its own.
- `e2e:update` arguments given by the maintainer (for example `--last-failed --workers=1`) are passed
  through to the runner unchanged.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The baselines script MUST pass `AF_E2E_EMULATED=1` into the container when the host's
  architecture is not x64 or the host's environment sets `AF_E2E_EMULATED=1`, and MUST NOT pass it
  otherwise.
- **FR-002**: The end-to-end configuration of the dashboard and of the products' template MUST allow
  the server 900 seconds to start when `AF_E2E_EMULATED` is set and 60 seconds otherwise.
- **FR-003**: When a container run fails under emulation, the baselines script MUST print the rerun
  command `npm run e2e:update -- --last-failed --workers=1` and the CI path
  `npm run e2e:accept -- <run-id>`; under no emulation its message stays as today.
- **FR-004**: Before a container run under emulation, the baselines script MUST say that amd64 is
  emulated, that the run is slower, and that its images may differ from CI's by a few pixels.
- **FR-005**: `docs/runbooks/visual-baselines.md` MUST prefer `npm run e2e:accept -- <run-id>` when
  emulation is slow or the images differ by a few pixels, document the `--last-failed --workers=1`
  path, and say that only a native amd64 host renders exactly CI's pixels.
- **FR-006**: The dashboard's configuration and script MUST stay equal to the template's except for
  the web server command and the container mount (core's tooling test), and the template's rule
  tests MUST cover FR-001 to FR-003.
- **FR-007**: The comparison thresholds, the per-test time limits, the baseline images and the
  dashboard's sources MUST NOT change.
- **FR-008**: The roadmap row T-83 MUST be `done` with #526.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: On an Apple silicon host, a local baseline run reaches the tests instead of stopping at
  the server start (the 60-second stop of PR #521 no longer occurs).
- **SC-002**: On CI, a server that never starts still fails the run within 60 seconds.
- **SC-003**: A maintainer whose emulated run failed finds both next commands in the script's
  output, without opening the runbook.
- **SC-004**: The runbook contains no claim that locally rendered images are identical to CI's on
  every host.

## Assumptions

- The pinned container is amd64 only in practice (ADR-0037: baselines are rendered on amd64 because
  Chromium may rasterise a pixel differently on arm64), so any non-x64 host emulates it.
- 900 seconds is enough for the dashboard's build and preview and for the template's dev server under
  emulation (the US-19 workaround's value).
- The host's architecture is the one Node reports: Node for Apple silicon reports arm64. A Node
  translated by Rosetta reports x64 and is not detected; such a host sets `AF_E2E_EMULATED=1` itself
  (the script forwards it, see Edge Cases).
- Existing products keep their copies until the managed-files follow-up.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #526 | Task, 2026-12-10 | scope, the US-19 workaround |
| T-83 | `docs/roadmap.md`, epic E7 (#379) | the roadmap item |
| FR-24 | `docs/requirements/requirements.md`, accepted | baselines on Linux in the pinned container, unchanged |
| ADR-0037 | accepted | the pinned amd64 container, the thresholds, the protected end-to-end files |
| ADR-0053 | accepted | baselines rendered in CI for the reviewed head (`e2e:accept`) |
| ADR-0061 | accepted | local Docker runs for fixing iterations and baselines |
| #521 | PR of US-19, run 48575762770 | the time-out and the 2-pixel difference |
| Feature grilling | the coordinator as the maintainer's proxy, 2026-12-10 (Clarifications) | every decision above |
