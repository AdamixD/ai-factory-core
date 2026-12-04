# Feature Specification: React template end-to-end runs use their own server and port

**Feature Branch**: `fix/142-e2e-own-port`

**Created**: 2026-12-04

**Status**: Draft

**Input**: Issue #142 (type fix): React template e2e reuses a foreign dev server on port 5173.
Defect of FR-24 and FR-13. Cited: FR-13, FR-24, ADR-0037.

## Clarifications

### Session 2026-12-04 (maintainer, triage)

- Q: Is this a defect or a requirements change? → A: Defect: FR-24 requires the `ui` axis to
  review screenshots of every state the product's end-to-end tests check, and FR-13 requires
  the app to pass its end-to-end tests; locally the template's Playwright configuration
  reuses any server answering on port 5173, so the tests and `e2e:shots` can run against
  another application.
- Q: fix or hotfix? → A: fix from `develop`; CI is not affected (`CI` disables the reuse).
- Q: How is it fixed? → A: End-to-end runs use their own port, 5180 by default and
  overridable with `AF_E2E_PORT`, and always start their own server
  (`reuseExistingServer: false`, `npm run dev -- --port <port>` with the template's
  `strictPort`): a taken port fails loudly, and a dev server on 5173 does not interfere.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Local end-to-end runs test the product, never another application (Priority: P1)

An agent runs `npm run e2e` or `npm run e2e:shots` in a product's `web/` while another
application (another product from the same template) serves on port 5173.

**Why this priority**: today the run silently tests or screenshots the other application:
false failures, false passes that look like evidence, and a `ui` review on the wrong screens.

**Independent Test**: the template's rule test loads `playwright.config.ts` and fails on the
current configuration; the template smoke runs the end-to-end tests with port 5173 taken.

**Acceptance Scenarios**:

1. **Given** a server on port 5173, **When** `npm run e2e` runs, **Then** Playwright starts
   the product's own dev server on the end-to-end port and the tests run against it.
2. **Given** the end-to-end port itself is taken, **When** `npm run e2e` runs, **Then** the
   run fails with an error that the port is already used (Playwright refuses to reuse the
   server; Vite's `strictPort` would refuse to move) instead of testing that server.
3. **Given** `AF_E2E_PORT=5190`, **When** `npm run e2e` runs, **Then** the server and
   `baseURL` use port 5190 (two products can run their end-to-end tests at once).

### Edge Cases

- CI and the Playwright container: unchanged behaviour (own server, now on the e2e port);
  baselines do not show the URL, so none changes.
- `npm run dev` keeps port 5173 for the developer's preview.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The template's `playwright.config.ts` MUST start its own server for every run
  (`reuseExistingServer: false`) with `npm run dev -- --port <port>`, where `<port>` is
  `AF_E2E_PORT` when set and not empty and 5180 otherwise, and use the same port in `baseURL`
  and the server URL; an `AF_E2E_PORT` that is not an integer from 1 to 65535 MUST stop the
  run with an error naming the variable and its value.
- **FR-002**: A rule test in the template MUST fail on a configuration that reuses an
  existing server, serves on another port than its `baseURL`, uses the dev port 5173,
  accepts an invalid `AF_E2E_PORT`, or drops Vite's `strictPort`.
- **FR-003**: `stacks/react/sections/tech.md` MUST name the end-to-end port and
  `AF_E2E_PORT`.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The rule test fails on the configuration of `develop` and passes after the fix.
- **SC-002**: The template smoke passes locally with port 5173 held by another server.

## Assumptions

- Cause: `stacks/react/template/playwright.config.ts:3` (`const port = 5173`) and `:40`
  (`reuseExistingServer: !process.env.CI`); `vite.config.ts:41` keeps `strictPort: true`,
  which makes a taken end-to-end port fail loudly.
- Scope: only what restores FR-24 and FR-13 locally; anything else is a follow-up issue.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #142 | issue, 2026-12-04 | the defect and its evidence |
| FR-13 (`proposed`), FR-24 (`accepted`) | register | the behaviour the template must keep |
| ADR-0037 | end-to-end gates | the protected configuration changes only in core |
| https://playwright.dev/docs/test-webserver | `reuseExistingServer`, 2026-12-04 | the reuse behaviour |
