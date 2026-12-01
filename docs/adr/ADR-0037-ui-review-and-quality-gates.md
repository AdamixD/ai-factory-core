---
status: accepted
date: 2026-12-01
decision-date: 2026-12-01
deciders: Adam Dąbkowski
supersedes: ADR-0015
superseded-by:
---
# ADR-0037 UI review and quality gates – the `ui` axis, visual baselines and community patterns in core's standard

## Context and Problem Statement
The catalogue (ADR-0031, ADR-0032, ADR-0036), lint and the axe scan decide how components look
and whether a page is accessible, but not whether a screen is composed well, follows the
`UX-…` rules that no test decides, or fits the task of its user story. Visual changes (a token,
a block's spacing) reach every product without anyone seeing them, and the files that run the
end-to-end gates – the axe helper and the Playwright configuration – could be edited by a
product. ADR-0015 chose Impeccable (and ui-ux-pro-max as an option) as tools for the UI
review; since then core owns the design system, and a fast-moving external tool would be a
second voice on style with its own runtime.

## Decision Drivers
- Quality of the screens first: a review that looks at them and judges the fit to the job.
- One voice on style: the catalogue, `UX.md` and E1–E10, owned by core.
- Deterministic gates where a check can decide; review only for judgement.
- Every visual change seen and approved, the same pixels in CI and on every machine.
- Community knowledge kept current without a runtime dependency.

## Considered Options
1. Tool no, patterns yes: drop Impeccable and ui-ux-pro-max as tools; adopt their deterministic
   anti-patterns as lint rules and the rest, with the critique rubric and Vercel's guidelines,
   as the checklist of a `ui` review on screenshots; visual baselines in core and products.
2. Option 1 plus Impeccable `detect` (URL scan) in CI.
3. Option 1 plus Impeccable `critique` as the reviewer.
4. A `ui` review without screenshots (code only).
5. Visual snapshots in core only.

## Decision Outcome
**Option 1.**
- **Axis `ui`** of `af-code-review` (ADR-0030): selected by the file class `ui` – declared by a
  stack with `ui: true` (stack `react`: `src/**`, `e2e/**`, `index.html`,
  `playwright.config.ts`) and by core's profile key `file-classes:` (allowed only for
  `kind: core`: the catalogue, the template's UI files and `design/`) – and run by the generic
  `af-reviewer` with the checklist `references/axis-ui.md`. No separate UI reviewer agent. A
  change without a `ui` path gets no `ui` axis and no "UI review: not run" line (the line is
  removed from the record format).
- **Screenshots first:** before the axis runs, the orchestrator captures one image per state
  that the end-to-end tests check, in light and dark mode (`npm run e2e:shots`; in core from a
  product made by `factory init`), plus the changed baselines as before and after. If they
  cannot be captured, the review stops.
- **Checklist and severities:** (1) catalogue and E1–E10, (2) `UX-…` rules – P0 for a MUST
  rule, P1 otherwise; (3) fit to the job per user story and (4) end-to-end coverage of
  acceptance states – P1; (5) adopted patterns (Impeccable anti-patterns and the critique
  rubric's cognitive-load and heuristic questions) and (6) Vercel's web interface guidelines –
  at most P2 unless they are also a `UX-…` or E rule. Rules marked `Checked by: review (ui)` in
  `UX.md` and `DESIGN.md` are this axis's.
- **Adopted, not depended on:** Vercel `web-interface-guidelines` `command.md` is vendored
  unchanged as a reference file of `af-code-review` (MIT, pinned commit and SHA-256 checked by
  a core test). Impeccable's anti-patterns and rubric are adapted into
  `references/ui-patterns.md` with the Apache-2.0 licence and a modification notice; the
  deterministic ones became lint rules. Neither tool runs in core or products.
- **Visual baselines:** the end-to-end state helper `web/e2e/state.ts` (`checkState`) settles
  a state (fixed clock, fonts, finite animations, springs), scans it with axe and compares a
  screenshot of the viewport with its baseline in light and dark mode. Baselines are rendered
  only on Linux in the Playwright container pinned by digest
  (`mcr.microsoft.com/playwright:v1.65.1-noble@sha256:1507cbfc…5579`): CI (the product job
  `Web`, core's `Template smoke`) compares and, on a difference, uploads the differences and
  the new baselines as artefacts; `npm run e2e:accept -- <run id>` takes them from a CI run,
  `npm run e2e:update` renders them locally with Docker. Elsewhere the comparison is skipped.
  CI never commits.
- **Protected gates:** the `Catalogue` job protects `web/e2e/state.ts`,
  `web/playwright.config.ts`, the baseline scripts and the showcase baselines; lint in `e2e/`
  forbids Playwright's and axe's own imports outside the helper, `.skip`, `.only`, `.fail`, own
  screenshots and scans, and a `test.fixme` without a link to an ai-factory-core issue.
- **Anti-slop lint:** gradients and gradient text, CSS animation classes, `transition-all`
  (also in the catalogue), one-sided thick borders, letter spacing and line height overrides,
  justified text, clip-path shapes and a card in a card fail in product code.
- **Quarterly scan:** every quarter the vault's research step scans community UI patterns
  (Impeccable, Vercel and others); what is worth adopting reaches core as pull requests to
  `UX.md`, the E rules, lint or the checklist, with sources, pins and licences.
- **Language exception:** the maintainer's override reasons are quoted verbatim, in the
  language given, after `overridden:` in review records and pull request descriptions; the
  `standards` axis does not flag them (third exception after ADR-0023 and ADR-0036).
- **Superseding ADR-0015 on acceptance:** Impeccable and ui-ux-pro-max leave the UI set as
  tools. Motion skills and kits (Emil Kowalski's skills, Motion AI Kit), Figma and Mobbin MCP
  move to the decision of F2.2.

### Consequences
- Good: every UI change is reviewed on its screens against the organisation's rules; the fit
  to each user story is judged, not only conformance.
- Good: visual side effects are visible as image diffs and need an explicit update.
- Good: the end-to-end gates cannot be weakened by a product.
- Good: no external UI tool at runtime; community knowledge enters through reviewed PRs.
- Bad: one more reviewer with images per UI change (cost); screenshots need the application to
  build and its tests to pass.
- Bad: baselines churn with intended visual changes, and a developer without Docker needs a CI
  run to update them.
- Bad: the image digest and the Playwright pin must move together (a core test enforces it).
- Bad: a screenshot covers the viewport; a state below the fold must be scrolled into view by
  its test.

### Confirmation
- Generator tests (`generator/tests/test_sync.py`, class `ui`); `Init smoke` asserts the class
  in a `react` product.
- `scripts/tests/test_check_catalogue_changes.py` (protected gates),
  `scripts/tests/test_playwright_pins.py` (digest and version),
  `scripts/tests/test_ui_references.py` (pins and licences), `scripts/tests/test_design_rules.py`
  (`review (ui)` label).
- `eslint.rules.test.ts` (anti-slop and end-to-end rules, seeded violations); Template smoke in
  the container with the baselines of the catalogue showcase and the reference application.
- `af-code-review` evals in `specs/061-ui-review-gates/evals-results.md`.

## Pros and Cons of the Options

### Tool no, patterns yes
- Good: one voice on style; adopted knowledge is versioned and reviewed in core.
- Bad: the quarterly scan is manual work.

### Plus `detect`
- Good: an automated scan of the running page.
- Bad: a second rule set that disagrees with the catalogue on purpose (it names the
  organisation font as overused); a sandboxed native binary in CI; most of its deterministic
  rules are already lint rules here.

### Plus `critique`
- Good: a ready-made review prompt.
- Bad: the generic reviewer with core's checklist already covers it; another external
  dependency on a fast-moving tool.

### Review without screenshots
- Good: cheaper and simpler.
- Bad: the fit to the job, hierarchy and density cannot be judged from code.

### Snapshots in core only
- Good: fewer baselines.
- Bad: product screens change unseen; one mechanism in both is simpler than two.

## More Information
- Accepted by the maintainer on 2026-12-01 after the implementation merged in #71
  (issue #61); supersedes ADR-0015. Override reasons quoted verbatim are data in their own
  language under constitution VIII (amended to 1.2.0 with this acceptance).
- Amends ADR-0030 (axis `ui`, the record format without the UI line, verbatim overrides) and
  ADR-0017 (file class `ui`, core's own classes in its profile).
- Issue #61, spec `specs/061-ui-review-gates/` (Clarifications, plan decisions 1–12 and the
  implementation notes, research R1–R5).
- Vault reviews "Krytyczna analiza Impeccable i alternatyw 2026-11-30" and "Piny 5c – kontener
  Playwright, wzorce Impeccable i Vercel 2026-12-01" (research-agent).
- https://github.com/vercel-labs/web-interface-guidelines `434b7f9`, 2026-10-05, MIT;
  https://github.com/pbakaus/impeccable `skill-v4.12.0` = `e8bb443`, 2026-11-28, Apache-2.0;
  https://github.com/microsoft/playwright v1.65.1 `bbd9483`, image built 2026-11-13.
- The comparison is strict: a per-pixel threshold of 1 % and at most 250 differing pixels per
  capture (0.02 %), after control runs in CI showed rendering noise at an exact comparison
  (9–13 pixels of glyph edges, about 200 pixels of a blurred popup shadow). The current limit
  is 25 pixels per capture (tightened by #70, 2026-12-01): the ~200 pixels were the edge of a
  Select popup whose position differs by a sub-pixel between runs, and `checkState` now rounds
  popup positions. Tighten it when the noise disappears; loosen it only for noise, never for a cause
  in the page.
- Revisit when pilot reviews keep missing the same aesthetic problem (a candidate for lint or
  a new E rule), when a container runtime is available on every developer machine, or when the
  screenshot comparison produces differences without a cause in the page.
