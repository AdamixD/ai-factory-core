# Research: design system catalogue v1 (issue #63)

Pins, licences and the comparison of form engines and routers come from the vault notes
"Piny katalogu UI v1 – TanStack Table, motion, formularze 2026-12-01" and "TanStack-router"
(research-agent, 2026-12-01; every external fact there has a link, version, commit and date).
This file records what was checked by running the tools for the plan (2026-12-01, macOS arm64,
Node 26), in a scratch product made by `factory init` from this branch's base, outside the
repository.

## R1 New catalogue components from shadcn CLI 4.23.1 (`base-rhea`)

- `npx shadcn@4.23.1 add -y sidebar breadcrumb switch radio-group tabs alert-dialog empty spinner
  alert popover sheet avatar scroll-area collapsible input-group kbd toggle-group pagination`
  (declining overwrites of v0 files) adds 20 files (`toggle` comes with `toggle-group`) and
  `src/hooks/use-mobile.ts` (imported by `sidebar`). `package.json` is unchanged: every item
  uses `@base-ui/react`, `class-variance-authority`, `cn` and `lucide-react`, already pinned.
- `scroll-area.tsx` imports `React` without using it: `tsc -b` fails under the template's
  `noUnusedLocals`.
- `sidebar.tsx` imports `@/hooks/use-mobile`; the catalogue owns only `src/components/ui/`,
  `src/components/blocks/` and `src/styles/`.

**Decisions.** The authoring procedure adds the new names to the `add` command; `postprocess.py`
moves the hook to `src/components/ui/use-mobile.ts`, rewrites the import, and removes the
unused import, alongside its existing motion-token replacements.

## R2 TanStack Table 9.3.1

- API v9: `useTable({ features, columns, data, state, … })`; row models, sorting and filter
  functions are registered in `tableFeatures({ rowSortingFeature, sortedRowModel:
  createSortedRowModel(), sortFns: {…}, … })`; cells render with `<table.FlexRender cell={…} />`;
  `ColumnDef<typeof features, TData>`. A probe with sorting, column and global filtering,
  faceting (unique values), pagination, row selection and column visibility passes `tsc -b`
  (TypeScript 6.0.3, strict).
- Production build: the table code is 14.5 kB gzip in its own chunk.

## R3 TanStack Router 1.170.46

- Code-based routes (`createRootRoute`, `createRoute`, `createRouter`), `validateSearch` with a
  Zod 4 schema directly (Standard Schema; `@tanstack/zod-adapter` not needed),
  `search.middlewares: [stripSearchParams(defaults)]`, `staticData` typed through
  `StaticDataRouteOption`, `Register` for typed links: the probe passes `tsc -b`.
- Production build: router code 26.3 kB gzip. Runtime dependencies `@tanstack/router-core`,
  `@tanstack/history`, `@tanstack/react-store` (shared with Table: one copy, 0.11.4), `isbot`
  (Unlicense), `cookie-es`, `seroval`, `seroval-plugins` (MIT): the licence gate passes
  (492 packages).

## R4 `motion` 14.14.0 with Base UI

- `LazyMotion features={domMax} strict`, `MotionConfig reducedMotion="user"`, components from
  `motion/react-m`: the probe passes `tsc -b`. With `manualChunks` the motion code is 48.1 kB
  gzip in the production build (budget 55 kB, spec clarifications).
- Base UI `Dialog` with `Portal keepMounted` inside `AnimatePresence` and `Popup render={<m.div …/>}`:
  measured in Chromium, the popup animates opacity and scale on open, stays mounted while it
  animates out on close, then is removed; with `reducedMotion: "reduce"` only opacity changes
  (no transform).
- Motion writes the element's inline `transform`, so a popup centred with Tailwind translate
  classes loses its position: animated popups are centred without transforms.
- Base UI `Toast` positions and stacks toasts and handles swiping with its own transforms and
  CSS variables (`--toast-index`, `--toast-swipe-movement-*`); the shadcn sidebar collapses by a
  CSS width transition. Driving either with motion would replace those transforms or animate
  layout of the whole page.

**Decisions.** See plan decision 6 (where motion is used and where CSS stays).

## R5 react-hook-form 7.92.0 with `@hookform/resolvers` 7.0.10 and Zod 4

- `useForm({ resolver: zodResolver(schema), defaultValues })` with a Zod 4.6.7 schema passes
  `tsc -b`; `formState.isDirty`, `setError`, `setFocus` exist for the error summary, API errors
  and the save rule. Production build: 16.0 kB gzip.

## R6 Content licences for `UX.md`

- GOV.UK Design System content: Open Government Licence v3.0; attribution "Contains public
  sector information licensed under the Open Government Licence v3.0." with links to the licence
  and the pattern; no implied endorsement (vault note, research-agent).
- Carbon patterns: no content licence ("Copyright © 2026 IBM"): paraphrase in core's own words
  with a link only.
