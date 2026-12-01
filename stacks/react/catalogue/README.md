# UI catalogue of the stack `react`

The organisation's UI components (FR-20, ADR-0031, ADR-0032): shadcn/ui on Base UI in the
style `base-rhea`, icons from `lucide-react`, motion from the motion tokens. Products receive
every file here through `factory init` in `web/src/components/ui/` (components) and
`web/src/styles/` (stylesheet) with a lock of their hashes
(`.factory/ui.lock.json`); products never change them. Only core changes the catalogue.

- `registry.json`: the catalogue in shadcn registry format: one item per component with a
  one-line description, its npm dependencies and its files. Init reads it, writes the files and
  generates the index for agents (`web/src/components/ui/README.md`) from the descriptions.
- `ui/`: the component files. `theme-provider.tsx` and `mode-toggle.tsx` are written in core;
  the others come from the shadcn CLI. `NOTICE.md` is the shadcn/ui MIT notice.
- `styles/`: the organisation stylesheet (`globals.css`), the shadcn/ui variants and keyframes
  (`shadcn.css`, copied from the CLI package) and the generated `tokens.css`.
- `postprocess.py`: replaces the literal durations and easings of shadcn components with the
  motion tokens (`duration-instant|fast|surface`, `ease-standard|enter|exit`); `--check` also
  fails on any literal left (run by the generator tests).

## Add or upgrade components

Use the pinned CLI (`docs/tech.md`), in a scratch directory outside the repository:

1. `npx shadcn@4.23.1 init -t vite -b base -p rhea -n catalogue --no-monorepo -y`
2. In `catalogue/components.json` set `"iconLibrary": "lucide"` (the preset's default is
   another icon set).
3. `npx shadcn@4.23.1 add -y -o button badge card checkbox dialog dropdown-menu field input
   label select separator skeleton table textarea toast tooltip sidebar breadcrumb switch
   radio-group tabs alert-dialog empty spinner alert popover sheet avatar scroll-area collapsible
   input-group kbd toggle toggle-group pagination` plus any new item.
4. Copy `catalogue/src/components/ui/*.tsx` and `catalogue/src/hooks/use-mobile.ts` into `ui/`
   (never over the files written in core: `theme-provider.tsx`, `mode-toggle.tsx`,
   `motion.tsx`), run `python3 stacks/react/catalogue/postprocess.py`, and read the `git diff`:
   an upgrade shows the upstream change; a new literal duration needs a new entry in
   `postprocess.py`. The script applies the motion patches in `patches/` first; a patch that no
   longer applies is re-created against the new CLI output (see "Motion patches"). Copy `catalogue/node_modules/shadcn/dist/tailwind.css` to
   `styles/shadcn.css` unchanged (products do not install the `shadcn` package: it carries
   the CLI and its dependencies).
5. Add or update the item in `registry.json` (name = file name, a description an agent can
   choose by, `dependencies`, `registryDependencies`), and pin new npm dependencies in
   `stacks/react/template/package.json` with a regenerated lockfile (`docs/tech.md`).
6. Run the generator tests and the Template smoke (`AGENTS.md`, Checks). Existing products get
   the change through product sync (F2.3) on a `sync/` branch.

A component a product needs and the catalogue lacks is requested from core (an issue in
ai-factory-core); it is never written in the product.
