# Research: Stack `react` template

Source: vault review "Wersje narzędzi stacku react 2026-11-30" (registry.npmjs.org,
GitHub tags, nodejs.org, fetched 2026-11-30) and a local spike the same day
(`npm install` of the set below without peer conflicts; `designmd lint` and
`export` on `design/DESIGN.md`).

## Decisions

- **Node.js 26 LTS** (26.13.1, npm 11.20.0, tag `v26.13.1`, `e9c27764`). `.nvmrc`
  holds `26`; `engines.node` `>=26 <27`. `ubuntu-latest` ships Node 22, so CI uses
  `actions/setup-node` v7.1.0 (`949feb24`).
- **TypeScript 6.0.3**, not 7.0.2: typescript-eslint 8.74.0 has the peer
  `typescript <6.1.0`. Alternatives: TypeScript 7 without typed linting (rejected:
  loses type-aware rules).
- **`@vitejs/plugin-react` 6.3.0** (Babel-free in v6, requires Vite 8) over
  `plugin-react-swc`: the default of create-vite.
- **jsdom 31.0.1** over happy-dom: Testing Library's reference environment.
- **Import boundaries: eslint-plugin-import-x 4.18.1** with
  eslint-import-resolver-typescript 4.4.5: `no-restricted-paths` zones reproduce
  bulletproof-react; supports ESLint 10. eslint-plugin-import 2.32.0 rejected (peer
  ESLint ≤ 9); eslint-plugin-boundaries 7.4.5 kept as an option if layers grow.
- **Token rules: eslint-plugin-better-tailwindcss 4.11.0** (reads the Tailwind v4
  CSS entry point; `no-unknown-classes`, `no-restricted-classes`) plus core
  `no-restricted-syntax` for colour literals and `style` attributes.
  eslint-plugin-tailwindcss rejected (v4 support unverified).
- **DESIGN.md: `@google/design.md` 0.4.0** (`9bf8eae6`, Apache-2.0 in the
  repository; the npm `license` field is empty, hence a licence-gate exception).
  `export --format css-tailwind` emits a Tailwind v4 `@theme` block
  (`--color-*`, `--font-*`, `--text-*`, `--font-weight-*`, `--radius-*`,
  `--spacing-*`); `lint` checks references and WCAG contrast. Format version
  `alpha`: a format change is a pin change. Spike: a font family list is emitted
  as one quoted name without fallbacks, so `DESIGN.md` has no font families in
  v0 and `globals.css` sets the system UI stack. Named spacing steps (`sm`,
  `xl`) also redefine sizes such as `max-w-xl` in Tailwind v4 (found with a
  screenshot: the card collapsed to 32 px), so spacing steps are numeric (`1`,
  `2`, `4`, `6`, `8`) and the e2e test asserts the list is visible and wide.
- **MSW 3.0.8**: ESM only, Node ≥ 22.12; agents trained on MSW 2 may write the
  old API, so the stack's tech section names the version.
- **`@testing-library/jest-dom` 8.0.0** needs `vitest >=5 <6` and an explicit
  `@testing-library/dom` 10.4.2.
- **`cn` 0.5.2 instead of clsx and tailwind-merge** (implementation): `shadcn add` in 4.23.1 rewrites `@/lib/utils` imports to the `cn` package (MIT, shadcn-ui/cn, maintained by shadcn) and installs it; the template follows the CLI instead of patching its output.
- **Prettier**: not included (shadcn files have their own style).
- **Licences**: all runtime packages MIT, Apache-2.0 or ISC;
  `@axe-core/playwright` and axe-core are MPL-2.0 (development only).

## Pins

