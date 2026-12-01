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
| R2-1 | P1 | spec | scripts/ci/check_catalogue_changes.py:88 | AC US1/3, FR-003 | Pull requests into `main` are skipped, so a `hotfix/` branch can change the catalogue and the lock; the spec allows only a `sync/` head. | fixed in `18e9850` |
| R2-2 | P2 | standards | stacks/react/catalogue/ui/theme-provider.tsx:60 | GR-LOG-002 | The R1-1 fix logs with `console.warn` in code products cannot change; diagnostics go through a configured logger. | fixed in `18e9850` |
| R2-3 | P2 | standards | scripts/ci/check_catalogue_changes.py:70 | VI | A neutralised lint step (`… \|\| true`, `; true`, `--max-warnings=9999`) still passes the prefix match. | fixed in `18e9850` |
| R2-4 | P2 | standards | scripts/ci/check_catalogue_changes.py:85 | VI | Any branch named `sync/…` skips the check; nothing proves that its content comes from core. | fixed in `18e9850` |
| R2-5 | P2 | spec | docs/tech.md:56 | FR-012 | FR-012 names `motion` among the pins; it is not pinned and the deviation is not recorded. | fixed in `9426b7a` |
| R2-6 | P3 | standards | stacks/react/template/eslint.config.js:112 | – | The black/white class pattern also matches `font-black`. | fixed in `18e9850` |
| R2-7 | P3 | standards | stacks/react/template/eslint.config.js:48 | – | `@radix-ui/themes` repeats a pattern of the primitives group. | fixed in `18e9850` |
| R2-8 | P3 | spec | specs/062-design-system-foundation/tasks.md:36 | I | The catalogue showcase and the `af-prototype` reference change are not in `tasks.md` or the plan. | fixed in `18e9850` |
| R2-9 | P3 | spec | stacks/common/template/docs/structure.md:23 | II | The product's `docs/structure.md` does not mention `.factory/design/tokens/` or `.factory/ui.lock.json`. | fixed in `18e9850` |
| R2-10 | P3 | spec | docs/tech.md:23 | II | The "Product checks" row does not list `check_catalogue_changes.py`. | fixed in `18e9850` |
| R2-11 | P3 | spec | specs/062-design-system-foundation/spec.md:285 | FR-012 | The Sources table lacks the Geist and `actions/upload-artifact` pins. | fixed in `18e9850` |

Verdict: blocked

## Round 3 – 2026-11-30 – `18e9850`

Axes: spec, standards

R2-5 appears again as R3-5.

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P0 | standards | skills/af-ui/evals/evals.json:25 | VIII, ADR-0023 | The `expected_output` of the three `pl-*` evals is in Polish; only eval inputs may be. | fixed in `9426b7a` |
| R3-2 | P1 | spec | scripts/ci/check_catalogue_changes.py:81 | AC US1/3, FR-003 | A release from `develop` into `main` is skipped, but AC US1/3, FR-003 and FR-20 allow only a `sync/` head. | fixed in `9426b7a` |
| R3-3 | P1 | standards | stacks/react/template/e2e/tasks.spec.ts:88 | ADR-0024 | The two motion tests end without the axe scan that every page test needs. | fixed in `9426b7a` |
| R3-4 | P2 | spec | docs/tech.md:90 | II | The docs and ADR-0031 do not say that a release into `main` is skipped and a hotfix is checked. | fixed in `9426b7a` |
| R3-5 | P2 | spec | specs/062-design-system-foundation/spec.md:246 | FR-012 | FR-012 still requires a `motion` pin; the deviation is only in the plan. | fixed in `9426b7a` |
| R3-6 | P2 | standards | stacks/react/catalogue/ui/theme-provider.tsx:40 | – | `persisted` is read nowhere and the storage-refused paths have no test. | fixed in `9426b7a` |
| R3-7 | P3 | spec | specs/062-design-system-foundation/plan.md:74 | I | Decision 3 still says the check skips `main` targets. | fixed in `9426b7a` |
| R3-8 | P3 | spec | specs/062-design-system-foundation/tasks.md:26 | I | T008 names `generator/tests/test_init.py`; the tests are in `test_catalogue.py`. | fixed in `9426b7a` |
| R3-9 | P3 | standards | stacks/react/template/scripts/tokens.mjs:289 | – | Any read error of `tokens.css` is reported as a mismatch. | fixed in `9426b7a` |
| R3-10 | P3 | standards | scripts/ci/check_catalogue_changes.py:13 | – | `web/scripts/check-licenses.mjs` is not protected, although the docstring says no check can be neutralised. | fixed in `9426b7a` |
| R3-11 | P3 | standards | stacks/react/template/e2e/catalogue.spec.ts:6 | – | `expectAccessible` is copied in two specs. | fixed in `9426b7a` |
| R3-12 | P3 | standards | stacks/react/template/scripts/check-licenses.mjs:4 | – | Comment wrapping in `check-licenses.mjs` and `check_catalogue_changes.py`. | fixed in `9426b7a` |

