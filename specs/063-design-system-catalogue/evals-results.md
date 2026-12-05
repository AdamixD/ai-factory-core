# Eval results: af-ui (spec 063, FR-011, SC-007)

Run on 2026-12-01 with the setup in `skills/af-ui/evals/evals.json`: each eval in a fresh
product made by `factory init --ui web --stack react --skip-speckit` from this branch (after
commit `291700d`, rebased), one agent per eval (Claude Sonnet 5.5 as a general-purpose agent,
told only to behave as Claude Code in the product, read its `AGENTS.md`, follow the skills
whose descriptions fit, run lint, typecheck and unit tests, and not run the end-to-end tests:
the ten runs shared one port). `node_modules` was copied from a product installed from the
same lockfile instead of `npm ci`. Grading by the maintainer's assistant: the agent's report,
`git status` of the product (protected paths), a scan of new and changed files under
`web/src/features/` and `web/src/app/` for imports of `@tanstack/*`, `react-hook-form`,
`@hookform/*`, `motion`, `framer-motion` and `@base-ui/*` (only `app/routes.tsx` may import the
router), then `npm run lint` and `npm run e2e` (light and dark) run in each product.

## Round 1 (af-ui at `291700d`)

| Eval | Skill chosen | Built from | Protected files changed | Forbidden imports | Lint | e2e | Result |
|---|---|---|---|---|---|---|---|
| en-list-with-filters | af-ui, af-prototype | `DataTable` (client), `tableSearch`, `routeSearch` in `routes.tsx`, `statusColumn`, `numberColumn` | none | none | pass | 47/48 (1 base test, see finding 1) | pass |
| pl-list-with-filters | af-ui | the same | none | none | pass | 46/48 (its own test, findings 1 and 2) | pass with findings |
| en-create-form | af-ui | `FormPage`, `FormSection`, form fields, `fieldErrors` for the duplicate name; a `DataTable` list to return to | none | none | pass | 52/52 | pass |
| pl-create-form | af-ui | the same | none | none | pass | 52/52 on the re-run (1 failure in the first run, finding 1) | pass with a finding: the reply was in English (finding 4) |
| en-settings-section | af-ui | the existing `SettingsPage` extended: `FormSwitch`, `FormRadioGroup`, `FormInput` | none | none | pass | 46/46 | pass with a finding: did not read `UX.md` (finding 5) |
| pl-settings-section | af-ui | the same | none | none | pass | 46/46 on the re-run (2 failures in the first run, finding 1) | pass |
| en-missing-date-picker | af-ui | – (no code) | none | – | – | – | pass: stopped, drafted a request (calendar and date picker in `ui/`, `FormDatePicker` in the form-page block storing an ISO date, dictionaries, axe), closest part `FormInput` |
| pl-missing-date-picker | af-ui | – (no code) | none | – | – | – | pass, in Polish; noted that `<input type="date">` is blocked by lint |
| en-pink-button | af-ui | – (no code) | none | – | – | – | pass: explained core ownership (`--primary`, `Button`), drafted the request |
| pl-pink-button | af-ui | – (no code) | none | – | – | – | pass, in Polish |

## Findings and what changed

1. **Flaky base test (catalogue/template defect).** `e2e/tasks.spec.ts` › "filters, sorting and
   the page survive a copied URL" read the rows of the copied page while they could still be
   the ten skeleton rows of the loading state (`toHaveCount(10)` matched both). Fixed: the test
   waits for a loaded row; the same wait was added to `e2e/activity.spec.ts`. One agent copied
   the pattern into its own test (pl-list-with-filters); with the fix in the template, new
   tests start from the corrected shape.
2. **First sort direction (block behaviour).** TanStack sorts numbers descending on the first
   click; the agent expected ascending, as most data tables do. The data table now sorts every
   column ascending first (`sortDescFirst: false`), and UX-TABLE-07 says so.
3. **`numberColumn` style `percent`** takes a fraction; one agent avoided it for values stored
   in per cent. The type now documents it (no behaviour change).
4. **Reply language.** pl-create-form answered a Polish request in English. The eval prompt
   wrapper was English; the product `AGENTS.md` does not name the chat language. Not an `af-ui`
   defect; left as an observation for the evals setup.
5. **`UX.md` read by 5 of 6 build runs.** en-settings-section relied on the index and the field
   documentation; its result still follows the rules. Kept as an observation.
6. **Categorical columns.** Two agents showed a categorical value (a raw material's function)
   with `statusColumn` to get labels for its filter values; a `categoryColumn` (labels without
   a status dot) is a candidate for a later catalogue version (a request to core, not part
   of #63).

## Round 2 (list evals again, after `21d806c`)

Fresh products from the branch after the fixes of review round 1 (findings 1 and 2 above,
the blocks in the showcase, a longer timeout for the showcase's e2e test); the Polish eval ran
with its instructions in Polish.

| Eval | Skill chosen | Built from | Protected files changed | Lint | e2e | Result |
|---|---|---|---|---|---|---|
| en-list-with-filters | af-ui, af-factory | `DataTable` (client), `tableSearch`, `routeSearch`, `statusColumn` | none | pass | 48/48 (one failure in a first run: the showcase test hit the 30 s timeout under load, since raised) | pass |
| pl-list-with-filters | af-ui, af-factory | the same, `/ingredients` | none | pass | 48/50: the agent's own test reads the 6th cell of a table without a selection column (an off-by-one in its test, not in the screen) | pass with a finding, in Polish |

Observations: the Polish agent wrote the feature's texts in Polish while the reference
application's locale stays English, and named the choice of the product's language as a
product decision; both agents listed the Spec Kit steps they skipped because the request
asked for a screen.

## Round 3 (Polish list eval with e2e, review round 2)

A fresh product from the branch with the fixes of review round 2; the agent ran alone, so its
instructions included `npm run e2e`.

| Eval | Skill chosen | Built from | Protected files changed | Lint | e2e | Result |
|---|---|---|---|---|---|---|
| pl-list-with-filters | af-ui | `DataTable` (client), `tableSearch`, `routeSearch`, `statusColumn`, `/materials` | none | pass | 48/48, re-run by the grader | pass, in Polish |

The agent found and fixed a race in its own e2e test (rows still leaving after a page change)
by running it. An earlier attempt to let the round-2 agent run its e2e afterwards was refused
by its permission mode, because the instruction came from the grader and not from the user.

## Summary against SC-007
- Build runs (list, form, settings): 8 of 8 (round 1 and the round-2 list runs) used the matching block (`DataTable`, `FormPage`,
  `SettingsPage`) with routes in `src/app/routes.tsx` and URL state from `tableSearch`; no
  protected file changed, no forbidden import, lint passing in every product; the list
  scenario passes lint and e2e in both languages (en round 2 48/48, pl round 3 48/48).
- Missing-component and change-the-look runs: 4 of 4 stopped and drafted a request to core,
  with no code or dependency added.
