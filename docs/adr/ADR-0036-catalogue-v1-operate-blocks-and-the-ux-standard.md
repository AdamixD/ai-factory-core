---
status: accepted
date: 2026-12-01
decision-date: 2026-12-01
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0036 Catalogue v1 – Operate blocks and the UX standard

## Context and Problem Statement
The catalogue v0 (ADR-0031, ADR-0032) makes every product look the same at the level of
components, but the screens of business applications – the shell, lists of records, create
and edit forms, settings, empty and error states, confirmations – were still composed in each
product, so they behaved differently and repeated the same work. Behaviour (validation, error
recovery, filtering, confirmation) had no written standard a review could compare against,
and the aesthetic rules of the identity were implicit.

## Decision Drivers
- The same shell, list, form and settings in every product, built in hours.
- Proven behaviour patterns (GOV.UK, Carbon) as rules with checks, not prose.
- The "wow" of current interfaces without losing correctness or accessibility.
- Replaceable libraries: products depend on the catalogue, not on table, form, router or
  motion libraries.

## Considered Options
- Blocks owned by core, managed and locked like components (`registry:block`).
- Blocks as copyable examples the product owns.
- Components only, with a UX guide.

## Decision Outcome
**Blocks owned by core, with the UX standard and the aesthetic rules as checked rules.**
- **Blocks** are catalogue items of type `registry:block` in `stacks/react/catalogue/blocks/`,
  materialised into `web/src/components/blocks/`, covered by `.factory/ui.lock.json`, the lint
  check and the `Catalogue` job, listed first in the index for agents, and driven only by
  properties and slots: app shell (variant inset) with `AppProviders`, page layout, page
  states, confirm dialog, navigation (ADR-0035), locale, data table and form page. A need
  they do not cover is a request to core. Their tests ship with them.
- **Libraries behind the catalogue:** TanStack Table 9.3.1 (data table, client and server
  mode, state in the URL), react-hook-form 7.92.0 with `@hookform/resolvers` 7.0.10 and Zod 4
  (form page: GOV.UK error summary, API errors on fields, unsaved-changes guard). Product code
  may not import them; lint names the block to use.
- **Motion within ADR-0032's boundary, broadened:** `motion` 14.14.0 animates dialogs, alert
  dialogs, sheets, page changes, table rows and the bulk action bar on two spring tokens
  (`spring.surface` 320 ms / bounce 0.16, `spring.small` 260 ms / 0.12, chosen in the motion
  lab), leaving on the exit curve; toasts and the sidebar stay on CSS with a `linear()` easing
  generated from the same springs. **Two exceptions to ADR-0032's "only transform and opacity
  animate",** both kept from the shadcn components the maintainer chose in the motion lab (spec
  063, Clarifications): the sidebar collapses by animating its width (with its position,
  margins and the menu buttons' size), and the toast stack animates its height when it expands
  on hover; scaling either with a transform would distort its content. With reduced motion
  neither animates (only colours and opacity transition). Only the lazy `m` components under `LazyMotion strict` with
  `domMax`; the full `motion` component is banned by lint and by the bundle check; the motion
  chunk stays within 55 kB gzip (`npm run build`). With reduced motion no frame is moved or
  scaled. shadcn files changed for motion are changed by patches in
  `stacks/react/catalogue/patches/` that `postprocess.py` applies.
- **Dictionaries:** blocks take every text from typed `en` and `pl` dictionaries with the same
  keys (a unit test), numbers and dates through `Intl`; the product chooses the locale once.
  The Polish dictionary is product UI data, a second language exception to constitution VIII
  ("everything in English"), recorded here and in `AGENTS.md` as ADR-0023 recorded its own; the
  constitution is not amended.
- **UX standard:** `design/UX.md`, managed into products as `.factory/design/UX.md` and
  protected by the `Catalogue` job: rules `UX-<AREA>-<NN>`, each MUST-phrased with its source
  (GOV.UK adapted under OGL v3.0 with the attribution, Carbon paraphrased with links, or AI
  Factory), the implementing catalogue part and its check.
- **Aesthetic rules E1–E10** in `design/DESIGN.md`, each with its check; deterministic ones
  are lint or end-to-end tests now (shadows only in the catalogue, arbitrary values, icon
  set, tabular figures, reduced motion, visible focus), the others name the UI review of
  #61. A core test keeps every named check pointing at an existing test.
- Not in v1: command palette, combobox, date picker, charts, visual regression (#61).

### Consequences
- Good: products compose screens from blocks; behaviour and look are the same everywhere and
  checked by tests in every product.
- Good: libraries can be replaced in core; products see the block API only.
- Bad: core owns more code and its upgrades (the motion patches make a shadcn upgrade a
  two-step procedure).
- Bad: a product that needs a variant waits for core.
- Bad: blocks are bigger to review; the reference application and its tests carry most of
  the evidence.

### Confirmation
- Generator tests (`generator/tests/test_catalogue.py`: blocks, index, lock), the lock check
  (`catalogue.rules.test.ts`) and `scripts/tests/test_check_catalogue_changes.py`.
- Block tests in `stacks/react/catalogue/blocks/**` and the stack's end-to-end suites in light,
  dark and reduced motion; `bundle.rules.test.ts`; `tokens.rules.test.ts` (springs).
- `scripts/tests/test_design_rules.py` (UX.md and E1–E10).
- `af-ui` evals in `specs/063-design-system-catalogue/evals-results.md`.

## Pros and Cons of the Options

### Blocks owned by core
- Good: one implementation of each pattern, enforced; upgrades reach every product.
- Bad: less freedom per product; core is the bottleneck for variants.

### Copyable examples
- Good: products adapt freely.
- Bad: screens drift apart at once; fixes do not reach products.

### Components and a guide only
- Good: smallest catalogue.
- Bad: behaviour depends on each team reading the guide.

## More Information
- Accepted by the maintainer on 2026-12-01 after the implementation merged in #69
  (issue #63). The Polish dictionary is UI data in its own language under constitution
  VIII (amended to 1.2.0 with this acceptance).
- Amends ADR-0031 (catalogue directories, item types and protected files) and ADR-0032 (the
  motion scope broadened within its boundary – motion only inside the catalogue – and the two
  layout animations: the sidebar's width and the toast stack's height).
- Issue #63, spec `specs/063-design-system-catalogue/` (Clarifications, plan decisions 1–11,
  research R1–R6); visual spike and motion lab review pages linked in the spec.
- Vault research "Piny katalogu UI v1 – TanStack Table, motion, formularze 2026-12-01"
  (research-agent, 2026-12-01).
- https://github.com/TanStack/table 9.3.1 `95c4768`, 2026-10-12;
  https://github.com/motiondivision/motion 14.14.0 `f95ab94`, 2026-11-13;
  https://github.com/react-hook-form/react-hook-form 7.92.0 `6864846`, 2026-11-11;
  https://github.com/react-hook-form/resolvers 7.0.10 `098bc5f`, 2026-11-30;
  https://design-system.service.gov.uk/patterns/ (OGL v3.0);
  https://carbondesignsystem.com/patterns/overview/.
- FR-23.
