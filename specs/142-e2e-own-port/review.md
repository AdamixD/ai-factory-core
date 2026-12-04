# Review record: 142-e2e-own-port

## Round 1 – 2026-12-04 – `d9f2f16`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | specs/142-e2e-own-port/spec.md:44 | AC US1/2 | Acceptance scenario 2 (a taken end-to-end port fails loudly) has no test or recorded check, the rule test does not pin `strictPort: true` in `vite.config.ts`, and T004's template smoke with 5173 taken has no recorded result. | fixed in `d62f1cc` |
| R1-2 | P2 | spec | specs/142-e2e-own-port/spec.md:87 | III | The Sources table calls FR-13 `accepted`; the register has it `proposed`. | fixed in `d62f1cc` |
| R1-3 | P3 | standards | stacks/react/template/playwright.config.ts:7 | – | An empty or non-numeric `AF_E2E_PORT` gives port 0 or `NaN` and a run that times out without a clear error. | fixed in `d62f1cc` |
| R1-4 | P3 | spec | stacks/react/sections/structure.md:6 | II | The `*.rules.test.ts` line does not mention the end-to-end server configuration that `playwright.rules.test.ts` proves. | fixed in `d62f1cc` |

Verdict: blocked

## Round 2 – 2026-12-04 – `d62f1cc`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P2 | spec | stacks/react/template/playwright.config.ts:7 | I | The validation of `AF_E2E_PORT` (an empty value falls back to 5180, a value outside 1–65535 throws) is not in FR-001 or plan step 2, which still shows `??`. | fixed in `ff81c84` |
| R2-2 | P3 | standards | stacks/react/template/playwright.rules.test.ts:5 | – | The comment names Vite's `strictPort` as what makes a taken port fail, while the recorded check shows Playwright refusing to reuse the server first; `playwright.config.ts:6` says the same. | fixed in `ff81c84` |

Verdict: pass with remarks

## Round 3 – 2026-12-04 – `ff81c84`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
