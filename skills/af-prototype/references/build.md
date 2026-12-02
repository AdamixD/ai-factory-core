# Building a prototype user story

The layout and its rules are in `docs/structure.md` (section `Stack react`); the
`tasks` slice is the shape to copy. Lint enforces the import boundaries, the UI
catalogue and the design tokens.

## Order of stories

1. **Walking skeleton**: the app shell, navigation between the planned screens,
   and one flow end to end on mocks. It makes every later story a small addition.
2. **Must** stories by data dependency: what other data refers to comes first (a
   catalogue before the records that pick from it).
3. **Should** stories.

## Layer checklist per story

| Layer | File | What |
|---|---|---|
| Domain | `src/domain/<entity>.ts` | Zod schema and type; field names are GLOSSARY terms in English; constraints from the FR (limits, required fields, precision) |
| Mock | `src/mocks/handlers/<feature>.ts` (+ `handlers.ts`) | MSW handlers with realistic seed data from the sources (names, units, numbers the product owner will recognise); validation errors as the real API would return them |
| API client | `src/api/<feature>.ts` | `fetch` and `schema.parse` on every response |
| Feature | `src/features/<feature>/` | components and hooks composed from the UI catalogue (skill `af-ui`); no import from another feature |
| Composition | `src/app/` | routing and the shell; the only place that combines features |
| Unit test | next to the code | the rules of the FR (a sum that must equal 100 %, a limit) |
| End-to-end | `e2e/<feature>.spec.ts` | the story's flow as the product owner will click it; ends with `checkState` from `e2e/state.ts` (axe scan and screenshot) |
| Walkthrough | pull request description | one line: how to show the story ("open Formulas, add a phase, set 70 %…") |

## Rules

- Mocks are the API until P3: shape them as a plausible API (resources, ids,
  errors), because the data model is later derived from these schemas. They are
  not a contract: in P1 and P2 write no `specs/<feature>/contracts/` and no
  `contracts/openapi.yaml`, even when `/speckit-plan` offers a contracts step;
  the first contract comes from `af-derive-model` at P3.
- A value the product owner has not decided goes into the story's open questions,
  never silently into the mock.
- Quote source terms only in the UI text the product owner reads when the
  product is in their language; code, schemas and tests use the GLOSSARY's
  English terms.
