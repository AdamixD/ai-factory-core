# Review record: 062-design-system-foundation

Core has no file classes (`.factory/file-classes.json` is empty for `kind: core`), so each
round runs the `spec` and `standards` axes. Each axis ran in a fresh general-purpose
sub-agent given the `af-reviewer` prompt and its axis checklist (the agent is not loadable in
the authoring session).

## Round 1 – 2026-11-30 – `3bcc228`

Axes: spec, standards

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | standards | stacks/react/catalogue/ui/theme-provider.tsx:58 | GR-ERR-001 | The `catch` in `setTheme` holds only a comment; every product would carry the violation and cannot fix it. | open |
| R1-2 | P1 | spec | stacks/react/template/e2e/tasks.spec.ts | FR-009, FR-007, US4 | Only the reference slice is rendered in light and dark; select, checkbox, textarea, dropdown-menu, tooltip, separator and label are never rendered, and there is no catalogue showcase. | open |
| R1-3 | P1 | spec | docs/tech.md:19 | II, FR-013 | `af-ui` is missing from the product skills in `docs/tech.md` and `docs/structure.md`. | open |
| R1-4 | P2 | standards | scripts/ci/check_catalogue_changes.py:31 | VI | `web/package.json` (the `lint` script that runs the checks) and `web/eslint.config.js` (the FR-20 rules) are not protected. | open |
| R1-5 | P2 | standards | stacks/react/template/scripts/check-licenses.mjs:15 | ADR-0024 | No test shows that OFL-1.1 stays rejected outside font packages. | open |
| R1-6 | P2 | spec | docs/tech.md:175 | II | The `factory init` v0 section does not mention the catalogue, the index, the lock or the new Init smoke assertions. | open |
| R1-7 | P2 | spec | stacks/react/template/scripts/tokens.mjs:222 | FR-011, US6 | The DTCG export keeps only `spacing.unit`, not the spacing steps of `DESIGN.md`. | open |
| R1-8 | P2 | spec | specs/062-design-system-foundation/spec.md:205 | spec Edge Cases | Line endings and file modes of catalogue files (hash over bytes) are not documented. | open |
| R1-9 | P2 | spec | docs/adr/ADR-0031-design-system-catalogue-owned-by-core.md:116 | ADR-0015 | ADR-0015 makes Impeccable the owner of `DESIGN.md`; ADR-0031 does not say it narrows that. | open |
| R1-10 | P3 | standards | stacks/react/template/tokens.rules.test.ts:59 | – | The composite loop hard-codes the dark opacity of one pair. | open |
| R1-11 | P3 | standards | stacks/react/catalogue/ui/NOTICE.md:3 | – | The MIT notice does not name `styles/shadcn.css`. | open |
| R1-12 | P3 | standards | generator/factory/catalogue.py:54 | – | `"." in path.parts` is never true; `registryDependencies` read three times in one expression. | open |
| R1-13 | P3 | spec | specs/062-design-system-foundation/spec.md:49 | FR-005 | "Five" motion tokens, but three durations and three curves are listed. | open |
| R1-14 | P3 | spec | docs/adr/ADR-0032-visual-foundation-base-ui-rhea-geist-dark-mode-and-motion.md:48 | ADR-0032 | "Every end-to-end test runs … with an axe scan", but the motion tests do not scan. | open |

Verdict: blocked
