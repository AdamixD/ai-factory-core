---
status: accepted
date: 2026-11-30
decision-date: 2026-11-30
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0024 Product repository structure conventions – one directory per stack, one API canon, enforced boundaries

## Context and Problem Statement
`factory init` (FR-11, ADR-0022) creates product repositories from a common layer
and stack packages. The first real stack, `react` (FR-13, roadmap F1.6 PR 2),
fixes the layout every later stack (`fastapi`, `node`, F2.1) and every agent will
follow. A review of community conventions (vault "Konwencje struktury repozytoriów
produktów 2026-11-30": bulletproof-react, shadcn/ui, MSW, Playwright, Spec Kit,
Zalando API guidelines, copier, Backstage) found the planned layout mostly
conventional, with four corrections: import boundaries, the collision between
Spec Kit's `specs/<feature>/contracts/` and a root contract, deliberate overrides
between layers, and binaries without Git LFS.

Where does each stack live in a product, what does a stack package contain, which
API file is canonical, and which conventions are enforced rather than described?

## Decision Drivers
- One layout for products with one or several stacks (a UI and an API).
- Agents find shared knowledge (`docs/`, `contracts/`, `specs/`) in one place.
- Conventions that drift on the first day of a prototype must be checks.
- Products must be usable in organisations with an open-source licence policy.
- Stack packages are copied, not generated: their contract must stay small.

## Considered Options
1. One subdirectory per stack, also with a single stack; shared files at the root;
   a small stack package contract; boundaries, tokens and licences enforced by the
   stack's lint
2. A single stack at the root, subdirectories only for multi-stack products
3. A monorepo tool (workspaces, Nx) with packages per stack

## Decision Outcome
Chosen option: "1", because a product that adds an API later does not move its UI,
and the same paths hold for every product.

- **Layout.** Each stack lives in its `directory` (`web/` for `react`); `docs/`,
  `contracts/`, `specs/`, `.factory/`, `.github/` and `scripts/` stay at the root. A
  stack writes outside its directory only its managed workflow.
- **API canon.** `contracts/openapi.yaml` is the only canonical API description.
  `specs/<feature>/contracts/` holds a feature's draft; the pull request that
  merges the feature updates `contracts/openapi.yaml`. The CI check for this rule
  comes with the first contract (`af-derive-model`, F1.6 PR 3) and the
  constitution rule with the base preset (F1.6 PR 4).
- **Stack package contract.** `stacks/<name>/stack.yaml`: `schema`, `directory`,
  `ui` (a user interface; init refuses `--ui web` without one and one with
  `--ui none`), `file-classes`, `managed` (core path → product path, copied by
  init until product sync, F2.3), `smoke` (commands run in the directory by
  `generator/stack_smoke.py`, core CI `Template smoke`, and the stack's product
  workflow). `sections/tech.md` and `sections/structure.md` are appended by init
  to the common `docs/tech.md` and `docs/structure.md` under
  `## Stack <name> (`<directory>/`)`. `template/` is copied once to the directory.
- **No overrides.** A path produced by two layers (common, stacks, managed files) is
  always an error; stacks extend documents by sections, never by replacing a file.
- **Web layout** (`react`): `src/app/` (composition), `src/features/<f>/`,
  `src/domain/` (Zod schemas shared by the API client, mocks and tests),
  `src/api/`, `src/mocks/` (MSW), `src/components/ui/` (shadcn/ui), `src/styles/`,
  `e2e/`; unit tests next to the code. `src/domain/` deviates from bulletproof-react
  (schemas per feature) on purpose: the schema is shared by four consumers.
- **Import boundaries** (ESLint, `eslint-plugin-import-x`): no imports between
  features; `domain/` imports neither `features/`, `api/` nor `app/`; shared
  directories import neither `features/` nor `app/`; features do not import
  `app/`.
- **Design tokens.** The organisation's `design/DESIGN.md` (google-labs-code/design.md
  format, colour names of shadcn/ui) is managed into UI products as
  `.factory/design/DESIGN.md`; the stack exports it to `src/styles/tokens.css`
  (Tailwind CSS v4 `@theme`, the default palette removed). Lint fails on a stale
  export, colour literals, arbitrary values outside the shadcn kit, classes outside
  the theme and inline styles. The product's own `DESIGN.md` at the root and
  Impeccable come with F1.6 PR 5 (extends ADR-0015).
- **Accessibility.** Every end-to-end page test ends with an axe scan for WCAG 2.1
  A and AA; any violation fails.
- **Licences.** The stack's lint checks every package in the lockfile: runtime
  dependencies only MIT, MIT-0, Apache-2.0, BSD-2/3-Clause, ISC, 0BSD, CC0-1.0,
  BlueOak-1.0.0 or Unlicense; development dependencies also MPL-2.0 (the
  unmodified `@axe-core/playwright`, ADR-0015), CC-BY-4.0 and Python-2.0; anything
  else or a missing licence fails; exceptions are listed per `name@version` with
  evidence. Approval for a given organisation stays with its legal policy.
- **Binaries** stay in plain git; source materials are limited to 25 MB per file
  (CI `Sources`, ADR-0023); no Git LFS (it does not work with GitHub template
  repositories and needs quota).
- **Versions** are exact (`save-exact`, committed lockfile, Node from `.nvmrc`),
  pinned from a research note with date and commit SHA (`docs/tech.md`).

### Consequences
- Good: adding a stack to a product is a new directory, never a move.
- Good: the conventions agents most often break are lint errors with a test that
  proves each rule fires; the test travels with the product.
- Good: a broken template fails in core (`Template smoke`), not in a pilot.
- Bad: single-stack products carry one directory level more than create-vite.
- Bad: core CI needs Node and a browser; the template's lockfile must be updated
  by hand until dependency automation exists.
- Bad: `@google/design.md` is an `alpha` format; a format change is a pin change.
- Bad: the cross-feature rule lists features at configuration load; a feature
  directory created during a lint run is not covered until the next run.

### Confirmation
- `generator/tests/test_init.py` (sections, `ui` check, stack managed files,
  collisions) and `test_smoke.py`.
- CI `Template smoke`: init with `react`, then install, lint (boundaries, tokens,
  licences), typecheck, unit tests including `eslint.rules.test.ts`, build and
  end-to-end with axe.
- Review: a new stack package ships `stack.yaml`, `sections/`, `template/` and a
  smoke list.

## Pros and Cons of the Options

### 1. One directory per stack
- Good: stable paths; shared knowledge at the root; multi-stack without migration.
- Bad: an extra directory level for single-stack products.

### 2. Single stack at the root
- Good: the familiar create-vite layout.
- Bad: adding an API moves every UI file and breaks globs, workflows and docs.

### 3. Monorepo tool
- Good: shared dependency management and task orchestration.
- Bad: a second build system for agents to learn; little value with one or two
  stacks; ties stacks of different languages to one tool.

## More Information
- Related: FR-11, FR-13; ADR-0011, ADR-0015, ADR-0016, ADR-0022, ADR-0023;
  roadmap F1.6 (PR 2 of 5), F2.1, F2.3.
- Reviews: vault "Konwencje struktury repozytoriów produktów 2026-11-30"
  (corrections 1–4), "Wersje narzędzi stacku react 2026-11-30" (pins).
