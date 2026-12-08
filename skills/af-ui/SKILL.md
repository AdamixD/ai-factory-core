---
name: af-ui
description: "Build or change screens in web/ from the blocks and components of the UI catalogue owned by ai-factory-core, following the UX standard, and turn a missing block, component, icon or token into a request to core. Use when writing or changing UI in a react product: a list or table, a form, a settings page, a dialog, navigation or routes, styling, colours, motion, or a component the catalogue lacks."
metadata:
  author: ai-factory-core
  scope: "provides:ui"
---

# af-ui

Every AI Factory application looks and behaves the same because its UI is **composed** from
one catalogue (core FR-20, core FR-23, core ADR-0031, core ADR-0032, core ADR-0036): blocks in
`web/src/components/blocks/`, components in `web/src/components/ui/`, tokens in
`web/src/styles/`, and the UX standard `.factory/design/UX.md`. Core owns all of them; the
product composes them. `npm run lint` and product CI reject any change to those files, any
primitive, motion, table, form or other UI library imported outside them, the router outside
`src/app/routes.tsx`, raw `<button>`, `<input>`, `<select>`, `<textarea>`, `<dialog>`, shadows
and any colour or size outside the tokens.

## Build a screen

1. **Read the index and the standard.** Open `web/src/components/ui/README.md` (blocks first,
   then components, each with its import path) and the rules of `.factory/design/UX.md` for
   the kind of screen. Map the screen to a block: a list of records → `DataTable`
   (`@/components/blocks/data-table`); a short list of one parent record (≤ 25 rows,
   optionally tick N rows for one action that opens a page) → `DataTable` `mode: "short"`; a create or edit form → `FormPage`; settings →
   `SettingsPage` (`@/components/blocks/form-page`); a page → `PageContainer`, `PageHeader`
   (`@/components/blocks/page`); empty, loading, error → `@/components/blocks/states` (a form or settings page loads with `FormPageLoading` from `@/components/blocks/form-page`);
   an irreversible action → `ConfirmDialog`. Components only fill what a block leaves to the
   product. Done when every part has a block or component, or is a gap (step 5).
2. **Route it.** Add the page to `src/app/routes.tsx` (the only file that imports the router):
   `createRoute` with `staticData: { title }`, and for a list `...routeSearch(<search>)` with
   the search made by `tableSearch({ filters: [...] })` in the feature. Features link and read
   the URL only through `@/components/blocks/navigation` (`Link`, `ButtonLink`, `useUrlState`,
   `useRouteParams`, `useNavigateTo`). Done when the page has a title and every link
   type-checks.
3. **Compose** in `src/features/<feature>/`, following the reference application
   (`src/features/tasks/`, `activity/`, `settings/`):
   - lists: columns from `textColumn`, `numberColumn`, `dateColumn`, `statusColumn` (every
     status with a label), `actionsColumn`; client mode up to 1,000 rows, otherwise
     `mode="server"` with a stable `fetchPage`; bulk actions that cannot be undone get
     `confirm`;
   - forms: a Zod schema of the form's text values, `FormSection` with `FormInput`,
     `FormSelect`, `FormRadioGroup`, `FormCheckbox`, `FormSwitch`, `FormTextarea`; mark
     optional fields `optional`; return `{ fieldErrors }` from `onSubmit` for errors of the API;
   - settings that outgrow one page (more than about five sections) become sub-pages, one
     route per group under `/settings`, each a `SettingsPage`;
   - one primary action per page in `PageHeader`; results reported with `toast.add(...)`;
   - product texts in the product's language; block texts come from the blocks;
   - styling with theme classes only (semantic colours, the type scale, spacing steps), icons
     from `lucide-react`; motion is the blocks' business.
   Done when the screen uses blocks, components and theme classes only.
4. **Check** in `web/`: `npm run lint`, `npm run typecheck`, `npm test`, `npm run e2e`. The
   e2e test imports `test`, `expect` and `checkState` from `./state` and ends every state of
   every acceptance scenario (empty, no results, invalid, error, dialog open) with
   `await checkState(page, "<state in words>")`: the helper scans it with axe and compares its
   screenshot with the baseline in light and dark mode (core spec 061, core ADR-0037). Never skip, focus
   or weaken a test, scan or screenshot yourself: lint fails. Locally the comparison is
   skipped; CI compares in the pinned Linux container. A screen that looks different needs new
   baselines in the same pull request: after CI fails, `npm run e2e:accept -- <run id>`
   (from the CI run's artefact), or `npm run e2e:update` where Docker is installed; look at
   the changed images before committing them. Done when all four pass with every state
   checked.
5. **Report a gap or a defect.** When the screen needs a block, component, variant, icon or
   token the catalogue lacks (a date picker, a combobox, a chart, a brand colour), or a
   catalogue part fails a check, stop that part and draft an issue for ai-factory-core: what
   the screen needs or what fails, the user story or requirement, and the closest block or
   component; typed Bug for a failing part or Task for a missing one, never a `bug` label,
   with a plain title (`gh issue create --repo <owner>/ai-factory-core --type Bug`, core
   `docs/runbooks/issue-types.md`). Use the closest part as it is until core adds or fixes it, mark a failing state
   in the e2e test with `test.fixme` and the link to the core issue in its title or the comment
   above it (lint rejects it without), and tell the user the draft is ready for the
   maintainer. Done when the draft names the need, the requirement and the closest part.

## When asked to change the look or the behaviour

Restyling a catalogue part, adding a colour, changing the font or changing how a block behaves
in one product ("make the button pink", "show errors in a popup") is a change for every
application: explain that the catalogue, the tokens and the UX standard are owned by core and
draft the request as in step 5. The files in `web/src/components/ui/`,
`web/src/components/blocks/`, `web/src/styles/`, `.factory/ui.lock.json` and
`.factory/design/` change only through product sync from core (core F2.3).