| Package | Version | Released | Tag / commit | Licence |
|---|---|---|---|---|
| node | 26.13.1 | 2026-11-10 | v26.13.1 / e9c277643b0249c50f6e6de5413be8a88ea11b6a | MIT |
| vite | 8.4.0 | 2026-11-26 | v8.4.0 / 841132ea38d02036bf436375357779af51a68ce5 | MIT |
| @vitejs/plugin-react | 6.3.0 | 2026-11-09 | gitHead 0e95069a8f90489da74371c9ad35dfc619c1b72e | MIT |
| typescript | 6.0.3 | 2026-04-16 | v6.0.3 / 050880ce59e30b356b686bd3144efe24f875ebc8 | Apache-2.0 |
| react, react-dom | 19.3.1 | 2026-10-14 | v19.3.1 / 61aa00df822d0eb76d0362eb8b6fdd3527693efe | MIT |
| @types/react, @types/react-dom | 19.3.3, 19.3.0 | 2026-11-25, 2026-09-09 | DefinitelyTyped (no tag) | MIT |
| @types/node | 24.19.4 | – | DefinitelyTyped (no tag) | MIT |
| zod | 4.6.7 | 2026-10-12 | v4.6.7 / b500a2ee95134f81d74da7911d7378dd2853d042 | MIT |
| msw | 3.0.8 | 2026-11-26 | v3.0.8 / 0f87d4695dbd90ca661b6f42c508acf846bf5f51 | MIT |
| @playwright/test | 1.65.1 | 2026-11-13 | v1.65.1 / bbd948344ea9a60bf1e6f125c02ca99b2b51593b | Apache-2.0 |
| @axe-core/playwright | 4.14.1 | 2026-11-24 | v4.14.1 / 722c21c130c574ad0aa52b27dc8eef12f03c89cd | MPL-2.0 |
| tailwindcss, @tailwindcss/vite | 4.3.5 | 2026-11-06 | v4.3.5 / 9b2c925c19aae46ff4f9cf54a2fa6d2dbac7fa19 | MIT |
| shadcn (CLI, not a dependency) | 4.23.1 | 2026-11-25 | shadcn@4.23.1 / d24297f0208925d2a5efafbb29c3f293a9eb368f | MIT |
| cn (shadcn's class helper; replaces clsx + tailwind-merge, written by `shadcn add`) | 0.5.2 | 2026-11-02 | cn@0.5.2 / b6a8dbe5ef67bbcafe70bf8548e640ab34a38206 | MIT |
| class-variance-authority | 0.7.1 | 2024-11-26 | v0.7.1 / 45462dd239546f570bca7821ab56bcef61feb900 | Apache-2.0 |
| lucide-react | 1.84.0 | 2026-11-29 | 1.84.0 / 44bfe3f3ba0ec3667e1d282aa639e9f1c9bfb975 | ISC |
| radix-ui | 1.8.1 | 2026-10-12 | (tag not found) | MIT |
| tw-animate-css | 1.4.0 | 2025-09-24 | v1.4.0 / c20dc32e2b532a8e74546879b4ce7d9ce89ba710 | MIT |
| vitest | 5.1.2 | 2026-11-25 | v5.1.2 / a718e12109d7b98bac10c9f376dfeb6fe1ec309f | MIT |
| jsdom | 31.0.1 | 2026-11-13 | v31.0.1 / b76da26fd3b2786771b493f0bbec8dbd7a3d36d0 | MIT |
| @testing-library/react | 16.3.3 | 2026-08-27 | v16.3.3 / 20ce75f2907ca0e5c5a8ae595c0e9a4e368c7800 | MIT |
| @testing-library/dom | 10.4.2 | – | – | MIT |
| @testing-library/user-event | 14.6.13 | 2026-11-18 | v14.6.13 / b20f4096d57d9539a0307087bb80569bf57b345a | MIT |
| @testing-library/jest-dom | 8.0.0 | 2026-11-19 | v8.0.0 / 657f78feb109c014964bf33c9cac88b788a7021a | MIT |
| eslint | 10.16.0 | 2026-11-27 | v10.16.0 / e369c141c215a3a2a981bad443c3c0199bc6c0a5 | MIT |
| @eslint/js | 10.0.1 | 2026-02-06 | gitHead 84fb885d49ac810e79a9491276b4828b53d913e5 | MIT |
| typescript-eslint | 8.74.0 | 2026-11-23 | v8.74.0 / 5987e7c9768739cda34069ccd381be1d4e173119 | MIT |
| eslint-plugin-react-hooks | 7.1.1 | 2026-04-17 | d1727fbf987392749b374f3afe62227d2c70fc41 | MIT |
| eslint-plugin-react-refresh | 0.5.8 | 2026-11-15 | v0.5.8 / d867da5ae070f63fc54782c0365bc274fcac4b4f | MIT |
| globals | 17.14.0 | 2026-11-01 | v17.14.0 / 3080111aa55079a19fb9bc65fccc685b3ae262f6 | MIT |
| eslint-plugin-import-x | 4.18.1 | 2026-11-09 | v4.18.1 / 522c2c259cb080030afca4359561c932505ebe80 | MIT |
| eslint-import-resolver-typescript | 4.4.5 | 2026-06-01 | gitHead 724c47d8c08fa8ffa702c7a94ba53b367a4727fb | ISC |
| eslint-plugin-better-tailwindcss | 4.11.0 | 2026-11-09 | v4.11.0 / d2cc5d2e9b548ffbf3d91cdbd53369d578a425d2 | MIT |
| @google/design.md | 0.4.0 | 2026-07-27 | 0.4.0 / 9bf8eae67128b6cc55ad9bf86665767deb4c11cd | Apache-2.0 (repo) |
| actions/setup-node | v7.1.0 | 2026-10-08 | 949feb2413d6458794dcd2491c4babbbce0c15c1 | MIT |

TODO (not blocking): tag SHAs of `@types/*`, `radix-ui`,
`@testing-library/dom`.
