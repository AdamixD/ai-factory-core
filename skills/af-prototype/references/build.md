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
| Domain | `src/domain/<entity>.ts` | Zod schema and type; field names are GLOSSARY terms in English; constraints from the FR (limits, required fields, precision); a fixed-precision decimal is a string with a pattern (below) |
| Invariant vectors | `tests/vectors/<invariant>.json` at the product root | one file per business rule the story implements, in the format of `tests/vectors/README.md`: `rules` cites its `BR-NN` or `FR-NN`, at least one valid and one invalid case, each invalid case breaking exactly one condition and naming its `errorCode` |
| Registry | `src/domain/invariants.ts` | one entry per vector file that wraps the domain export the app uses: `zodCheck(schema, codes)` or a function returning `{valid, errorCode}` |
| Mock | `src/mocks/handlers/<feature>.ts` (+ `handlers.ts`) | MSW handlers with realistic seed data from the sources (names, units, numbers the product owner will recognise); validation errors as the real API would return them, with the vector's `errorCode` as each error's `code` |
| API client | `src/api/<feature>.ts` | `fetch` and `schema.parse` on every response |
| Feature | `src/features/<feature>/` | components and hooks composed from the UI catalogue (skill `af-ui`); no import from another feature |
| Composition | `src/app/` | routing and the shell; the only place that combines features |
| Unit test | next to the code | computations (a total and its status), hooks and components; a business rule's cases go into its vector, never here |
| End-to-end | `e2e/<feature>.spec.ts` | the story's flow as the product owner will click it; ends with `checkState` from `e2e/state.ts` (axe scan and screenshot); once the sample data carry dates, `e2e/clock.ts` holds a time after their last event, so an action in a test is dated after the records it acts on |
| Walkthrough | pull request description | one line: how to show the story ("open Formulas, add a phase, set 70 %…") |

## Invariant vectors (core FR-29, core ADR-0016)

The prototype writes the vectors that the backend must pass at P4, so they are the domain's
memory beyond this stack:

- **One rule, one file, one home.** Each business rule in `src/domain/` gets
  `tests/vectors/<invariant>.json` (kebab-case, equal to the file name). Its cases live only
  there: when the domain already has unit-test cases for a rule (an `it.each` of limits),
  move them into the vector and delete them from the test. A new case of a rule goes into
  the vector.
- **Codes, not messages.** An invalid case names a stable kebab-case `errorCode`
  (`share-too-many-decimals`); the message the product owner reads stays in the schema or
  the UI and may change. A `refine` sets its code with `params: { code: "<code>" }`; a
  built-in check (`min`, `max`, `regex`, `int`) gets its code from the entry's map, keyed by
  the Zod issue code (`too_small`, `too_big`, `invalid_format`, `invalid_type`).
- **One condition per invalid case** (`"0"` for "not positive", `"12.3456"` for "too many
  decimals", never `"-1.2345"`), so the expected code does not depend on the order of the
  checks in another language.
- **The registry only wraps.** `src/domain/invariants.ts` maps the name to the same schema
  or function the app uses; it never re-implements the rule.
- **Decimals as strings.** A value with a fixed precision (a share with three decimals, a
  price) is `z.string().regex(...)` in the domain, with the pattern of core ADR-0051 (for
  0–100 with three places `^(100(\.0{1,3})?|[0-9]{1,2}(\.[0-9]{1,3})?)$`); vector inputs
  are strings too. The form converts the user's `2,5` to `"2.5"`; sums and comparisons
  convert to integers in the smallest unit (thousandths), never to floats. Integers and
  plain measurements stay numbers.
- **Inputs are what the rule sees:** a single value for a field rule, an object for a rule
  over several fields or lines (a total of 100 %, at most once per phase).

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
