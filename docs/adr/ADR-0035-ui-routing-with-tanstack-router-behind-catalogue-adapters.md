---
status: accepted
date: 2026-12-01
decision-date: 2026-12-01
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0035 UI routing with TanStack Router behind catalogue adapters

## Context and Problem Statement
Until catalogue v1 the stack `react` had no router: the reference slice switched views on the
URL hash. Operate applications need several pages, breadcrumbs and page titles, and their lists
must keep search, filters, sorting and the page in the URL so that a view can be shared and
survives a reload (spec 063, US2, US7). Every product must route the same way, and the choice
of router must stay reversible at a bounded cost.

## Decision Drivers
- Typed links and validated search parameters: a broken link or a wrong parameter fails the
  type check, an outdated URL falls back to defaults.
- Route-level pending, error and not-found views from the catalogue, inside the app shell.
- One state store with the data table (TanStack Table v9).
- Replaceable: product code should not depend on the router's API.

## Considered Options
- TanStack Router (code-based routes) behind catalogue adapters.
- React Router 7 (library mode).
- No router (hash or a small in-house switch).

## Decision Outcome
**TanStack Router 1.170.46, routes defined in code, behind catalogue adapters.**
- The product defines its routes in `web/src/app/routes.tsx`, the only file that imports
  `@tanstack/react-router`: `createRoute` with `staticData.title` (breadcrumbs and the
  document title), `...routeSearch(<search>)` for pages that keep state in the URL, the
  `Register` declaration for typed links, and the router's default pending, error and
  not-found components from the states block. No route file generator.
- Features and blocks navigate and read the URL only through the navigation block
  (`@/components/blocks/navigation`): `Link`, `ButtonLink`, `useUrlState`, `routeSearch`,
  `useRouteParams`, `useCrumbs`, `useNavigateTo`, `useLeaveGuard`. Its URL schemas are Zod
  objects with a default and a `.catch` fallback on every field; links may leave fields out.
- Lint forbids `@tanstack/react-router`, `@tanstack/router-core` and `@tanstack/history`
  outside `src/app/routes.tsx` and the catalogue, and names the adapters to use.
- Replacing the router later is a change of the navigation block in core plus one routes file
  per product.

### Consequences
- Good: typed links and search parameters in every product; URL state of lists shared with
  the data table; route-level views inside the shell; bounded reversal cost.
- Good: about 26 kB gzip, one copy of `@tanstack/react-store` shared with the table.
- Bad: developers and agents know React Router better; the reference application, `af-ui` and
  the lint messages carry the knowledge.
- Bad: products made before catalogue v1 (hash routing) migrate through product sync (F2.3).

### Confirmation
- `stacks/react/template/eslint.rules.test.ts` (router only in `routes.tsx`, adapters named).
- The navigation and data-table block tests and `e2e/shell.spec.ts`, `e2e/tasks.spec.ts`,
  `e2e/activity.spec.ts` (routes, titles, breadcrumbs, URL round-trips, not found) in the
  stack template.
- `tsc -b` of every product (typed links).

## Pros and Cons of the Options

### TanStack Router
- Good: typed links and search, `validateSearch` with Zod 4 (Standard Schema), pending, error
  and not-found per route, shares the store with TanStack Table.
- Bad: less widely known; code-based routes need the `Register` declaration.

### React Router 7
- Good: the most known router; data APIs.
- Bad: search parameters untyped without extra code; framework mode pulls toward its own build.

### No router
- Good: nothing to learn or pin.
- Bad: every product writes its own URL state, titles and not-found handling.

## More Information
- Accepted by the maintainer on 2026-12-01 after the implementation merged in #69
  (issue #63).
- Issue #63, spec `specs/063-design-system-catalogue/` (Clarifications of 2026-12-01, plan
  decision 3, research R3); vault note "TanStack-router" (research-agent, 2026-12-01).
- https://github.com/TanStack/router `@tanstack/react-router` 1.170.46, 2026-10-22.
- Related: ADR-0024 (stack structure), ADR-0031 (catalogue owned by core), ADR-0036 (blocks).