Verdict: blocked

## Round 4 – 2026-11-30 – `9426b7a`

Axes: spec, standards

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R4-1 | P2 | standards | stacks/react/template/eslint.config.js:78 | VI, FR-20 | Inline `eslint-disable` comments or a nested `eslint.config.js` can switch off the catalogue rules without touching a protected file. | open |
| R4-2 | P2 | spec | specs/062-design-system-foundation/spec.md:276 | SC-001 | SC-001 still says every pull request outside a `sync/` branch fails; the amended FR-003 also skips a release into `main`. | fixed in `48e6647` |
| R4-3 | P2 | spec | specs/062-design-system-foundation/spec.md:82 | AC US1/3 | The amendments during implementation need the maintainer's explicit yes before merge. | open |
| R4-4 | P3 | spec | specs/062-design-system-foundation/tasks.md:25 | I | T010 still lists "`main` target skipped". | fixed in `48e6647` |
| R4-5 | P3 | spec | specs/062-design-system-foundation/plan.md:197 | I | The "Protected paths" note leaves out `web/scripts/check-licenses.mjs`. | fixed in `48e6647` |
| R4-6 | P3 | standards | generator/factory/init.py:158 | – | A `managed:` entry inside the catalogue directories is not refused at init. | fixed in `48e6647` |

Verdict: pass with remarks

## Round 5 – 2026-11-30 – `48e6647`

Axes: spec, standards

R4-1 appears again as R5-2 (inline configuration comments), R4-3 as R5-1.

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R5-1 | P2 | spec | specs/062-design-system-foundation/spec.md:82 | AC US1/3 | The amendments during implementation (release exception, `motion` pin) still need the maintainer's explicit yes before merge. | open |
| R5-2 | P2 | standards | scripts/ci/check_catalogue_changes.py:61 | VI, FR-20 | An inline configuration comment (`/* eslint no-restricted-imports: "off" */`) still switches the rules off; the check only looks for `eslint-disable`. | fixed in `beab3a0` |
| R5-3 | P3 | standards | scripts/ci/check_catalogue_changes.py:102 | – | Quoted paths in `git diff` (`+++ "b/…"`) are not scanned. | fixed in `beab3a0` |
| R5-4 | P3 | spec | scripts/ci/check_catalogue_changes.py:59 | I | The guarded rules include `import-x/no-restricted-paths` (feature boundaries, ADR-0024), but the docs call them catalogue or token rules. | fixed in `beab3a0` |
| R5-5 | P3 | spec | docs/tech.md:187 | II | The docs and ADR-0031 do not say that init also refuses a `managed:` file inside the catalogue directories. | fixed in `beab3a0` |

Verdict: pass with remarks

## Round 6 – 2026-11-30 – `beab3a0`

Axes: spec, standards

R5-1 appears again as R6-1.

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R6-1 | P2 | spec | specs/062-design-system-foundation/spec.md:82 | AC US1/3 | The amendments during implementation still need the maintainer's explicit yes before merge. | open |
| R6-2 | P2 | standards | scripts/ci/check_catalogue_changes.py:64 | VI, FR-20 | A directive in a block comment that starts on the next line (`/*` then `eslint-disable …`) is not detected. | fixed in `733af7a` |
| R6-3 | P3 | spec | docs/adr/ADR-0032-visual-foundation-base-ui-rhea-geist-dark-mode-and-motion.md:49 | II | "The motion tests measure transforms instead" is stale; Confirmation leaves out `e2e/catalogue.spec.ts`. | fixed in `733af7a` |
| R6-4 | P3 | spec | docs/requirements/requirements.md:37 | FR-20 | FR-20 says the lock covers the tokens; `.factory/design/` is protected by the CI check, not by the lock. | fixed in `733af7a` |
| R6-5 | P3 | spec | specs/062-design-system-foundation/tasks.md:53 | I | T023 is still unchecked. | fixed in `733af7a` |
| R6-6 | P3 | standards | stacks/react/template/eslint.config.js:86 | FR-20 | `.js` and `.jsx` files under `src/` escape the catalogue and token rules. | fixed in `733af7a` |
| R6-7 | P3 | standards | .gitattributes | – | Core does not keep the catalogue in LF, so a CRLF checkout of core writes CRLF hashes into products' locks. | fixed in `733af7a` |
| R6-8 | P3 | standards | stacks/react/template/e2e/tasks.spec.ts:78 | – | The test name "(the checks below can fail)" does not say what the test proves. | fixed in `733af7a` |

Verdict: pass with remarks

## Round 7 – 2026-11-30 – `733af7a`

