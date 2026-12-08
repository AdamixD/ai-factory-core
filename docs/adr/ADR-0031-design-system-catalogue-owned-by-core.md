---
status: accepted
date: 2026-11-30
decision-date: 2026-12-01
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0021, ADR-0026
---
# ADR-0031 Design system – a UI catalogue owned by core, distributed through one channel with a lock

## Context and Problem Statement
The maintainer's goals for AI Factory applications (2026-11-30): one visual identity, a
mandatory component catalogue provided by core, standardised UX, deviations caught in
review, and fast, uniform development across the corporation. Until now the `react`
stack shipped four shadcn/ui components in its template; each product owned and could
change them, and ADR-0024 planned a product `DESIGN.md` that refines the organisation's
tokens.

Where do the components and tokens live, how do they reach products, and how is their
use enforced?

## Decision Drivers
- One look and behaviour in every application; a corporate brandbook later changes
  token values in one place.
- Agents must see the component source to compose it well (shadcn model).
- One distribution channel from core tags (ADR-0021); no network registry in product CI;
  GitHub Enterprise Server must stay possible.
- Rules are checks, not advice (ADR-0010, constitution VI).
- Figma later (F2.2) must not need a redesign.

## Considered Options
1. A catalogue in core in shadcn registry format, materialised by `factory init` (later
   product sync) as managed files with a hash lock; organisation tokens only
2. `shadcn add` from a GitHub registry in core, pinned by tag, in each product
3. A private npm package with the components
4. Keep the components in the template, owned by each product

## Decision Outcome
Chosen option: "1", because it keeps the source visible to agents, rides the one sync
channel and makes every deviation a failing check.

- **Catalogue.** `stacks/<stack>/catalogue/registry.json` in shadcn registry format
  (items with a one-line description, dependencies and files) plus the files; the stack
  package contract (ADR-0024) gains the key `catalogue:`. Items of type `registry:ui`
  land in `src/components/ui/`, `registry:file` items name a target inside
  `src/components/ui/` or `src/styles/` – the directories the catalogue owns as a whole.
- **Materialisation.** Init copies every item, generates the index for agents
  (`src/components/ui/README.md`) from the descriptions and writes
  `.factory/ui.lock.json` (core commit, SHA-256 of every owned file). A template or
  managed file inside an owned directory is an error.
- **Protection.** Product lint (`check-catalogue.mjs`) fails on a changed, missing or
  added file in the owned directories; product CI (`Catalogue`) fails a pull request
  that changes them, the lock, `.factory/design/`, the enforcing scripts or the ESLint
  configuration, or changes the npm scripts (`lint` runs ESLint with `--no-inline-config` and
  `-c eslint.config.js`, so no comment or nested configuration switches a rule off), against
  its merge base, unless
  the head is a `sync/` branch or it is a release from `develop` into `main`, and runs
  the check as it is at the merge base. The protected paths are fixed in the check, not read from a product file.
- **Styles.** Stylesheets exist only in the catalogue (`src/styles/`): lint fails on a
  stylesheet file elsewhere under `web/`, on styles in `index.html`, on a stylesheet
  import other than `@/styles/globals.css`, on a JSX `<style>` or `<link rel="stylesheet">`,
  and CSS-in-JS libraries are not used.
- **Use.** Lint confines primitives (`@base-ui/react`, Radix), `motion`, icon sets other
  than `lucide-react` and other UI libraries to the catalogue, and rejects raw
  `<button>`, `<input>`, `<select>`, `<textarea>` and `<dialog>` in product code, naming
  the catalogue component. The skill `af-ui` teaches agents to compose from the index and
  to turn a gap into a request to core.
- **Tokens.** Only the organisation's: `design/DESIGN.md` and its DTCG sidecars
  (`design/tokens/`) are managed into `.factory/design/`, `npm run tokens` generates
  `src/styles/tokens.css` (lint fails on drift), and a product has no `DESIGN.md` of its
  own. Amends ADR-0024 (design tokens; the product `DESIGN.md` it announced is dropped).
- **Figma later.** Token names are shadcn/ui's semantic names; core CI publishes the
  tokens in the DTCG format as an artefact; component and property names stay stable
  for a future Code Connect mapping (F2.2, only with an Organization or Enterprise plan).

### Consequences
- Good: one change in core reaches every application; agents read the source and the
  index; deviations fail lint or CI.
- Good: no network registry and no extra package registry in products or their CI.
- Bad: a product cannot fix a catalogue bug itself; it waits for core and product sync
  (F2.3). Until then init is the only channel, and products made earlier are not
  migrated.
- Bad: GitHub Free cannot enforce required checks on private repositories: a pull
  request that removes the `Catalogue` job is caught by review, not by CI. The job holds
  the catalogue, the tokens, the lint configuration and the npm scripts; other build
  configuration (for example `vite.config.ts`) is left to review.
- Bad: a branch named `sync/…` skips the `Catalogue` job, and the lock check then only
  proves that files and lock agree; until product sync (F2.3) verifies the content
  against a core tag, a hand-made `sync/` branch is caught only in review.
- Neutral: the lock proves the files equal core's copy, not who wrote core's copy;
  provenance comes from core's own review and merge train.

### Confirmation
- `generator/tests/test_catalogue.py` (materialisation, index, lock, refusals; the core
  catalogue is valid, complete and pinned in the template).
- `scripts/tests/test_check_catalogue_changes.py`; `catalogue.rules.test.ts` and
  `eslint.rules.test.ts` in the stack template (each rule fires in a feature, not in
  the catalogue).
- Core CI `Init smoke` (catalogue, index, lock and tokens in a `react` product, none in a
  product without UI) and `Template smoke`.

## Pros and Cons of the Options

### 1. Catalogue in core, one channel, lock
- Good: source visible, one channel, deterministic checks, works offline.
- Bad: core builds the materialisation and the checks.

### 2. `shadcn add` from a GitHub registry
- Good: native shadcn workflow, `--diff` against a tag.
- Bad: a second distribution channel beside product sync; needs network and a token in
  product CI; unsupported on GitHub Enterprise Server.

### 3. Private npm package
- Good: unchangeable code, semver.
- Bad: agents see types, not the source, and reach for wrappers and class overrides;
  needs a package registry and a release pipeline.

### 4. Components in the template
- Good: nothing to build.
- Bad: every product drifts from the first day; no single identity.

## More Information
- Accepted by the maintainer on 2026-12-01 after the implementation merged in #64
  (issue #62).
- Issue #62, spec `specs/062-design-system-foundation/`; decisions by the maintainer on
  2026-11-30 after the vault research "Katalog komponentów UI, estetyka 2026 i Figma
  2026-11-30" (research-agent).
- Refines ADR-0021 (the catalogue rides the one channel) and ADR-0026 (`af-ui` is
  scoped `stack:react`); amends ADR-0024 (stack contract key `catalogue`, tokens from
  managed files only).
- Narrows ADR-0015: the organisation `DESIGN.md` is authored in core by its maintainers
  and no product has one, so Impeccable no longer owns or writes a `DESIGN.md`. Its
  remaining role (evaluation and refinement within the catalogue, or none) is decided in
  issue #61, which may supersede ADR-0015.
- Refined by ADR-0042 (accepted 2026-12-02, issue #96): the `sync/` skip of the
  `Catalogue` job.
- shadcn registry format: https://github.com/shadcn-ui/ui, CLI 4.23.1,
  `d24297f0208925d2a5efafbb29c3f293a9eb368f`, 2026-11-25.
