# Implementation Plan: A product sets the fixed time of its end-to-end tests

**Branch**: `feat/146-e2e-fixed-time` | **Date**: 2026-12-04 | **Spec**: [spec.md](spec.md)

## Summary

The fixed time moves from the protected `web/e2e/state.ts` into a product-owned
`web/e2e/clock.ts` that the template ships once. `state.ts` imports it, checks it and fixes
every context's clock at it. A rule test, the end-to-end clock test, a test of the `Catalogue`
check, the Init smoke and the docs cover it; `af-prototype` reminds the agent to set it.

## Technical Context

- Playwright 1.65 `context.clock.setFixedTime(time)` takes a string, number or Date; a test can
  call `page.clock.setFixedTime` again for another moment (https://playwright.dev/docs/clock).
- V8's `Date.parse` rolls an impossible date over (`2026-02-30T09:00:00Z` parses as 2 March),
  so the check compares the parsed fields with the written ones.
- The template's rule tests run in vitest at the template root (`*.test.ts`,
  `vitest.config.ts`) with `// @vitest-environment node`, are listed in `tsconfig.node.json`
  and reload a module with `vi.resetModules` (as `playwright.rules.test.ts`, #142).
  `vi.doMock("./e2e/clock.ts", …)` gives `state.ts` another value.
- Lint in `e2e/` forbids value imports of Playwright and axe outside `state.ts`; `clock.ts`
  imports nothing, so no lint change is needed (spec FR-006: no new rule).
- No template or catalogue screen reads the current time (`src/mocks/data/seed.ts` fixes its
  dates), so no baseline changes.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path, this directory |
| II. `docs/` is the living state | Pass – core `docs/tech.md`, `docs/structure.md`, the `react` sections and the runbook change in this pull request |
| VI. Guardrails are checks | Pass – the rule test fails when `state.ts` ignores `clock.ts` or accepts an invalid value; the `Catalogue` test proves `clock.ts` is the product's |
| VIII. English | Pass |

## Design

1. **`stacks/react/template/e2e/clock.ts`** (new, product-owned):
   `export const FIXED_TIME = "2026-01-15T09:00:00Z";` with a comment: the time every
   end-to-end test starts at; set it after the last event of the product's sample data, as
   ISO 8601 with `Z` or an offset; a test that needs another moment moves the page clock
   itself (ai-factory-core #146).
2. **`stacks/react/template/e2e/state.ts`** (protected, core): imports the value from
   `./clock` and checks it with a private `fixedTime(value)` (review R1-2) – the check of spec FR-003: the pattern
   `YYYY-MM-DDThh:mm[:ss[.sss]](Z|±hh:mm)` and fields that round-trip (year, month, day, hour,
   minute, second read back from `Date.UTC` of the written fields), otherwise
   `Error('e2e/clock.ts: FIXED_TIME must be an ISO 8601 date and time with Z or an offset, got "<value>"')` –
   and `export const FIXED_TIME = fixedTime(clock.FIXED_TIME)`, evaluated at import so the run
   stops before any test. The fixture uses `FIXED_TIME` as today. The header comment names
   `clock.ts`.
3. **`stacks/react/template/clock.rules.test.ts`** (new, red first): with `clock.ts` mocked to
   `2026-12-15T09:00:00Z`, `state.ts` exports that value; `+01:00` is accepted; invalid values
   (`15.12.2026`, `2026-12-15T09:00:00` without a zone, `2026-02-30T09:00:00Z`, `""`) make the
   import reject with the error naming `e2e/clock.ts` and the value; the unmocked
   `FIXED_TIME` equals `clock.ts`'s. Listed in `tsconfig.node.json`. On `develop` it fails
   (no `clock.ts`, no check).
4. **`stacks/react/template/e2e/check-state.spec.ts`**: "the clock is fixed" compares the
   page's time with `FIXED_TIME` imported from `./clock` (spec FR-005).
5. **`scripts/tests/test_check_catalogue_changes.py`**: a change of `web/e2e/clock.ts` alone
   passes (spec FR-004, SC-004); `check_catalogue_changes.py` is unchanged.
6. **`.github/workflows/ci.yml`** Init smoke: `test -f web/e2e/clock.ts` on the line that checks
   `web/e2e/state.ts`.
7. **Docs**: `skills/af-prototype/references/build.md` (end-to-end row: set `e2e/clock.ts`
   after the last sample event); `stacks/react/sections/tech.md` (end-to-end row) and
   `structure.md` (the `e2e/` line); core `docs/tech.md` (visual baselines: the time comes from
   the product's `web/e2e/clock.ts`, default 2026-01-15T09:00:00Z), `docs/structure.md`
   (template line) and `docs/runbooks/visual-baselines.md` (the clock "fixed by the helper at
   the time of `e2e/clock.ts`").
8. **Checks**: the template's unit tests and lint, `factory_sync --check`, the script tests,
   and the template smoke locally (factory init + `stack_smoke.py --stack react`): no baseline
   changes; then `clock.ts` set to another time in the scratch product, `npm run e2e --
   e2e/check-state.spec.ts` passes; an invalid value stops the run with the error.

## Risks

- `vi.doMock` of a relative module in a reloaded import: if it does not reach `state.ts`'s
  import, the test imports `state.ts` with a query-free path after `vi.resetModules` (checked
  red first).
- Importing `state.ts` in vitest loads `@playwright/test` and `@axe-core/playwright`; `test.extend`
  at import is allowed outside the runner (only `test()` itself is not).
