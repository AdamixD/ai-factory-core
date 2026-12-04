# Tasks: React template end-to-end runs use their own server and port

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [x] T001 [US1] Regression test `stacks/react/template/playwright.rules.test.ts` (and `tsconfig.node.json`); run it on the current configuration and record that it fails (FR-002, SC-001) – red on `develop`: 3 of 3 fail (`reuseExistingServer` true, port 5173, `AF_E2E_PORT` ignored)
- [x] T002 [US1] Fix `stacks/react/template/playwright.config.ts` (FR-001); the test passes
- [x] T003 [US1] `stacks/react/sections/tech.md`: end-to-end port and `AF_E2E_PORT` (FR-003)
- [x] T004 Template smoke locally with port 5173 taken (SC-002); every check in `AGENTS.md`; `af-code-review`; `af-pr`
  - 2026-12-04, 5173 held by another product's Vite server: `factory_init` + `stack_smoke.py --stack react` passed (78 end-to-end tests, own server on 5180); `e2e:shots` captured the template's own screens.
  - AC US1/2, 5180 held by `python3 -m http.server`: `npx playwright test e2e/shell.spec.ts` exited 1 with "http://localhost:5180 is already used, make sure that nothing is running on the port/url or set reuseExistingServer:true in config.webServer".