Axes: spec, standards

R6-1 appears again as R7-1.

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R7-1 | P2 | spec | specs/062-design-system-foundation/spec.md:82 | AC US1/3 | The amendments during implementation still need the maintainer's explicit yes before merge. | open |
| R7-2 | P2 | standards | scripts/ci/check_catalogue_changes.py:66 | VI, FR-20 | The comment scan takes `//` and `/*` inside string literals for comments, so a directive after such a string is missed (a regression from the line scan). | fixed in `9878f06` |
| R7-3 | P2 | standards | stacks/react/template/eslint.config.js:42 | VI, FR-006, FR-20 | A CSS file outside `src/styles/` or a `<style>` in `index.html` can override the organisation token values. | fixed in `9878f06` |
| R7-4 | P3 | standards | stacks/react/template/eslint.config.js:86 | FR-20 | `.mjs`, `.cjs`, `.mts` and `.cts` files under `src/` escape the catalogue, token and boundary rules. | fixed in `9878f06` |
| R7-5 | P3 | spec | docs/structure.md:41 | II | `docs/structure.md` describes the core `.gitattributes` as holding only `merge=union`. | fixed in `9878f06` |

Verdict: pass with remarks

## Round 8 – 2026-11-30 – `9878f06`

Axes: spec, standards

R7-1 appears again as R8-2.

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R8-1 | P1 | standards | stacks/react/template/eslint.rules.test.ts:16 | ADR-0024, VI, FR-004 | No test shows that a guarded rule still fires under an ESLint comment or a nested configuration when ESLint runs with the `lint` script's flags. | fixed in `b263bd5` |
| R8-2 | P2 | spec | specs/062-design-system-foundation/spec.md:82 | AC US1/3 | The amendments during implementation still need the maintainer's explicit yes before merge. | open |
| R8-3 | P2 | standards | stacks/react/template/eslint.config.js:62 | VI, FR-006, FR-20 | A JSX `<style>` or `<link rel="stylesheet">`, a stylesheet outside `web/src/` or a package stylesheet import can still override the tokens. | fixed in `b263bd5` |
| R8-4 | P3 | standards | stacks/react/template/scripts/check-catalogue.mjs:22 | – | `walk` swallows every read error, not only a missing directory. | fixed in `b263bd5` |
| R8-5 | P3 | spec | docs/adr/ADR-0032-visual-foundation-base-ui-rhea-geist-dark-mode-and-motion.md:42 | II | ADR-0032 names two darkened values; `destructive` is the third. | fixed in `b263bd5` |
| R8-6 | P3 | spec | docs/tech.md:84 | II | `docs/tech.md` describes `check-catalogue.mjs` only as the lock check. | fixed in `b263bd5` |
| R8-7 | P3 | spec | specs/062-design-system-foundation/tasks.md:31 | I | T013 still says to add `shadcn` and to change the template's `globals.css`. | fixed in `b263bd5` |

Verdict: blocked

## Round 9 – 2026-11-30 – `b263bd5`

Axes: spec, standards

R8-2 appears again as R9-1.

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R9-1 | P2 | spec | specs/062-design-system-foundation/spec.md:82 | AC US1/3 | The amendments during implementation still need the maintainer's explicit yes before merge. | open |
| R9-2 | P2 | standards | scripts/ci/check_catalogue_changes.py:72 | VI, FR-20 | Only the `lint` script is held exact; a `prelint` or install lifecycle script could rewrite the lint configuration in CI. | fixed in `1f0b1ab` |
| R9-3 | P3 | spec | docs/adr/ADR-0031-design-system-catalogue-owned-by-core.md:59 | II | ADR-0031, the plan and the stack docs do not describe the stylesheet scan of all of `web/` and the ESLint bans on stylesheet imports and `<style>`/`<link>`. | fixed in `1f0b1ab` |
| R9-4 | P3 | standards | stacks/react/template/eslint.config.js:76 | – | Every JSX `<link>` is banned, also non-style links such as `rel="icon"`. | fixed in `1f0b1ab` |

Verdict: pass with remarks

## Round 10 – 2026-11-30 – `1f0b1ab`

Axes: spec, standards

