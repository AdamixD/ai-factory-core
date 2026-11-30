---
name: af-ui
description: "Build or change screens in web/ by composing the UI catalogue owned by ai-factory-core, and turn a missing component, icon or token into a request to core. Use when writing or changing UI in a react product: a screen, a form, a table, a dialog, styling, colours, motion, or a component the catalogue lacks."
metadata:
  author: ai-factory-core
  scope: "stack:react"
---

# af-ui

Every AI Factory application looks and behaves the same because UI is **composed**
from one catalogue (FR-20, ADR-0031, ADR-0032): the components in
`web/src/components/ui/` and the organisation tokens in `web/src/styles/`. Core
owns both; the product composes them. `npm run lint` and product CI reject any
change to those files, any primitive, motion or other UI library imported outside
them, raw `<button>`, `<input>`, `<select>`, `<textarea>`, `<dialog>`, and any
colour or size outside the tokens.

## Build a screen

1. **Read the index.** Open `web/src/components/ui/README.md`: every component,
   its import path and what it is for. Map each part of the screen (table, form
   field, action, status, confirmation, notification, loading state) to a
   component. Done when every part has a component, or is a gap (step 4).
2. **Compose** in `src/features/<feature>/`, following the reference slice
   `src/features/tasks/` and the layers in `docs/structure.md`:
   - forms: `Field` with `FieldLabel`, the control, `FieldDescription` and
     `FieldError` (`data-invalid` on the field, `aria-invalid` on the control);
   - actions: `Button` (one `default` per view, others `outline` or `ghost`;
     `destructive` only for irreversible actions); row actions in `DropdownMenu`;
   - data: `Table` with numbers right-aligned and `tabular-nums`; status in
     `Badge` with a text label;
   - confirmations in `Dialog`; results in `toast.add(...)`; loading with
     `Skeleton`;
   - styling with theme classes only: semantic colours (`bg-muted`,
     `text-muted-foreground`, `text-destructive`…), the type scale `text-xs`,
     `text-sm`, `text-base`, `text-xl`, `text-2xl`, `text-3xl`, spacing steps,
     icons from `lucide-react`, motion with `duration-instant|fast|surface` and
     `ease-standard|enter|exit` on transform and opacity.
   Done when the screen uses catalogue components and theme classes only.
3. **Check** in `web/`: `npm run lint`, `npm run typecheck`, `npm test`,
   `npm run e2e`. The e2e test scans every state the screen shows (empty,
   invalid, filled, dialog open) with axe, in the light and dark projects.
   Done when all four pass with every state scanned.
4. **Report a gap or a defect.** When the screen needs a component, variant,
   icon or token the catalogue lacks (a date picker, a combobox, a "warning"
   badge, a brand colour), or when a catalogue component itself fails a check
   (an axe violation caused by its colours or markup, a visual bug), stop that
   part and draft an issue for ai-factory-core: what the screen needs or what
   fails, the user story or FR, and the closest catalogue component. Use the
   component as it is, with its own classes, until core fixes it, and keep the
   failing state in the e2e test marked with the issue (`test.fixme`). Tell the
   user the draft is ready for the maintainer. Done when the draft names the
   need or the failure, the requirement and the component.

## When asked to change the look

A request to restyle a catalogue component, add a colour or change the font in
one product ("make the button pink") is a change for every application: explain
that the catalogue and the tokens are owned by core and draft the request as in
step 4. The files in `web/src/components/ui/`, `web/src/styles/`,
`.factory/ui.lock.json` and `.factory/design/` change only through a `sync/`
branch from core.
