# Feature Specification: Design system catalogue v1 – Operate blocks, routing and the UX standard

**Feature Branch**: `feat/63-design-system-catalogue`

**Created**: 2026-12-01

**Status**: Draft

**Input**: Issue #63, roadmap F1.6 PR 5b: catalogue v1 and the UX standard of the AI Factory
design system, after the foundation (#62, PR #64, `73a6547`). Blocks for "Operate" business
applications (app shell with sidebar, data table with filters and toolbar, form page with
validation, settings, empty / loading / error states, confirmation dialog, toast) tested with
Playwright and axe in light and dark mode; `motion` inside the catalogue; the UX standard
`design/UX.md` managed into products (GOV.UK patterns under OGL v3 with attribution, Carbon
paraphrased with links, each mapped to a catalogue component or block, written as testable
rules); aesthetic rules E1–E10, each with how it is checked. Cites FR-11, FR-13, FR-20;
ADR-0010, ADR-0021, ADR-0022, ADR-0024, ADR-0026, ADR-0031, ADR-0032. Adds ADR-0035,
ADR-0036 and FR-23 (proposed).

## Clarifications

### Session 2026-12-01 (maintainer, feature grilling with decision cards)

- Q: Who owns the blocks? → A: Core, exactly like the v0 components: blocks are catalogue items
  of type block, materialised into `web/src/components/blocks/`, covered by the lock and the
  `Catalogue` job, and driven only by their properties and slots. A product never edits them; a
  need is a request to core.
- Q: In which language is the text built into blocks (pagination, empty states, confirmations)?
  → A: Typed dictionaries in English and Polish shipped by core; the product chooses the locale
  once in the app shell; numbers and dates are formatted with the browser's `Intl` for that
  locale. No i18n library. The Polish dictionary is product UI data (language exception, as in
  ADR-0023).
- Q: Does the stack get a router? → A: Yes, TanStack Router now, after a comparison with React
  Router 7 (typed links and search parameters validated with Zod; pending, error and not-found
  views per route; shared store with TanStack Table; drawback: less known than React Router).
  Routes are defined in code (no route file generator). The router sits behind catalogue
  adapters (a link, a URL state hook for tables, route parameters): product code imports the
  router only in `src/app/routes.tsx`; lint forbids it in features, so a later switch is a core
  change plus one routes file per product. New ADR (proposed).
- Q: Where is `motion` used? → A: Broadly, inside the catalogue only: toasts, dialogs, sheets
  and the sidebar, page change, and list and table rows (enter, exit, layout). Lazy-strict mode
  with the full feature set (layout animations) loaded eagerly, reduced motion from the user's
  setting, a bundle budget test. CSS stays the default for state changes (hover, press, focus).
- Q: Which form engine is under the form page block? → A: react-hook-form with the Zod resolver
  (Zod 4): error summary, focus, unsaved-changes guard, pending state, API errors on fields, save
  enabled only after a change. Rejected: Base UI Form (no dirty or touched state, no array
  fields), TanStack Form (verbose, less known).
- Q: Which data modes does the data table support? → A: Client mode (sorting, filtering and
  pagination in the browser) and server mode (the product fetches a page from its API); in both,
  sorting, filters and the page live in the URL.
- Q: Visual regression snapshots? → A: Deferred to #61 (5c, quality gates).
- Q: Which app shell? → A: Variant "inset" from the visual spike (review page with 24
  screenshots, `spike/`): the content on a rounded surface, the sidebar subdued behind it,
  collapsible to icons, a sheet on narrow screens; the header holds the sidebar trigger,
  breadcrumbs, an actions slot and the colour mode switch; the sidebar holds navigation groups
  with counters, a context switcher at the top and the account menu at the bottom.
- Q: Which table toolbar? → A: Faceted filters inline (search, one button per filtered column
  showing the selected values, reset, column view options). An advanced filter menu with
  operators is a later catalogue version.
- Q: Row selection? → A: In v1, opt-in: a checkbox per row, select the page, a floating bar of
  bulk actions, a toast with the result; irreversible bulk actions go through the confirmation
  dialog.
- Q: Settings and form page layout? → A: One shared two-column section layout (section title and
  description on the left, fields on the right, one save action); the form page has a sticky
  action footer; long settings are split into sub-pages of the router.
- Q: Task T024 of spec 062 (review and pull request)? → A: Done by PR #64 (`73a6547`); spec 062
  stays unchanged (specs are history, CI `Spec artefacts`), this spec records it.

### Decided in the grounded input (confirmed by the maintainer, 2026-12-01)

- `design/UX.md` holds rules with stable IDs, each phrased as MUST / MUST NOT, with its source
  (GOV.UK adapted with the OGL v3 attribution, or Carbon paraphrased with a link), the catalogue
  component or block that implements it, and how it is checked (lint, unit test, end-to-end test,
  or review in #61). It is managed into products like `DESIGN.md`.
- The aesthetic rules E1–E10 are a section of `design/DESIGN.md`, aligned with ADR-0032 (style
  `rhea`, base text 13 px, Geist), each with how it is checked; cheap deterministic checks are
  added now, the rest is named for review in #61.
- Not in v1: command palette, combobox, date picker, charts (later catalogue versions; the header
  has an actions slot).
- The template's reference slice becomes a reference application built from the blocks: the app
  shell with a data table page, a form page and a settings page.
- Durable decisions: ADR-0035 (UI routing with TanStack Router), ADR-0036 (catalogue v1 blocks
  and the UX standard), FR-23 (products follow the UX standard), all proposed. ADR-0033,
  ADR-0034, FR-21 and FR-22 are taken by the parallel pull request for #65 (F1.4 PR 4); if
  `develop` has other new IDs when this pull request is opened, these move to the next free ones.

### Session 2026-12-01 (motion lab, after the plan)

- Q: Toast and sidebar on CSS while the other surfaces use `motion`? The maintainer asked for a
  "wow" effect that still works correctly; a live motion lab (real catalogue components in CSS,
  token-curve and spring modes, reduced motion; https://claude.ai/artifact/C3JwVUprn67B2kGqRJWtve)
  was published to judge it. → A: Spring character: surfaces, rows, the bulk action bar, page
  change and state changes enter with a spring (visual duration about 0.3 s, slight bounce) and
  leave quickly on the exit curve. Toast and sidebar stay on CSS (Base UI's stack, expand on hover
  and swipe; the sidebar's width transition), tuned to the same spring. The organisation motion
  tokens gain spring tokens; the CSS spring easing is generated from them.

### Session 2026-12-01 (review round 1, R1-4)

- Q: GOV.UK rules in `UX.md` are adapted (short MUST rules in core's words, with a link to the
  pattern and the OGL v3.0 attribution) rather than quoted, as the grounded input said. Which
  holds? → A: Adaptation (maintainer, 2026-12-01): OGL v3.0 allows it with the attribution, and
  the rules stay short, consistent and checkable. The grounded input above now says
  "adapted"; FR-008 already allowed either.

### Session 2026-12-01 (clarify)

- Q: Does the data table's server mode prescribe the shape of the product's list endpoint? → A:
  No. The block calls a function the product supplies with the table state and receives the rows
  of the page and the total; the product maps the state to its own API. A convention for list
  endpoints belongs to a backend stack standard (later).
- Q: Which defaults does the data table use? → A: Page size 25 with the options 10, 25, 50 and
  100; client mode for up to 1,000 rows (above that the UX standard requires server mode); the
  motion code within 55 kB gzip in the production build.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A product composes Operate screens from blocks (Priority: P1)

A developer or an agent builds the main screens of a business application – navigation, a list
of records, a create or edit form, settings – by giving blocks their data, columns, navigation
items and sections. The result looks and behaves like every other AI Factory application.

**Why this priority**: Blocks are where uniformity pays off: the same shell, list, form and
settings in every product, built in hours, not days.

**Independent Test**: In a product made by `factory init`, the reference application renders the
app shell with three pages (data table, form, settings) composed only from blocks; changing a
block file fails lint and CI as for v0 components.

**Acceptance Scenarios**:

1. **Given** `factory init --ui web --stack react`, **When** it finishes, **Then** the product has
   every block in `web/src/components/blocks/`, listed in the catalogue index with its import
   line and in the lock.
2. **Given** a product, **When** a block file is changed, removed or added, **Then** lint fails
   naming the file, and a pull request changing it fails the `Catalogue` job (outside `sync/`
   and a release from `develop` into `main`).
3. **Given** the reference application, **When** it runs, **Then** navigation, breadcrumbs, the
   page title and the active sidebar item follow the current route, and the sidebar collapses to
   icons and becomes a sheet on narrow screens.
4. **Given** each block page, **When** end-to-end tests run in light and in dark mode, **Then** axe
   reports no WCAG 2.1 A/AA violation in any state the page shows.

---

### User Story 2 - Lists of records are filtered, sorted and shared by URL (Priority: P1)

A user narrows a list of records with a search and faceted filters, sorts a column, pages through
the results, selects rows for a bulk action and sends the link to a colleague, who sees the same
view.

**Why this priority**: Tables are the core of Operate applications; their state in the URL is what
makes views shareable and robust to reloads.

**Independent Test**: The data table page of the reference application, in client mode and in
server mode against the mock API: filter, sort, page and select, reload, and compare.

**Acceptance Scenarios**:

1. **Given** the data table, **When** the user searches, applies faceted filters, sorts or
   changes the page, **Then** the URL holds that state, and opening the URL restores it.
2. **Given** an invalid or outdated URL state (unknown filter value, page beyond the last),
   **When** the page opens, **Then** the table falls back to valid defaults without an error.
3. **Given** server mode, **When** the state changes, **Then** the table requests the matching
   page from the API and shows the loading state, then the rows; on an API error it shows the
   error state with a retry and keeps the filters.
4. **Given** row selection enabled, **When** rows are selected, **Then** a bulk action bar shows the
   count and the actions; an irreversible action asks for confirmation and its result is
   announced by a toast.
5. **Given** numbers, amounts and dates in cells, **When** the table renders, **Then** numbers are
   right-aligned with tabular figures and all values are formatted for the chosen locale.

---

### User Story 3 - Forms prevent and explain mistakes (Priority: P1)

A user fills a create or edit form. Errors are shown together at the top with links to the
fields and next to each field; nothing typed is lost on an error or by accident.

**Why this priority**: Validation and error recovery are where business applications most often
fail users; one implementation of the proven pattern fixes it everywhere.

**Independent Test**: The form page of the reference application with a schema: submit empty,
submit with an out-of-range value, a server error on one field, leave with unsaved changes.

**Acceptance Scenarios**:

1. **Given** a form with errors, **When** the user submits, **Then** an error summary titled
   "There is a problem" lists every error as a link to its field, receives focus, and each field
   shows its message; the browser's own validation bubbles do not appear.
2. **Given** a submit in progress, **When** the request runs, **Then** the submit action shows a
   pending state and cannot be triggered twice.
3. **Given** the API rejects a field, **When** the response arrives, **Then** the error is shown on
   that field and in the summary, and the entered values stay.
4. **Given** unsaved changes, **When** the user navigates away, **Then** the application asks for
   confirmation.
5. **Given** a settings page, **When** nothing has changed, **Then** the save action is disabled;
   after a change it is enabled, and a successful save is confirmed by a toast.

---

### User Story 4 - The UX standard is shared and checkable (Priority: P2)

Every product receives the organisation's UX standard. Each rule says what must happen, where it
comes from, which catalogue part implements it and how it is checked, so developers, agents and
reviewers apply the same rules.

**Why this priority**: The catalogue enforces how things look; the standard defines how screens
behave, and is the reference for review in #61.

**Independent Test**: `UX.md` parses into rules; every rule has an ID, a source, a catalogue
mapping and a check; every rule whose check is automated has a test that fails when the rule is
broken.

**Acceptance Scenarios**:

1. **Given** `factory init`, **When** it finishes, **Then** the product has `.factory/design/UX.md`
   protected like the other managed design files.
2. **Given** a rule adapted from GOV.UK, **When** it is read, **Then** it carries the OGL v3
   attribution and a link to the pattern; a rule based on Carbon is in core's own words with a
   link.
3. **Given** a rule checked automatically, **When** a seeded violation is introduced in a
   test fixture, **Then** that check fails.

---

### User Story 5 - The visual identity rules E1–E10 are explicit and checked (Priority: P2)

The aesthetic rules of the design system (semantic tokens, dark-mode parity, one font with tabular
numbers, density, one radius scale, tonal layers instead of shadows, one icon set,
micro-interactions, subdued sidebar, one accent per screen) are written in `DESIGN.md`, each with
its check.

**Why this priority**: Without written rules, review of aesthetics in #61 has nothing objective to
compare against.

**Independent Test**: Each of E1–E10 names its check; the deterministic ones fail on a seeded
violation (for example a shadow on a non-floating element in a feature, an icon without a label).

**Acceptance Scenarios**:

1. **Given** `DESIGN.md`, **When** it is linted, **Then** it still passes `designmd lint` and
   contains E1–E10 with a check each.
2. **Given** a feature that adds a shadow class, an arbitrary radius, an icon-only button
   without an accessible name or a status shown only by colour, **When** lint or the end-to-end
   scan runs, **Then** it fails.

---

### User Story 6 - Motion is smooth, consistent and optional (Priority: P2)

Surfaces, toasts, the sidebar, page changes and list rows move with the organisation's motion
tokens; users who prefer reduced motion see only opacity changes; the motion library costs a
known, tested amount.

**Why this priority**: The maintainer ranks aesthetics and motion high; uncontrolled motion is
also an accessibility and performance risk.

**Independent Test**: End-to-end tests with and without reduced motion; a build test measures the
motion chunk and checks that only the lazy-strict API is used.

**Acceptance Scenarios**:

1. **Given** reduced motion, **When** a dialog, sheet, toast or row appears or leaves, **Then** no
   transform or layout animation runs.
2. **Given** a production build, **When** the bundle budget test runs, **Then** the motion code is
   within its budget and the full (non-lazy) motion component is not bundled.
3. **Given** product code, **When** it imports the motion library, **Then** lint fails (unchanged
   from #62).

---

### User Story 7 - Routing is standard and replaceable (Priority: P2)

Every product defines its routes in one file; features navigate and read URL state only through
catalogue adapters, with typed links and validated search parameters.

**Why this priority**: Navigation and URL state must be the same in every product, and the choice
of router must stay reversible at a bounded cost.

**Independent Test**: A broken link or a wrong search parameter fails the type check; a feature
importing the router fails lint; route-level loading, error and not-found views come from the
catalogue.

**Acceptance Scenarios**:

1. **Given** a feature file, **When** it imports the router package, **Then** lint fails and names
   the adapter to use.
2. **Given** a link to a route that does not exist, **When** the type check runs, **Then** it fails.
3. **Given** an unknown URL, **When** it opens, **Then** the not-found page from the catalogue is
   shown inside the app shell.

---

### User Story 8 - Agents build screens from blocks (Priority: P2)

An agent asked for a list, a form or a settings screen in a `react` product starts from the
matching block and the UX standard, not from components or new code.

**Independent Test**: `af-ui` evals (Polish and English) on a product made by init: a list screen
with filters, a create form, a settings section, and a request for something the catalogue lacks
(a date picker).

**Acceptance Scenarios**:

1. **Given** a request for a list of records, **When** the agent builds it, **Then** it uses the
   data table block with URL state and passes lint and end-to-end tests.
2. **Given** a request that needs a missing component, **When** the agent handles it, **Then** it
   drafts a core request and does not write the component.

---

### User Story 9 - Blocks speak the product's language (Priority: P3)

A Polish product shows every block's text in Polish and formats numbers and dates the Polish way;
an English product does the same in English.

**Independent Test**: The reference application rendered with locale `pl` and `en`: no block text
in the other language; number and date formats follow the locale; dictionaries have the same keys.

**Acceptance Scenarios**:

1. **Given** locale `pl`, **When** the data table renders, **Then** its built-in texts and
   formats are Polish.
2. **Given** a dictionary key missing in one language, **When** unit tests run, **Then** they fail.

### Edge Cases

- A product made before this feature (v0 catalogue, hash routing): not migrated automatically;
  product sync (F2.3) brings blocks and the router; documented.
- An empty table after filtering versus an empty data set: two different empty states (clear
  filters versus create the first record).
- A very large data set in client mode: documented limit and the rule to switch to server mode.
- Search text that is long or contains URL-reserved characters: encoded and restored exactly.
- A narrow screen: the sidebar becomes a sheet; the toolbar wraps; the bulk action bar stays
  usable.
- Reduced motion with dark mode: both covered by the end-to-end matrix.
- A dictionary with a missing or extra key: unit test failure.
- A route-level error thrown while loading: the error view of the catalogue, with retry, inside
  the shell.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Core MUST add to the catalogue, in shadcn registry format, the components the blocks
  need (sidebar, breadcrumb, switch, radio group, tabs, alert dialog, empty, spinner, alert,
  popover, sheet, avatar, scroll area, collapsible, input group, kbd, toggle, toggle group,
  pagination) in the frozen style, with motion tokens and no new npm dependency beyond those
  pinned here.
- **FR-002**: Core MUST add blocks as catalogue items: app shell, data table (with toolbar,
  faceted filters, column view options, pagination, optional row selection and bulk action bar),
  form page (with error summary), settings page (sections), page states (empty, no results,
  loading, error, not found), confirmation dialog, page header; `factory init` MUST materialise
  them into `web/src/components/blocks/` with the index and the lock, protected like v0.
- **FR-003**: The data table MUST support client mode (up to 1,000 rows) and server mode (a
  product function receives the table state and returns the page's rows and the total) and MUST
  keep search, filters, sorting, the page and the page size (default 25; 10, 25, 50, 100) in the
  URL, validated against a schema with defaults; invalid state MUST fall back to defaults.
- **FR-004**: The form page MUST implement the UX standard's validation rules (error summary with
  links and focus, inline errors, no native validation bubbles, pending state, API errors on
  fields, unsaved-changes guard); settings MUST enable save only after a change.
- **FR-005**: The stack MUST use TanStack Router with routes defined in code in
  `src/app/routes.tsx`; the catalogue MUST provide the adapters (link, URL state, parameters) and
  the route-level pending, error and not-found views; lint MUST forbid importing the router
  outside `src/app/routes.tsx` and the catalogue.
- **FR-006**: Catalogue components and blocks MUST animate dialogs, alert dialogs, sheets, page
  changes, list and table rows, the bulk action bar and state changes with `motion` using only
  the lazy-strict API, the motion tokens (including new spring tokens) and reduced motion from
  the user's setting; toasts and the sidebar MUST animate in CSS with an easing generated from the
  same spring tokens; a build test MUST enforce the motion budget.
- **FR-007**: Blocks MUST take every visible text from typed `en` and `pl` dictionaries and format
  numbers and dates with `Intl` for the locale chosen in the app shell; unit tests MUST prove the
  dictionaries have the same keys.
- **FR-008**: Core MUST provide `design/UX.md`, managed into products as `.factory/design/UX.md`
  and protected by the `Catalogue` job: rules with stable IDs, each with source and licence
  attribution (GOV.UK under OGL v3 with the required attribution; Carbon paraphrased with a
  link), the implementing component or block, and the check; covering at least validation and
  error recovery, question and form pages, confirmation of irreversible actions, notifications,
  empty, loading and error states, filtering and search, tables and status indicators, common
  actions and button hierarchy, disabled and read-only states, navigation and page titles.
- **FR-009**: `design/DESIGN.md` MUST contain the aesthetic rules E1–E10, each with how it is
  checked; the checks that are deterministic MUST be implemented (lint or end-to-end) with a test
  that fails on a seeded violation, the others MUST name review in #61.
- **FR-010**: The reference application in the template MUST compose the app shell, a data table
  page (client and server mode), a form page and a settings page from blocks, with end-to-end
  tests scanning every state with axe in light and dark mode and one run with reduced motion;
  the catalogue showcase MUST cover every new component and block.
- **FR-011**: The skill `af-ui` MUST direct agents to blocks and `UX.md` first, with evals in Polish
  and English for a list, a form, a settings section and a missing component.
- **FR-012**: New pins (`@tanstack/react-table`, `@tanstack/react-router`, `motion`,
  `react-hook-form`, `@hookform/resolvers`) MUST come from the vault research with version,
  commit and date in `docs/tech.md`, and the licence gate MUST pass.
- **FR-013**: ADR-0035, ADR-0036 and FR-23 (proposed) MUST record the decisions; `docs/tech.md`,
  `docs/structure.md`, `AGENTS.md`, the catalogue README and the stack sections MUST describe
  blocks, routing, motion, dictionaries and the UX standard.

### Key Entities

- **Block**: a core-owned composition of catalogue components with properties and slots, materialised
  into products and locked.
- **UX rule**: an ID, a MUST statement, a source with attribution, the implementing catalogue part
  and a check.
- **Aesthetic rule (E1–E10)**: a visual identity rule with its check.
- **Dictionary**: the block texts of one locale, keyed identically across locales.
- **Route adapter**: the catalogue's link, URL state and parameter API over the router.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The reference application's four screens are built with zero raw interactive
  elements, zero imports of the router or motion outside allowed files, and pass lint.
- **SC-002**: Every block state in the reference application and the showcase passes axe with zero
  violations in light and in dark mode.
- **SC-003**: 100% of UX rules have a source, a catalogue mapping and a check; 100% of rules with an
  automated check have a test that fails on a seeded violation.
- **SC-004**: Opening a copied data table URL restores the same filters, sorting and page in 100% of
  the end-to-end cases, in both modes.
- **SC-005**: With reduced motion, no transform or layout animation runs in any tested transition.
- **SC-006**: The motion code stays within 55 kB gzip in the production build.
- **SC-007**: In the `af-ui` evals, 100% of runs use the matching block and 100% of missing-component
  runs stop with a core request.
- **SC-008**: Every check in `AGENTS.md`, Init smoke and Template smoke pass.

## Assumptions

- Products are internal business applications used on desktop browsers in corporate networks;
  narrow screens are supported, not optimised.
- Pilot products use Polish or English; other locales are a dictionary added in core.
- The mock API (MSW) serves the server mode of the reference application until products have
  a backend.
- shadcn CLI 4.23.1 authors the new components in core only; products never run it.
- Spec 062 task T024 (review and pull request) is complete through PR #64 (`73a6547`).
- Out of scope: the UI review axis, quality gates and visual regression (#61), Figma (F2.2),
  command palette, combobox, date picker, charts, View Transitions.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #63, #61, #62, PR #64 | issues and pull request, 2026-11-30 – 2026-12-01; `73a6547` | scope, foundation, split |
| FR-11, FR-13, FR-20 | `docs/requirements/requirements.md` | init, stack `react`, catalogue rule |
| ADR-0010, ADR-0021, ADR-0022, ADR-0024, ADR-0026, ADR-0031, ADR-0032 | `docs/adr/` | checks, one channel, managed files, stack structure, skill scope, catalogue ownership, visual foundation |
| Vault review "Katalog komponentów UI, estetyka 2026 i Figma 2026-11-30" | research-agent, 2026-11-30 | E1–E10, motion tokens, UX sources |
| Vault review "Piny katalogu UI v1 – TanStack Table, motion, formularze 2026-12-01" | research-agent, 2026-12-01 | pins, TanStack Table v9 API, form engines, content licences |
| Vault note "TanStack-router" | research-agent, 2026-12-01 | router pin and behaviour |
| https://github.com/TanStack/table | `@tanstack/react-table` 9.3.1, `95c4768496c07b45b1e65d8e33c3291ac66eae9b`, 2026-10-12 | data table |
| https://github.com/TanStack/router | `@tanstack/react-router` 1.170.46, 2026-10-22 (commit in the vault note) | routing |
| https://github.com/motiondivision/motion | 14.14.0, `f95ab9418d9524b906c8681994b95d15cb03d5fc`, 2026-11-13 | motion inside the catalogue |
| https://github.com/react-hook-form/react-hook-form | 7.92.0, `6864846a29076d83d9d15c0925d0e71d9046d020`, 2026-11-11 | form engine |
| https://github.com/react-hook-form/resolvers | 7.0.10, `098bc5f3da521a603422f7978e6e83de4c096e85`, 2026-11-30 | Zod resolver |
| https://github.com/sadmann7/tablecn | `6986d7e7ed0293d284e8b347f2a5aaab97c28de0`, 2026-11-30, MIT | toolbar and faceted filter pattern |
| https://github.com/shadcn-ui/ui | CLI 4.23.1, `d24297f0208925d2a5efafbb29c3f293a9eb368f`, 2026-11-25 | new components, sidebar, data table guide |
| https://design-system.service.gov.uk/patterns/ | OGL v3, retrieved 2026-12-01 | validation, question pages, confirmation, error pages |
| https://carbondesignsystem.com/patterns/overview/ | retrieved 2026-12-01, paraphrase only | filtering, empty and loading states, notifications, status |
| Visual spike review page | https://claude.ai/artifact/3za41J88DTgz9Pb5yU1nWZ, 2026-12-01; screenshots in `spike/` | the maintainer's choice of variants |
