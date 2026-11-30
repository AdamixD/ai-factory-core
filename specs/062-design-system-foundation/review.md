# Review record: 062-design-system-foundation

Core has no file classes (`.factory/file-classes.json` is empty for `kind: core`), so each
round runs the `spec` and `standards` axes. Each axis ran in a fresh general-purpose
sub-agent given the `af-reviewer` prompt and its axis checklist (the agent is not loadable in
the authoring session).

## Round 1 – 2026-11-30 – `3bcc228`

Axes: spec, standards

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | standards | stacks/react/catalogue/ui/theme-provider.tsx:58 | GR-ERR-001 | The `catch` in `setTheme` holds only a comment; every product would carry the violation and cannot fix it. | fixed in `2dd0fe3` |
| R1-2 | P1 | spec | stacks/react/template/e2e/tasks.spec.ts | FR-009, FR-007, US4 | Only the reference slice is rendered in light and dark; select, checkbox, textarea, dropdown-menu, tooltip, separator and label are never rendered, and there is no catalogue showcase. | fixed in `2dd0fe3` |
| R1-3 | P1 | spec | docs/tech.md:19 | II, FR-013 | `af-ui` is missing from the product skills in `docs/tech.md` and `docs/structure.md`. | fixed in `2dd0fe3` |
| R1-4 | P2 | standards | scripts/ci/check_catalogue_changes.py:31 | VI | `web/package.json` (the `lint` script that runs the checks) and `web/eslint.config.js` (the FR-20 rules) are not protected. | fixed in `2dd0fe3` |
| R1-5 | P2 | standards | stacks/react/template/scripts/check-licenses.mjs:15 | ADR-0024 | No test shows that OFL-1.1 stays rejected outside font packages. | fixed in `2dd0fe3` |
| R1-6 | P2 | spec | docs/tech.md:175 | II | The `factory init` v0 section does not mention the catalogue, the index, the lock or the new Init smoke assertions. | fixed in `2dd0fe3` |
| R1-7 | P2 | spec | stacks/react/template/scripts/tokens.mjs:222 | FR-011, US6 | The DTCG export keeps only `spacing.unit`, not the spacing steps of `DESIGN.md`. | fixed in `2dd0fe3` |
| R1-8 | P2 | spec | specs/062-design-system-foundation/spec.md:205 | spec Edge Cases | Line endings and file modes of catalogue files (hash over bytes) are not documented. | fixed in `2dd0fe3` |
| R1-9 | P2 | spec | docs/adr/ADR-0031-design-system-catalogue-owned-by-core.md:116 | ADR-0015 | ADR-0015 makes Impeccable the owner of `DESIGN.md`; ADR-0031 does not say it narrows that. | fixed in `2dd0fe3` |
| R1-10 | P3 | standards | stacks/react/template/tokens.rules.test.ts:59 | – | The composite loop hard-codes the dark opacity of one pair. | fixed in `2dd0fe3` |
| R1-11 | P3 | standards | stacks/react/catalogue/ui/NOTICE.md:3 | – | The MIT notice does not name `styles/shadcn.css`. | fixed in `2dd0fe3` |
| R1-12 | P3 | standards | generator/factory/catalogue.py:54 | – | `"." in path.parts` is never true; `registryDependencies` read three times in one expression. | fixed in `2dd0fe3` |
| R1-13 | P3 | spec | specs/062-design-system-foundation/spec.md:49 | FR-005 | "Five" motion tokens, but three durations and three curves are listed. | fixed in `2dd0fe3` |
| R1-14 | P3 | spec | docs/adr/ADR-0032-visual-foundation-base-ui-rhea-geist-dark-mode-and-motion.md:48 | ADR-0032 | "Every end-to-end test runs … with an axe scan", but the motion tests do not scan. | fixed in `2dd0fe3` |

Verdict: blocked

## Round 2 – 2026-11-30 – `2dd0fe3`

Axes: spec, standards

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P1 | spec | scripts/ci/check_catalogue_changes.py:88 | AC US1/3, FR-003 | Pull requests into `main` are skipped, so a `hotfix/` branch can change the catalogue and the lock; the spec allows only a `sync/` head. | open |
| R2-2 | P2 | standards | stacks/react/catalogue/ui/theme-provider.tsx:60 | GR-LOG-002 | The R1-1 fix logs with `console.warn` in code products cannot change; diagnostics go through a configured logger. | open |
| R2-3 | P2 | standards | scripts/ci/check_catalogue_changes.py:70 | VI | A neutralised lint step (`… \|\| true`, `; true`, `--max-warnings=9999`) still passes the prefix match. | open |
| R2-4 | P2 | standards | scripts/ci/check_catalogue_changes.py:85 | VI | Any branch named `sync/…` skips the check; nothing proves that its content comes from core. | open |
| R2-5 | P2 | spec | docs/tech.md:56 | FR-012 | FR-012 names `motion` among the pins; it is not pinned and the deviation is not recorded. | open |
| R2-6 | P3 | standards | stacks/react/template/eslint.config.js:112 | – | The black/white class pattern also matches `font-black`. | open |
| R2-7 | P3 | standards | stacks/react/template/eslint.config.js:48 | – | `@radix-ui/themes` repeats a pattern of the primitives group. | open |
| R2-8 | P3 | spec | specs/062-design-system-foundation/tasks.md:36 | I | The catalogue showcase and the `af-prototype` reference change are not in `tasks.md` or the plan. | open |
| R2-9 | P3 | spec | stacks/common/template/docs/structure.md:23 | II | The product's `docs/structure.md` does not mention `.factory/design/tokens/` or `.factory/ui.lock.json`. | open |
| R2-10 | P3 | spec | docs/tech.md:23 | II | The "Product checks" row does not list `check_catalogue_changes.py`. | open |
| R2-11 | P3 | spec | specs/062-design-system-foundation/spec.md:285 | FR-012 | The Sources table lacks the Geist and `actions/upload-artifact` pins. | open |

Verdict: blocked
