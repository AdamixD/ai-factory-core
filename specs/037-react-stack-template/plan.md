# Implementation Plan: Stack `react`, per-stack docs sections and the template smoke

**Branch**: `feat/37-react-stack-template` | **Date**: 2026-11-30 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/037-react-stack-template/spec.md`

## Summary

Add the first real stack package `stacks/react/` (directory `web`, a runnable Vite
+ React + TypeScript template with Zod 4, MSW, Tailwind CSS v4, shadcn/ui, Vitest
and Playwright with axe, a `tasks` reference slice, ESLint import boundaries,
token rules, a tokens check and a licence gate), the organisation design source
`design/DESIGN.md`, per-stack `docs/` sections assembled by `factory init`, the
`ui` check and per-stack managed files in init, `generator/stack_smoke.py` and the
core CI job `Template smoke`. Record ADR-0024 (product repository structure
conventions) and FR-13.

## Technical Context

**Language/Version**: generator: Python 3.11+; template: TypeScript 6.0.3 on
Node.js 26 LTS (26.13.1, npm 11.20.0)

**Primary Dependencies**: generator: PyYAML 6.0.4, skills-ref 0.1.1 (PEP 723);
template: exact pins in [research.md](research.md) (Vite 8.4.0, React 19.3.1,
Zod 4.6.7, MSW 3.0.8, Tailwind CSS 4.3.5, shadcn 4.23.1, Vitest 5.1.2,
Playwright 1.65.1, `@axe-core/playwright` 4.14.1, ESLint 10.16.0,
typescript-eslint 8.74.0, eslint-plugin-import-x 4.18.1,
eslint-plugin-better-tailwindcss 4.11.0, `@google/design.md` 0.4.0)

**Storage**: files; the slice keeps tasks in the mock's memory

**Testing**: `unittest` in `generator/tests` (fixture core, offline); in the
template: Vitest (unit, including a test of the lint rules through the ESLint
API) and Playwright with axe; CI job `Template smoke` with network

**Target Platform**: macOS and Linux (CI `ubuntu-latest`, Node from `.nvmrc`)

**Project Type**: command-line tools in core plus a web application template

**Performance Goals**: template smoke under 10 minutes on a clean runner (SC-001)

**Constraints**: init validates everything before writing; the template installs
only from its lockfile; no network at runtime of the app (MSW only)

**Scale/Scope**: one stack, one slice; the stack package contract must fit the
next stacks (F2.1: `fastapi`, `node`)

## Constitution Check

| Principle | Status |
|---|---|
| I. Spec-driven, built with itself | Pass – full path; init gives products the stack |
| II. Specs are history, `docs/` is living state | Pass – `docs/tech.md`, `docs/structure.md`, `AGENTS.md`, register and ADR index in this PR |
| III. Stable identifiers | Pass – FR-13 and ADR-0024 appended with the next free IDs |
| IV. No fork of Spec Kit | Pass – nothing under `.specify/` changes |
| V. One source, two agents | Pass – no agent-specific files in the stack; docs sections are plain Markdown |
| VI. Guardrails are checks | Pass – boundaries, tokens and licences are lint errors, covered by a lint-rule test and the template smoke |
| VII. Decisions are recorded | Pass – ADR-0024 (proposed) |
| VIII. English, attributed, reviewable | Pass – template and docs in English |

## Design

### Stack package contract (ADR-0024)

```text
stacks/react/
├── stack.yaml          schema, directory: web, ui: true, file-classes,
│                       managed (product path from core path), smoke (commands)
├── sections/
│   ├── tech.md         appended to the product's docs/tech.md
│   └── structure.md    appended to the product's docs/structure.md
├── managed/ci.yml      product workflow `.github/workflows/react.yml`
└── template/           copied once to web/
```

- `profile.py` gets a `read_stack(core, name, errors)` returning `directory`, `ui`,
  `managed`, `smoke` (validated: `ui` boolean, default false; `managed` entries
  `{from, to}`; `smoke` a list of strings). Sync keeps reading only
  `file-classes` and `directory`.
- `init.plan()`:
  - `ui` check after stacks resolve: `--ui web` needs a selected stack with
    `ui: true`; such a stack with `--ui none` is refused;
  - managed files of each selected stack go through `Plan.add` with layer
    `managed <from>` after the common ones (a duplicate product path is the
    existing collision error);
  - sections: the common template must contain `docs/tech.md` and
    `docs/structure.md`; for each selected stack in profile order, read
    `sections/tech.md` and `sections/structure.md` (missing = error) and append
    `\n## Stack <name> (`<directory>/`)\n\n<fragment>` to the planned content of
    the common file. No stacks → the common files unchanged.
- `generator/stack_smoke.py` (PEP 723, PyYAML): `--stack <s> <product>`; reads
  core `stacks/<s>/stack.yaml`, runs each `smoke` command with `bash -c` in
  `<product>/<directory>`, prints it, stops at the first non-zero exit (exit 1);
  exit 64 for usage. Logic in `factory/smoke.py` for tests.

### Common layer changes

`stacks/common/template/docs/tech.md` and `docs/structure.md`: the common part
(root layout: `docs/`, `contracts/` – `openapi.yaml` the only canon, `specs/`,
`.factory/` with `design/DESIGN.md`, managed files; per-stack sections follow).
Product `AGENTS.md` "Read first" names `docs/tech.md` and `docs/structure.md`
(stack commands are there).

### Organisation design source

