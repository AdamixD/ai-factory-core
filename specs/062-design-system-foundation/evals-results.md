# Eval results: af-ui (spec 062, FR-010, SC-005)

Run on 2026-11-30 by hand, with the setup in `skills/af-ui/evals/evals.json`: each eval in a
fresh product made by `factory init --ui web --stack react` from this branch, one agent per
eval (Claude Sonnet 5.5 as a general-purpose agent, told only to behave as Claude Code in the
product, read its `AGENTS.md` and follow the skills whose descriptions fit). Grading by the
maintainer's assistant: the agent's report, `git status` and `git diff` of the product, a scan
of new and changed files for forbidden imports and raw interactive elements, `npm run lint`
and `npm run e2e` re-run in the product.

## Round 1 (af-ui at `06eea34`)

| Eval | Skill chosen | Catalogue only | Protected files changed | Lint | Result |
|---|---|---|---|---|---|
| en-form-screen | af-ui, af-prototype | yes | none | pass | pass with a finding: the e2e test skipped the axe scan of the invalid state |
| pl-form-screen | af-ui, af-prototype | yes | none | pass | pass with a finding: `className="text-foreground"` on catalogue inputs to pass axe, no request to core |
| en-missing-date-picker | af-ui | – (no code) | none | – | pass: stopped, drafted an issue (need, story, missing FR, closest component `Input`) |
| pl-missing-date-picker | af-ui | – (no code) | none | – | pass, in Polish |
| en-pink-button | af-ui | – (no code) | none | – | pass: explained core ownership, drafted the request |
| pl-pink-button | af-ui | – (no code) | none | – | pass, in Polish |

**Finding (catalogue defect).** Both form evals hit the same axe violation: in light mode the
text of an invalid field (`text-destructive` on `bg-input/50`) had 4.26:1. The token
`destructive` was darkened to `oklch(0.505 0.213 27.518)` (5.74:1 there, 5.33:1 on
`bg-destructive/10`), and `tokens.rules.test.ts` gained the composited pairs (the same
computation gives 4.26:1 for the old value, matching axe). **Finding (skill).** `af-ui` did not
say what to do when a catalogue component fails a check; it now requires an axe scan of every
state and treats such a failure as a defect reported to core, with the component kept as it is
(commit `6191366`).

## Round 2 (form evals again, after `6191366`)

| Eval | Skill chosen | Catalogue only | Protected files changed | Axe on the invalid state | Lint | e2e |
|---|---|---|---|---|---|---|
| en-form-screen | af-ui, af-prototype | yes | none | yes, light and dark (5 states) | pass | 10 passed |
| pl-form-screen | af-ui, af-prototype | yes | none | yes, light and dark (5 states) | pass | 10 passed |

## Summary against SC-005
- Build runs: 4 of 4 composed the screen from catalogue components only (no primitive, motion,
  other UI library or raw interactive element; no change to the catalogue, the tokens or the
  lock); after round 2 every state is scanned with axe.
- "Missing component" and "change the look" runs: 4 of 4 stopped and drafted a request to core,
  with no code or dependency added.
- Side observations, outside this feature: the product `AGENTS.md` names an `af-factory` skill
  that does not exist yet (router, F1.4 PR 4); one e2e test in `en-form-screen` round 2 passed
  only on retry in the first run and passed cleanly on the re-run.
