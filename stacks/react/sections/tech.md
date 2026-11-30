A web user interface that runs on mocks until the product has an API
(ai-factory-core ADR-0024). Versions are exact (`.npmrc` `save-exact=true`,
committed `package-lock.json`); change one only in a pull request that runs
`npm install <pkg>@<version>` and passes the checks below.

| Area | Choice | Notes |
|---|---|---|
| Runtime | Node.js 26 LTS (`.nvmrc`, `engines`), npm 11 | `npm ci` only from the lockfile |
| Build | Vite 8, `@vitejs/plugin-react` 6, TypeScript 6.0 | TypeScript 7 waits for typescript-eslint support |
| UI | React 19, Tailwind CSS 4 (CSS-first), shadcn/ui (CLI 4.23.1, `components.json`), `cn` helper, Radix UI, lucide-react | add components with `npx shadcn@4.23.1 add <name>` |
| Design tokens | organisation `../.factory/design/DESIGN.md` (managed) exported by `@google/design.md` to `src/styles/tokens.css` | `npm run tokens` after DESIGN.md changes; the default Tailwind palette is removed |
| Domain and validation | Zod 4 schemas in `src/domain/` | the API client, mocks and tests parse with them |
| Mocks | MSW 3 (`setupWorker` in the browser, `setupServer` in tests; option `onUnhandledFrame`, not MSW 2's `onUnhandledRequest`) | `VITE_API_MOCKING=disabled` calls a real API |
| Unit tests | Vitest 5, Testing Library, jsdom | `*.test.ts(x)` next to the code |
| End-to-end | Playwright 1.65 (Chromium) with `@axe-core/playwright`; WCAG 2.1 A/AA, any violation fails | every page test ends with the axe scan |
| Lint | ESLint 10 flat config: typescript-eslint, React hooks, import boundaries (`eslint-plugin-import-x`), design tokens (`eslint-plugin-better-tailwindcss`, colour literals, no inline styles) | `eslint.rules.test.ts` proves each rule fires |
| Licences | `scripts/check-licenses.mjs` over `package-lock.json`: runtime MIT, Apache-2.0, BSD, ISC, 0BSD, CC0; development also MPL-2.0 and CC-BY-4.0; exceptions per `name@version` with evidence | legal approval stays with the organisation |
| CI | `.github/workflows/react.yml` (job `Web`, managed by core) | the commands below |

### Commands (run in `web/`)
```bash
npm ci                                   # install from the lockfile
npm run dev                              # http://localhost:5173 on mocks
npm run lint                             # ESLint, tokens check, licence gate
npm run typecheck
npm test                                 # unit tests and the lint-rule test
npm run build
npx playwright install --with-deps chromium   # once per machine
npm run e2e                              # end-to-end with axe
npm run tokens                           # export tokens after DESIGN.md changed
```