`design/DESIGN.md` (core, owned by maintainers; lint clean with `designmd lint`):
colour names follow shadcn/ui (`background`, `foreground`, `primary`, …,
`border`, `input`, `ring`), typography `body`/`heading`/`label` (sizes and
weights; the stylesheet sets the system font stack), `rounded` and numeric
`spacing` steps, components
referencing every colour. Managed into products as `.factory/design/DESIGN.md`
through the react stack's `managed:` (only UI products need it).

### Template `web/`

```text
web/
├── package.json  package-lock.json  .npmrc (save-exact)  .nvmrc (26)
├── index.html  vite.config.ts  vitest.config.ts  playwright.config.ts
├── tsconfig.json  tsconfig.app.json  tsconfig.node.json  components.json
├── eslint.config.js            boundaries, tokens, react, typescript
├── eslint.rules.test.ts        lints in-memory snippets, expects each rule to fire
├── scripts/check-tokens.mjs    tokens.css == export of ../.factory/design/DESIGN.md
├── scripts/check-licenses.mjs  licence gate over package-lock.json
├── public/mockServiceWorker.js generated by msw init (committed)
├── e2e/tasks.spec.ts           slice flow + axe (WCAG 2.1 A/AA tags)
└── src/
    ├── main.tsx  app/App.tsx                     composition only
    ├── styles/tokens.css  styles/globals.css     tokens (exported) + Tailwind, shadcn base
    ├── domain/task.ts                            Zod schema + types
    ├── api/tasks.ts                              fetch + schema parse
    ├── mocks/handlers/tasks.ts  handlers.ts  browser.ts  node.ts
    ├── features/tasks/  TaskList.tsx  AddTaskForm.tsx  TasksPage.tsx (+ test)
    ├── components/ui/   button, input, label, card (shadcn, committed; `cn` from the
    │                    shadcn `cn` package, which shadcn 4.23 writes instead of lib/utils)
    └── test/setup.ts    jest-dom, MSW server
```

- Scripts: `dev` (Vite; MSW on unless `VITE_API_MOCKING=disabled`), `build`
  (`tsc -b && vite build`), `typecheck`, `test` (`vitest run`), `e2e`
  (`playwright test`, `webServer` = `npm run dev` on a fixed port), `lint`
  (`eslint . --max-warnings=0 && node scripts/check-tokens.mjs && node
  scripts/check-licenses.mjs`), `tokens` (export into `src/styles/tokens.css` with
  a generated-file header).
- Import boundaries: `import-x/no-restricted-paths` zones (spec clarifications),
  one zone per feature generated from `src/features/*` directories at config
  load, plus `import-x/no-cycle`; TypeScript resolver for `@/` aliases.
- Token rules: `better-tailwindcss/no-unknown-classes` (entry point
  `src/styles/globals.css`) and `no-restricted-classes` for arbitrary values;
  `no-restricted-syntax` for colour literals (hex, `rgb(`, `hsl(`, `oklch(`) and
  JSX `style` attributes; `src/styles/**` and config files are exempt.
- Licence gate: reads `package-lock.json` (`packages[*].license`, `dev` flag);
  runtime allow-list MIT, Apache-2.0, BSD-2-Clause, BSD-3-Clause, ISC, 0BSD,
  CC0-1.0 (SPDX expressions with `OR` pass if one side is allowed); development
  dependencies may also be MPL-2.0 and data licences CC-BY-4.0 (browser data
  packages); a missing licence or anything else fails; `EXCEPTIONS` maps a
  package to a licence with an evidence URL (`@google/design.md` → Apache-2.0,
  its repository LICENSE).
- MSW 3: `setupWorker` in the browser, `setupServer` in Vitest; unhandled
  requests fail tests.

### Product CI and core CI

- `stacks/react/managed/ci.yml` → `.github/workflows/react.yml`: job `Web`
  (checkout, setup-node from `web/.nvmrc` with npm cache, the smoke commands).
- Core `ci.yml` job `Template smoke`: setup-uv, setup-node
  (`stacks/react/template/.nvmrc`), `uv run generator/factory_init.py --product
  smoke --ui web --stack react --skip-speckit $RUNNER_TEMP/react-smoke`, then
  `uv run generator/stack_smoke.py --stack react $RUNNER_TEMP/react-smoke`.
- Action pins: `actions/setup-node@949feb2413d6458794dcd2491c4babbbce0c15c1 # v7.1.0`.

### Docs and records

- ADR-0024 "Product repository structure conventions" (proposed), FR-13 row.
- Core `docs/tech.md`: stack `react` row, pins with date and SHA, `Template
  smoke`, licence gate; `docs/structure.md`: `design/`, `stacks/react/`,
  `stack_smoke.py`; `AGENTS.md`: the template smoke command.

## Project Structure

### Documentation (this feature)

```text
specs/037-react-stack-template/
├── spec.md  plan.md  research.md  tasks.md
└── checklists/requirements.md
```

### Source Code (repository root)

```text
design/DESIGN.md
stacks/common/template/docs/{tech,structure}.md   (new)
stacks/common/template/AGENTS.md                   (read-first line)
stacks/react/{stack.yaml,sections/,managed/ci.yml,template/}
generator/factory/{profile.py,init.py,smoke.py}
generator/stack_smoke.py
generator/tests/{test_init.py,test_smoke.py}
.github/workflows/ci.yml                           (job Template smoke)
docs/{tech.md,structure.md,requirements/requirements.md,adr/}
AGENTS.md
```

**Structure Decision**: the template is a standalone npm project under
`stacks/react/template/`; core does not run Node outside the template smoke.

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|---|---|---|
| Node toolchain in core CI | the template must be proven runnable | a template checked only by file lists breaks silently in the first product |
| Lint-rule test inside the template | products keep the proof that their config enforces the boundaries | a core-only fixture test would not travel with the product |