R9-1 appears again as R10-1.

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R10-1 | P2 | spec | specs/062-design-system-foundation/spec.md:82 | AC US1/3, FR-003 | The amendments during implementation still need the maintainer's explicit yes, and they do not describe the full reach of the `Catalogue` job (lint configuration, enforcing scripts, every npm script). | open |
| R10-2 | P2 | spec | docs/adr/ADR-0031-design-system-catalogue-owned-by-core.md:129 | ADR-0024, ADR-0015 | Accepted ADR-0024 (product `DESIGN.md`) and ADR-0015 (Impeccable owns `DESIGN.md`) conflict with the change until ADR-0031 is accepted or they are superseded. | open |
| R10-3 | P2 | standards | stacks/react/template/scripts/check-catalogue.mjs:81 | VI, FR-20 | The `index.html` and JSX stylesheet-link checks miss `rel = "stylesheet"`, `rel="alternate stylesheet"` and `rel={"stylesheet"}`. | fixed in `ecc6061` |
| R10-4 | P3 | spec | stacks/react/sections/tech.md:30 | II | The product docs tell developers to regenerate `tokens.css`, which is a catalogue file delivered by core; the CI row omits the protected lint configuration and npm scripts. | fixed in `ecc6061` |
| R10-5 | P3 | spec | stacks/react/catalogue/README.md:5 | II | The catalogue README says every file lands in `web/src/components/ui/`; the stylesheet goes to `web/src/styles/`. | fixed in `ecc6061` |
| R10-6 | P3 | standards | scripts/ci/check_catalogue_changes.py:87 | – | `lint_problems` checks every script; one loop over `SCRIPTS` would do. | fixed in `ecc6061` |
| R10-7 | P3 | standards | stacks/react/template/tokens.rules.test.ts:56 | – | The contrast maths has no reference test (for example white on black = 21:1). | fixed in `ecc6061` |

Verdict: pass with remarks

## Round 11 – 2026-11-30 – `ecc6061`

Axes: spec, standards

R10-1 appears again as R11-1, R10-2 as R11-2.

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R11-1 | P2 | spec | specs/062-design-system-foundation/spec.md:82 | AC US1/3, FR-003, FR-012 | The amendments during implementation (release exception, reach of the `Catalogue` job, `motion` not pinned) still need the maintainer's explicit yes before merge. | open |
| R11-2 | P2 | spec | docs/adr/ADR-0031-design-system-catalogue-owned-by-core.md:127 | VII, ADR-0024, ADR-0015 | ADR-0031 amends accepted ADR-0024 and narrows accepted ADR-0015 while it is only `proposed`. | open |
| R11-3 | P2 | standards | stacks/react/template/eslint.rules.test.ts:107 | ADR-0024, FR-004 | No test covers the template-literal branch of the stylesheet-link selector. | fixed in `a282dab` |
| R11-4 | P3 | spec | stacks/react/sections/tech.md:30 | II | The product docs present `npm run tokens` as a comparison; it rewrites a catalogue file (`npm run tokens -- --check` compares). | fixed in `a282dab` |
| R11-5 | P3 | spec | stacks/react/sections/structure.md:59 | AC US4/2, AC US4/3 | Removing the reference slice deletes the only mode-toggle and reduced-motion e2e tests, without a warning. | fixed in `a282dab` |
| R11-6 | P3 | standards | stacks/react/template/scripts/tokens.mjs:43 | – | `design/` in core and `.factory/design/` in products are not held to LF; a CRLF checkout breaks the frontmatter parse. | fixed in `a282dab` |
| R11-7 | P3 | standards | stacks/react/template/scripts/tokens.mjs:204 | – | `renderDtcg` repeats the font fallback lists, and the mono list has drifted. | fixed in `a282dab` |
| R11-8 | P3 | standards | stacks/react/template/src/app/CatalogueShowcase.tsx:47 | – | Section ids come from titles; a title with a space breaks `aria-labelledby`. | fixed in `a282dab` |

Verdict: pass with remarks

## Round 12 – 2026-11-30 – `a282dab`

Axes: spec, standards

R11-1 appears again as R12-1, R11-2 as R12-2.

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R12-1 | P2 | spec | specs/062-design-system-foundation/spec.md:82 | AC US1/3, FR-003, FR-012 | The amendments during implementation (release exception, reach of the `Catalogue` job, `motion` not pinned) wait for the maintainer's explicit yes before merge. | overridden: the maintainer approved the amendments on 2026-11-30 ("Zatwierdzam") |
| R12-2 | P2 | spec | docs/adr/ADR-0031-design-system-catalogue-owned-by-core.md:127 | VII, ADR-0024, ADR-0015 | ADR-0031 amends accepted ADR-0024 and narrows accepted ADR-0015 while it is only `proposed`. | overridden: the maintainer keeps ADR-0031, ADR-0032 and FR-20 proposed ("Zostaw proposed"); their status is decided in the ADR review, ADR-0015 in #61 |
| R12-3 | P3 | standards | stacks/react/template/scripts/tokens.mjs:296 | FR-20 | On a mismatch, `--check` tells a product developer to run `npm run tokens`, which rewrites a protected catalogue file. | open |
| R12-4 | P3 | spec | docs/tech.md:95 | II | `docs/tech.md` and `docs/structure.md` describe LF only for the catalogue, not for `design/` and `.factory/design/`. | open |

Verdict: pass with remarks
