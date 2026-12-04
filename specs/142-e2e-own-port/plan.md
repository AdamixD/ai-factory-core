# Implementation Plan: React template end-to-end runs use their own server and port

**Branch**: `fix/142-e2e-own-port` | **Date**: 2026-12-04 | **Spec**: [spec.md](spec.md)

## Summary

One protected file of the `react` template changes: `playwright.config.ts` takes its port
from `AF_E2E_PORT` (default 5180), always starts its own dev server on it and uses it in
`baseURL`. A new rule test proves the configuration; the stack's tech section names the port.

## Technical Context

- Playwright 1.65 `webServer`: `reuseExistingServer: false` fails when the URL already
  answers; Vite 8 `--port` on the command line overrides `server.port`, and the template's
  `strictPort: true` makes a taken port an error.
- The rule test imports the configuration in vitest (node environment), like the other
  `*.rules.test.ts`, and sets `AF_E2E_PORT` before a fresh import (`vi.resetModules`).

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – defect path, this directory |
| II. `docs/` is the living state | Pass – `stacks/react/sections/tech.md` (product docs); core docs name no port |
| VI. Guardrails are checks | Pass – the rule test fails on a reusing configuration |
| VIII. English | Pass |

## Design

1. `stacks/react/template/playwright.rules.test.ts` (new, red first): the configuration's
   `webServer.reuseExistingServer` is `false`; its command is `npm run dev -- --port <port>`;
   its URL and `use.baseURL` use the same port; the port is not 5173; with
   `AF_E2E_PORT=5190` all three use 5190. Listed in `tsconfig.node.json`.
2. `stacks/react/template/playwright.config.ts`: `const port = Number(process.env.AF_E2E_PORT
   || 5180)` (an empty value falls back), an error when the port is not an integer from 1 to
   65535, a comment; `webServer.command` and `reuseExistingServer: false`. The rule test also
   pins Vite's `strictPort` and the error (round 1 of the review).
3. `stacks/react/sections/tech.md`: the end-to-end row and the commands name port 5180 and
   `AF_E2E_PORT`.
4. Template smoke locally with 5173 held by another server.

## Risks

- One more server start per local run (a few seconds).
