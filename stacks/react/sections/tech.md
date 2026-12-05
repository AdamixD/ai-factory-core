A web user interface that runs on mocks until the product has an API
(ai-factory-core ADR-0024). Versions are exact (`.npmrc` `save-exact=true`,
committed `package-lock.json`); change one only in a pull request that runs
`npm install <pkg>@<version>` and passes the checks below.

| Area | Choice | Notes |
|---|---|---|
| Runtime | Node.js 26 LTS (`.nvmrc`, `engines`), npm 11 | `npm ci` only from the lockfile |
| Build | Vite 8, `@vitejs/plugin-react` 6, TypeScript 6.0 | TypeScript 7 waits for typescript-eslint support |
| UI | React 19, Tailwind CSS 4 (CSS-first), the organisation's UI catalogue: blocks in `src/components/blocks/` (app shell, page, states, confirm dialog, navigation, i18n, data table on TanStack Table, form page on react-hook-form) and components in `src/components/ui/` (shadcn/ui style `base-rhea` on Base UI), all managed by ai-factory-core (ADR-0031, ADR-0036); `cn` helper, lucide-react icons, Geist font | build screens from blocks first, then components (skill `af-ui`), following `../.factory/design/UX.md`; a missing block or component is a request to core, never written here |
| Design tokens | organisation tokens only: `../.factory/design/DESIGN.md` (light colours in OKLCH, type scale, radii, spacing) and `../.factory/design/tokens/` (dark colours, motion), all managed; core delivers `src/styles/tokens.css` and `src/styles/motion.ts` generated from them (`scripts/tokens.mjs`; lint compares) | light and dark mode (class `dark`, `ThemeProvider`, `ModeToggle`); motion with `duration-instant\|fast\|surface` and `ease-standard\|enter\|exit`, springs with `duration-spring-surface\|small` and `ease-spring-surface\|small` (blocks animate with `motion` on the same springs); reduced motion honoured; the Tailwind palette, type scale and radii are removed (ADR-0032) |
| Routing | TanStack Router, routes in code in `src/app/routes.tsx` (the only file that imports it): page titles in `staticData.title`, URL state of lists with `routeSearch(tableSearch(...))`, not-found, pending and error views from the states block (ADR-0035) | features use `Link`, `ButtonLink`, `useUrlState`, `useRouteParams` from `@/components/blocks/navigation` |
| Motion | `motion` inside the catalogue only: dialogs, sheets, rows, the bulk action bar and page changes on the organisation springs; toast and sidebar on CSS springs; the motion chunk ≤ 55 kB gzip (`scripts/check-bundle.mjs` in `npm run build`) | product code uses no motion library; reduced motion moves nothing |
| Language | block texts from the `en` and `pl` dictionaries of the i18n block; `AppProviders locale` in `src/app/App.tsx`; numbers and dates with `Intl` (`useFormat`) | product texts are written by the product |
| Domain and validation | Zod 4 schemas in `src/domain/`; fixed-precision decimals as strings with a pattern (ai-factory-core ADR-0051) | the API client, mocks and tests parse with them |
| Invariant vectors | `../tests/vectors/*.json` run by `src/domain/invariants.test.ts` against the registry `src/domain/invariants.ts`; files validated with ajv 8 against the managed `../.factory/schemas/invariant-vectors.schema.json` (ai-factory-core FR-29) | `src/test/vectors.test.ts` proves the runner fails on a wrong case, a malformed file and a missing entry or file |
| Mocks | MSW 3 (`setupWorker` in the browser, `setupServer` in tests; option `onUnhandledFrame`, not MSW 2's `onUnhandledRequest`) | `VITE_API_MOCKING=disabled` calls a real API |
| Unit tests | Vitest 5, Testing Library, jsdom | `*.test.ts(x)` next to the code |
| End-to-end | Playwright 1.65 (Chromium) with `@axe-core/playwright`; WCAG 2.1 A/AA, any violation fails; projects `light` and `dark`; every run starts its own dev server on port 5180 (`AF_E2E_PORT` overrides it), never a server already running, so the dev preview on 5173 is never tested by mistake; every page's clock is fixed at the time in `e2e/clock.ts` (the product's file; set it after the last event of the sample data, ISO 8601 with `Z` or an offset, ai-factory-core #146) | every state of a page test ends with `checkState` from `e2e/state.ts`: the axe scan and the comparison with its Linux baseline (`e2e/__screenshots__/`, compared in CI in the pinned container); viewport 1280 × 1080, both modes |
| Lint | ESLint 10 flat config: typescript-eslint, React hooks, import boundaries (`eslint-plugin-import-x`), design tokens (`eslint-plugin-better-tailwindcss`, colour literals, no inline styles), the catalogue (primitives, `motion`, TanStack Table, react-hook-form, other icon sets and UI libraries only inside `src/components/ui/` and `src/components/blocks/`; the router only in `src/app/routes.tsx`; shadows only in the catalogue; no raw `<button>`, `<input>`, `<select>`, `<textarea>`, `<dialog>`); the catalogue lock and the place of stylesheets (`scripts/check-catalogue.mjs`) and the token export (`scripts/tokens.mjs --check`); ESLint runs with `--no-inline-config` and `-c eslint.config.js`, so comments and nested configurations cannot switch rules off | `eslint.rules.test.ts`, `catalogue.rules.test.ts`, `tokens.rules.test.ts` and `bundle.rules.test.ts` prove each rule fires |
| Licences | `scripts/check-licenses.mjs` over `package-lock.json`: runtime MIT, Apache-2.0, BSD, ISC, 0BSD, CC0; font packages also OFL-1.1; development also MPL-2.0 and CC-BY-4.0; exceptions per `name@version` with evidence | legal approval stays with the organisation |
| CI | `.github/workflows/react.yml` (managed by core): job `Web` runs the commands below; job `Catalogue` fails a pull request that changes the catalogue (components, blocks, styles), the tokens and UX standard, `.factory/ui.lock.json`, their checks, `eslint.config.js`, the end-to-end gates (`e2e/state.ts`, `playwright.config.ts`, `scripts/baselines.mjs`, `scripts/e2e-shots.mjs`, the showcase baselines) or any npm script, whatever its branch name (except the release from `develop` into `main`; product sync brings its own exception, ai-factory-core ADR-0042) | the catalogue changes only through core |

### Commands (run in `web/`)
```bash
npm ci                                   # install from the lockfile
npm run dev                              # http://localhost:5173 on mocks
npm run lint                             # ESLint, tokens check, catalogue lock, licence gate
npm run typecheck
npm test                                 # unit tests, the invariant vectors and the lint-rule test
npm run build                            # also checks the motion budget
npx playwright install --with-deps chromium   # once per machine
npm run e2e                              # end-to-end on its own server at port 5180 (AF_E2E_PORT=<port> for another): axe on every checked state (screenshots compared only in CI)
npm run e2e:shots -- <dir>               # screenshots of every checked state for the ui review
npm run e2e:accept -- <run id>           # new baselines from a failed CI run's artefact
npm run e2e:update                       # new baselines rendered locally in the pinned container (Docker)
npm run tokens -- --check                # compare tokens.css with .factory/design/ (part of lint)
```
