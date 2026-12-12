# UI catalogue of the stack `react`

The organisation's UI components and blocks (FR-20, FR-23, ADR-0031, ADR-0032, ADR-0036):
shadcn/ui on Base UI in the style `base-rhea`, icons from `lucide-react`, motion from the
motion tokens. Products receive every file here through `factory init` in
`web/src/components/ui/` (components), `web/src/components/blocks/` (blocks) and
`web/src/styles/` (stylesheet) with a lock of their hashes (`.factory/ui.lock.json`);
products never change them. Only core changes the catalogue.

- `registry.json`: the catalogue in shadcn registry format: one item per component with a
  one-line description, its npm dependencies and its files. Init reads it, writes the files and
  generates the index for agents (`web/src/components/ui/README.md`) from the descriptions.
- `ui/`: the component files. `theme-provider.tsx`, `mode-toggle.tsx`, `motion.tsx`
  (`MotionProvider`, the open state of animated popups, `useMove`) and `labels.tsx` (the
  accessible names components set themselves, such as the sidebar rail or a toast's close
  button, provided in the product's locale by the app shell block) are written in core; the
  others come from the shadcn CLI, `use-mobile.ts` moved there from the CLI's `src/hooks/`.
  `NOTICE.md` is the shadcn/ui MIT notice.
- `blocks/`: compositions written in core (`registry:block`, target under
  `src/components/blocks/`; a multi-file block starts with its `index.ts(x)`): app shell,
  page, states, confirm dialog, navigation (the router adapters, ADR-0035), i18n (`en`, `pl`),
  data table, form page and sparkline (a grey trend line on the `chart` component, which wraps
  recharts), with their Vitest tests, which run in every product. Blocks
  import components only from `@/components/ui/*`, take every text from the dictionaries,
  and own the table, form, router and motion libraries (lint keeps them out of product
  code).
- `patches/`: unified diffs against the CLI output: `dialog.tsx`, `alert-dialog.tsx` and
  `sheet.tsx` animate with `motion`; `sidebar.tsx` and `toast.tsx` take their accessible names
  from `labels.tsx`.
- `styles/`: the organisation stylesheet (`globals.css`), the shadcn/ui variants and keyframes
  (`shadcn.css`, copied from the CLI package) and the generated `tokens.css` and `motion.ts`.
- `postprocess.py`: applies the patches, replaces the literal durations and easings of
  shadcn components with the motion tokens (`duration-instant|fast|surface`,
  `ease-standard|enter|exit`, the CSS springs `duration-spring-surface ease-spring-surface`
  for the sidebar and the toast), maps type sizes outside the scale, moves the `use-mobile`
  import and drops unused `React` imports; `--check` also fails on any literal left or a
  patch not applied (run by the generator tests).

## Add or upgrade components

Use the pinned CLI (`docs/tech.md`), in a scratch directory outside the repository:

1. `npx shadcn@4.23.1 init -t vite -b base -p rhea -n catalogue --no-monorepo -y`
2. In `catalogue/components.json` set `"iconLibrary": "lucide"` (the preset's default is
   another icon set).
3. `npx shadcn@4.23.1 add -y -o button badge card checkbox dialog dropdown-menu field input
   label select separator skeleton table textarea toast tooltip sidebar breadcrumb switch
   radio-group tabs alert-dialog empty spinner alert popover sheet avatar scroll-area collapsible
   input-group kbd toggle toggle-group pagination progress chart` plus any new item.
4. Copy `catalogue/src/components/ui/*.tsx` and `catalogue/src/hooks/use-mobile.ts` into `ui/`
   (never over the files written in core: `theme-provider.tsx`, `mode-toggle.tsx`,
   `motion.tsx`, `labels.tsx`), run `python3 stacks/react/catalogue/postprocess.py`, and read the `git diff`:
   an upgrade shows the upstream change; a new literal duration needs a new entry in
   `postprocess.py`. The script applies the patches in `patches/` first; a patch that no
   longer applies is re-created against the new CLI output (see "Patches"). Copy `catalogue/node_modules/shadcn/dist/tailwind.css` to
   `styles/shadcn.css` unchanged (products do not install the `shadcn` package: it carries
   the CLI and its dependencies).
5. Add or update the item in `registry.json` (name = file name, a description an agent can
   choose by, `dependencies`, `registryDependencies`), and pin new npm dependencies in
   `stacks/react/template/package.json` with a regenerated lockfile (`docs/tech.md`).
6. Run the generator tests and the Template smoke (`AGENTS.md`, Checks). Existing products get
   the change through product sync (F2.3) on a `sync/` branch.

A component a product needs and the catalogue lacks is requested from core (an issue in
ai-factory-core); it is never written in the product.

## Patches

`motion` animates dialogs, alert dialogs and sheets (spring in, exit curve out, centred
without transforms, nothing moved with reduced motion); the sidebar and the toast take the
accessible names they set themselves from `labels.tsx`, so they follow the product's locale.
The changes to those CLI files live in `patches/<file>.patch`. When a CLI upgrade changes such a file and its patch no longer
applies, `postprocess.py` says so: copy the new CLI file, apply the intended change by hand,
and write the patch again from the pristine CLI file:
`diff -u --label a/ui/<file> --label b/ui/<file> <cli copy> ui/<file> > patches/<file>.patch`.

## Add or change a block

Write the block in `blocks/` from catalogue components and the dictionaries (`blocks/i18n/`,
the same key in `en.ts` and `pl.ts`), with a Vitest test next to it; add a `registry:block`
item (title, a description an agent can choose by, `dependencies`, `registryDependencies`,
every file with its `target`); add its states to the showcase and the reference application
when it changes what a screen does; name it in `design/UX.md` where it implements a rule.
Then run the generator tests, `python3 -m unittest scripts/tests/test_design_rules.py` and
the Template smoke.
