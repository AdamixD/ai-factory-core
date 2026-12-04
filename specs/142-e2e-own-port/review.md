# Review record: 142-e2e-own-port

## Round 1 – 2026-12-04 – `d9f2f16`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | specs/142-e2e-own-port/spec.md:44 | AC US1/2 | Acceptance scenario 2 (a taken end-to-end port fails loudly) has no test or recorded check, the rule test does not pin `strictPort: true` in `vite.config.ts`, and T004's template smoke with 5173 taken has no recorded result. | open |
| R1-2 | P2 | spec | specs/142-e2e-own-port/spec.md:87 | III | The Sources table calls FR-13 `accepted`; the register has it `proposed`. | open |
| R1-3 | P3 | standards | stacks/react/template/playwright.config.ts:7 | – | An empty or non-numeric `AF_E2E_PORT` gives port 0 or `NaN` and a run that times out without a clear error. | open |
| R1-4 | P3 | spec | stacks/react/sections/structure.md:6 | II | The `*.rules.test.ts` line does not mention the end-to-end server configuration that `playwright.rules.test.ts` proves. | open |

Verdict: blocked
