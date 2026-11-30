# Feature Specification: Stack `react`, per-stack docs sections and the template smoke

**Feature Branch**: `feat/37-react-stack-template`

**Created**: 2026-11-30

**Status**: Draft

**Input**: Issue #37, roadmap F1.6 PR 2 of 5: "Stack package `stacks/react/`
(`directory: web`, `file-classes`, smoke commands; template with Vite, React,
TypeScript, Zod 4, MSW, Playwright, Tailwind CSS and shadcn/ui, tokens from the
managed organisation `DESIGN.md`, ESLint import boundaries and token rules, axe in
e2e, one reference slice); init assembles `docs/tech.md` and `docs/structure.md`
from per-stack sections; CI job `Template smoke` (a layer collision is an error);
a core ADR on product repository structure conventions (one subdirectory per
stack, `contracts/openapi.yaml` the only canon)." Cites FR-11, FR-03, NFR-08;
ADR-0011, ADR-0015, ADR-0016, ADR-0020, ADR-0022, ADR-0023. Adds FR-13 and
ADR-0024.

## Clarifications

### Session 2026-11-30 (maintainer, feature grilling before specify)

- Q: Where do the per-stack sections of `docs/tech.md` and `docs/structure.md`
  come from? → A: The common template holds both files with the common part (the
  root layout: `docs/`, `contracts/`, `specs/`). Each stack has
  `stacks/<s>/sections/tech.md` and `sections/structure.md`, outside `template/`
  (which lands in the stack's directory); init appends them under
  `## Stack <s> (`<directory>/`)` in profile order. A missing fragment is an error.
  The assembled files are template files owned by the product.
- Q: Where is the organisation's `DESIGN.md`, and how do its tokens reach Tailwind?
  → A: The source is core `design/DESIGN.md` (google-labs-code/design.md format, a
  neutral v0 palette with WCAG AA contrast), managed into the product as
  `.factory/design/DESIGN.md`; the product root `DESIGN.md` stays free for the
  product's own file (Impeccable, F1.6 PR 5). `web/src/styles/tokens.css` is
  exported from it with a pinned tool, committed, and checked for equality by the
  stack's lint.
- Q: How does product CI run a stack? → A: A `managed:` list in the stack's
  `stack.yaml`: `stacks/react/managed/ci.yml` becomes `.github/workflows/react.yml`
  (job `Web`: install from the lockfile, lint, typecheck, unit tests, build, e2e),
  without path filters (stable for the merge train). The same commands are the
  stack's `smoke:` list, which the core template smoke runs.
- Q: Does init check `--ui` against the stacks? → A: Yes. A stack declares
  `ui: true` when it is a user interface; init refuses `--ui web` without such a
  stack and such a stack with `--ui none`.
- Q: Package manager and pins? → A: npm; exact versions (`save-exact`), a
  committed `package-lock.json`, `npm ci` in CI, the Node LTS line in `.nvmrc` and
  `engines`. Versions come from the research note (date and SHA) and are listed in
  core `docs/tech.md`.
- Q: Reference slice? → A: A neutral `tasks` slice, always included in v0: a list
  and an add form with validation, covering the whole path – a Zod schema in
  `src/domain/`, an MSW handler in `src/mocks/handlers/`, a client in `src/api/`
  (fetch and schema parse), the feature in `src/features/tasks/`, shadcn components
  in `src/components/ui/`, a unit test and an e2e test with axe. Removing it is
  described in the stack's structure section; a skip flag comes later (F2.1). No
  OpenAPI: the contract comes at P3.
- Q: Tests and mocks? → A: Unit tests with Vitest, Testing Library and a DOM
  environment, MSW in Node. E2E with Playwright (Chromium) against the dev server
  with MSW in the browser; every page test ends with an axe scan for WCAG 2.1 AA
  tags, and any violation fails.
- Q: How strict are the token rules? → A: Outside `src/styles/`: an error for
  colour literals (hex, `rgb`, `hsl`, `oklch`) in TS/TSX, Tailwind arbitrary values
  (`bg-[#…]`, `p-[13px]`), classes not defined by the theme, and inline `style`
  values.
- Q: Import boundaries in `web/src`? → A: No imports between `features/*`;
  `domain` imports neither `features` nor `api`; `components/`, `lib/`, `domain/`,
  `api/` and `mocks/` import neither `features/` nor `app/`; `features/` do not
  import `app/`.
- Q: ADR scope? → A: One ADR-0024 "Product repository structure conventions": one
  subdirectory per stack (also with a single stack); shared `docs/`, `contracts/`,
  `specs/` at the root; `contracts/openapi.yaml` is the only canon
  (`specs/*/contracts/` is a feature's draft, merged into the canon in the same
  pull request); the `web/` layout and its import boundaries; the stack package
  contract (`directory`, `ui`, `file-classes`, `sections/`, `managed:`, `smoke:`);
  no overrides of common files (a path from two layers is always an error);
  binaries in plain git with the 25 MB limit, no Git LFS; the organisation
  `DESIGN.md` exported to `tokens.css`. The PR 5 ADR adds Impeccable.
- Q: A CI check for the contract canon? → A: Deferred to F1.6 PR 3/4 (the first
  `openapi.yaml` comes from `af-derive-model`, the constitution rule from the base
  preset). Now the rule is only in ADR-0024 and the stack's structure section.
- Q: Requirements? → A: New FR-13 (stack `react`: a `web/` app that installs from
  its lockfile and passes lint with import boundaries and token rules, unit tests
  and e2e with axe; verified by the core template smoke). FR-11 is unchanged.
- Q: How does core CI run the template smoke? → A: Job `Template smoke` runs init
  with `--ui web --stack react --skip-speckit` (Spec Kit is covered by
  `Init smoke`) into a temporary directory, then the stack's `smoke:` commands in
  `<target>/web` through `generator/stack_smoke.py`.
- Q: File classes of `react`? → A: `source: ["src/**", "e2e/**"]`, prefixed with
  `web/` by sync: the first real globs for the path-scoped policies (`errors`,
  `logging`).
- Q: A react policy? → A: None in this feature: the ESLint configuration is the
  enforcement; UI skills come with F1.6 PR 5 and F2.2.
- Q: Does the product `AGENTS.md` get a stack section? → A: No; it points to
  `docs/tech.md` for stack commands.

### Session 2026-11-30 (clarify)

- Q: Can products built from the template be used in corporations without licence
  problems? → A: A licence gate in the stack's lint checks the installed
  dependency tree: runtime dependencies (what reaches the bundle) only permissive
  licences (MIT, Apache-2.0, BSD-2-Clause, BSD-3-Clause, ISC, 0BSD, CC0-1.0);
  MPL-2.0 only in development dependencies (`@axe-core/playwright`, unmodified,
  ADR-0015); GPL, AGPL, SSPL or a missing licence is an error; exceptions are
  listed explicitly with a link to the evidence. Legal approval stays with each
  organisation's open-source policy; ADR-0024 records the gate.
- Q: What happens when the organisation `DESIGN.md` changes and `tokens.css` is
  stale? → A: The stack's lint fails with the command that fixes it (`npm run
  tokens`); a sync pull request (F2.3) stays red until the tokens are exported in
  the same pull request.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A maintainer creates a product with a web app that runs (Priority: P1)

A maintainer runs `factory init --product demo --ui web --stack react <dir>` and
gets a repository whose `web/` app installs from its lockfile, starts on mocks,
and passes lint, typecheck, unit tests, build and e2e with axe, with a reference
slice that agents can copy.

**Why this priority**: F1.11 starts the formula-maker prototype from this
template; without a runnable stack there is no P1.

**Independent Test**: init into an empty directory, then run the stack's smoke
commands in `web/`; all pass.

**Acceptance Scenarios**:

1. **Given** core with `stacks/react/`, **When** init runs with `--ui web --stack
   react`, **Then** `web/` holds the template, `.github/workflows/react.yml` and
   `.factory/design/DESIGN.md` are copied as managed files, and the profile lists
   `stacks: [react]`.
2. **Given** that product, **When** the smoke commands run in `web/`, **Then**
   install, lint, typecheck, unit tests, build and e2e (with axe) pass.
3. **Given** the slice, **When** a user opens the app, **Then** the task list is
   shown from the mock, and adding a task with an empty title shows a validation
   message while a valid title adds the task.
4. **Given** `--ui web` with no UI stack, or `--stack react` with `--ui none`,
   **When** init runs, **Then** it refuses and writes nothing.

### User Story 2 - The product documents its layout per stack (Priority: P1)

After init, `docs/tech.md` and `docs/structure.md` describe the root layout and,
for each stack, its tools, commands and directory layout, so an agent knows what
lives where without reading core.

**Why this priority**: agents read these files first; ADR-0022 gives them a
template only because they depend on the stack.

**Independent Test**: init with and without `react`; compare the two files.

**Acceptance Scenarios**:

1. **Given** init without stacks, **When** it finishes, **Then** both files hold
   only the common part.
2. **Given** init with `react`, **When** it finishes, **Then** each file ends with
   `## Stack react (`web/`)` followed by the stack's fragment.
3. **Given** a stack without `sections/tech.md` or `sections/structure.md`,
   **When** init runs with it, **Then** it refuses and writes nothing.

### User Story 3 - The template enforces boundaries and tokens (Priority: P1)

A developer or agent adding code to `web/src` gets a lint error when a feature
imports another feature, the domain imports a feature or the API client, shared
code imports a feature, or a component uses a raw colour, an arbitrary Tailwind
value, a class outside the theme or an inline style; the tokens file must match
the organisation's `DESIGN.md`.

**Why this priority**: ADR-0024 conventions without enforcement drift on the
first day of the prototype.

**Independent Test**: unit tests in core lint fixture files placed into a fresh
product and expect each rule to fire.

**Acceptance Scenarios**:

1. **Given** `src/features/a` importing `src/features/b`, **When** lint runs,
   **Then** it fails naming the boundary.
2. **Given** `className="bg-[#ff0000]"` or `const c = "#ff0000"` in a component,
   **When** lint runs, **Then** it fails.
3. **Given** a hand edit of `src/styles/tokens.css`, **When** lint runs, **Then**
   the token check fails, naming `npm run tokens`, until the file is exported
   again.
4. **Given** a runtime dependency with a licence outside the allow-list, **When**
   lint runs, **Then** the licence gate fails naming the package and licence.

### User Story 4 - Core CI keeps the template green (Priority: P2)

Every pull request in core runs `Template smoke`: init with `react` into a
temporary directory and the stack's smoke commands.

**Why this priority**: the template is consumed later by products; a broken
template must fail in core, not in a pilot.

**Independent Test**: the CI job on the feature's pull request.

**Acceptance Scenarios**:

1. **Given** a change that breaks the template's lint or tests, **When** CI runs,
   **Then** `Template smoke` fails.
2. **Given** a stack template that produces a path the common layer also produces,
   **When** init runs, **Then** it fails before writing (unit test).

### Edge Cases

- `--stack react` listed twice → refused (existing rule).
- A stack whose `managed:` target collides with a common managed file → refused
  (one path, two layers).
- A stack with `ui: true` and another UI stack in one product → allowed by init;
  their directories differ (no such second stack yet).
- The organisation `DESIGN.md` changes in core → the managed copy changes with
  product sync (F2.3); `tokens.css` must then be exported again, and lint says so.
- No network on the developer's machine → `npm ci` fails; init itself still works
  (it only copies files).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Core MUST contain `stacks/react/stack.yaml` with `schema`,
  `directory: web`, `ui: true`, `file-classes` (`source: ["src/**", "e2e/**"]`), a
  `managed:` list (`stacks/react/managed/ci.yml` → `.github/workflows/react.yml`,
  `design/DESIGN.md` → `.factory/design/DESIGN.md`) and a `smoke:` list of shell
  commands run in the stack's directory.
- **FR-002**: `stacks/react/template/` MUST be a runnable app: Vite, React,
  TypeScript, Zod 4, MSW, Tailwind CSS v4 with shadcn/ui (`components.json` with
  explicit aliases), Vitest with Testing Library, Playwright with axe; npm with
  exact versions, `.npmrc` `save-exact=true`, a committed `package-lock.json`,
  `.nvmrc` and `engines` with the Node LTS line.
- **FR-003**: The template MUST follow the ADR-0024 layout: `src/app/`,
  `src/features/<f>/`, `src/domain/`, `src/api/`, `src/mocks/` (`handlers/`,
  `browser.ts`, `node.ts`), `src/components/ui/`, `src/lib/`, `src/styles/`,
  `e2e/`; unit tests next to the code.
- **FR-004**: The template MUST contain the `tasks` reference slice of the
  clarifications, with one unit test and one e2e test that ends with an axe scan
  (WCAG 2.1 A and AA tags; any violation fails).
- **FR-005**: The ESLint configuration MUST enforce the import boundaries and the
  token rules of the clarifications; `npm run lint` MUST also fail when
  `src/styles/tokens.css` differs from the export of `.factory/design/DESIGN.md`
  (the path relative to `web/` is `../.factory/design/DESIGN.md`).
- **FR-005a**: `npm run lint` MUST include the licence gate of the clarifications
  over the installed dependency tree, with an explicit exception list.
- **FR-006**: Core MUST contain `design/DESIGN.md` in the google-labs-code/design.md
  format with colour names that shadcn/ui components use, passing the format's
  lint (including contrast).
- **FR-007**: Every stack MUST have `sections/tech.md` and `sections/structure.md`;
  the common template MUST have `docs/tech.md` and `docs/structure.md`; init MUST
  append each stack's fragments under `## Stack <name> (`<directory>/`)` in profile
  order and refuse when a fragment is missing.
- **FR-008**: Init MUST refuse `--ui web` without a stack declaring `ui: true`
  and a stack declaring `ui: true` with `--ui none`; it MUST copy each selected
  stack's `managed:` files, with a path produced twice being an error.
- **FR-009**: `generator/stack_smoke.py --stack <s> <target>` MUST run the stack's
  `smoke:` commands in `<target>/<directory>` and stop at the first failure.
- **FR-010**: Core CI MUST run job `Template smoke` (init with `--ui web --stack
  react --skip-speckit`, then `stack_smoke.py`), with Node from `.nvmrc` and
  Chromium for Playwright.
- **FR-011**: Generator tests MUST cover sections, the `ui` check, stack managed
  files, collisions, and `stack_smoke.py`; a unit test in the template MUST lint
  snippets that break each import-boundary and token rule and expect the rule to
  fire (it runs in the stack's unit tests, so in `Template smoke` and in products).
- **FR-012**: The register MUST add FR-13; ADR-0024 MUST be added as `proposed`
  with an index row; core `docs/tech.md` (pins with date and SHA), `docs/structure.md`
  and `AGENTS.md` (checks) MUST describe the stack, the design source and the new
  job.

### Key Entities

- **Stack package**: `stacks/<name>/` with `stack.yaml` (`schema`, `directory`,
  `ui`, `file-classes`, `managed`, `smoke`), `sections/` and `template/`.
- **Docs section**: a fragment of `tech.md` or `structure.md` owned by a stack and
  appended by init.
- **Organisation design source**: `design/DESIGN.md` in core, managed in products
  as `.factory/design/DESIGN.md`; tokens exported to `web/src/styles/tokens.css`.
- **Reference slice**: the `tasks` feature showing every layer of the template.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A product made by init with `react` passes all smoke commands
  (install, lint, typecheck, unit tests, build, e2e with axe) on a clean runner in
  under 10 minutes.
- **SC-002**: Each import-boundary and token rule has a fixture that makes lint
  fail, and the slice passes lint with zero warnings.
- **SC-003**: Generator tests cover every acceptance scenario of US1 (4), US2 and
  US4 (2) and pass; core's generated files are unchanged.
- **SC-004**: All checks listed in `AGENTS.md` pass on the branch, and the
  template smoke passes locally.

## Assumptions

- Tool versions come from the vault research note "Wersje narzędzi stacku react
  2026-11-30"; TypeScript is pinned to 6.0.3 because typescript-eslint 8.74.0 does
  not support TypeScript 7.
- `@axe-core/playwright` is MPL-2.0; as an unmodified development dependency it
  adds no obligation to product code; the licence gate keeps it out of runtime
  dependencies (ADR-0024). Legal approval is each organisation's.
- Products run the app only on mocks until P4; no backend, authentication or
  router beyond the slice in v0. Light theme only in v0.
- Updating the template's lockfile is manual in v0 (a follow-up for automation).
