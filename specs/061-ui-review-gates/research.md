# Research: UI review and quality gates (issue #61)

Facts gathered on 2026-12-01 for the plan. Pins come from the vault review "Piny 5c – kontener
Playwright, wzorce Impeccable i Vercel 2026-12-01" (research-agent); upstream content was read as
data through the GitHub API and never executed. Facts about `impeccable detect` from the
withdrawn plan (`specs/061-ui-quality/research.md` on `feat/61-ui-quality`, not merged) are not
needed: Impeccable is no longer a dependency.

## R1 Playwright container for baselines

- Image `mcr.microsoft.com/playwright:v1.65.1-noble`, built 2026-11-13T22:40:52Z from tag
  `v1.65.1` (`bbd948344ea9a60bf1e6f125c02ca99b2b51593b`, Apache-2.0), Ubuntu 24.04. The tag is
  mutable; the pin is the multi-arch digest
  `sha256:1507cbfc550a63a6b7396791ca4f00df17beb56342d2447b3f106c306f525579`
  (linux/amd64 `sha256:766137e2…dd0a9`, linux/arm64 `sha256:56be08ac…aba4`).
- Node 26 (NodeSource `node_26.x`), the template's `.nvmrc` major; Chromium 159.0.8154.6 (revision
  1255, the build Playwright 1.65.1 expects) under `/ms-playwright`; `@playwright/test` is not in
  the image, so the image version must equal the template's `@playwright/test` pin (1.65.1).
- Fonts in the image: Liberation, Noto Color Emoji, Unifont, IPA Gothic, WenQuanYi Zen Hei, TLWG
  Loma, FreeFont, X fonts – no Geist; the catalogue self-hosts Geist (`@fontsource-variable/geist`),
  so screenshots do not depend on system fonts.
- Playwright's own CI guide runs tests in this image with GitHub Actions `container:` (then
  `setup-node`, `npm ci`, `npx playwright test`); `--ipc=host` is recommended for Chromium.
- Determinism (Playwright docs): render baselines only in the container; `toHaveScreenshot`
  defaults `animations: "disabled"`, `caret: "hide"`, `scale: "css"`, `threshold: 0.2`;
  `snapshotPathTemplate` sets the path (we drop `{platform}`, Linux only); `ignoreSnapshots` skips
  comparisons; `mask` and `stylePath` for volatile parts; `page.clock.setFixedTime` for dates.
- To verify in implementation (TODO from the note): `node -v` and fonts inside the image, a real
  `container:` run with `setup-node` from `.nvmrc`, and which files `--update-snapshots=changed`
  writes for a missing baseline.

## R2 Impeccable patterns (adopted, not depended on)

- Source: `pbakaus/impeccable` `skill-v4.12.0` = `e8bb44356318379e054dc61c46b1340060945d4f`
  (Apache-2.0; `skill-v4.12.1` appeared 2026-11-30 – the quarterly scan picks up later changes).
  Files read: `crates/live/assets/antipatterns.json` (blob `d0eb4b95`, the 62 rules: id, name,
  category slop or quality, description, optional severity), `skill/reference/critique-rubric.md`
  (blob `525c60a3`), `skill/reference/critique.md` (blob `0327dc45`), `LICENSE` (Apache-2.0, no
  copyright line), `NOTICE.md` (covers only third-party items we do not adapt).
- Classification for products built from the locked catalogue (palette, fonts, radius and type
  scale reset in the theme; arbitrary values, colour literals and shadows outside the catalogue
  already fail lint):
  - **Already enforced** by the theme reset, the token lint or the catalogue: `ai-color-palette`,
    `cream-palette`, `design-system-*`, `overused-font`, `tiny-text`, `undersized-ui-text`,
    `hard-offset-shadow`, `dark-glow`, `gpt-thin-border-wide-shadow`, `low-contrast` (token test).
  - **New lint rules** (class or JSX patterns in product code): gradients of any kind
    (`gradient-text`, `radial-halo`, `radial-spotlight-glow`, `repeating-stripes-gradient`,
    `codex-grid-background`), CSS animation classes (`bounce-easing`, `pulsing-dot`,
    `blinking-cursor`, `marquee`; the catalogue's Spinner and Skeleton remain), `transition-all`,
    one-sided thick borders (`side-tab`, `border-accent-on-rounded`), letter spacing and line
    height overrides (`extreme-negative-tracking`, `wide-tracking`, `tight-leading`), justified
    text (`justified-text`), `clip-path` utilities (`organic-clip-path`), a `Card` inside a `Card`
    in one file (`nested-cards`).
  - **Already covered by the end-to-end scan** (axe) or the browser: `broken-image`,
    `skipped-heading`, `script-error` (the e2e tests fail on page errors).
  - **Reviewer only** (checklist items): `monotonous-spacing`, `cramped-padding`, `line-length`,
    `icon-tile-stack`, `hero-eyebrow-chip`, `kicker-above-heading`, `numbered-section-labels`,
    `heading-rhythm`, `all-caps-body`, `aphoristic-cadence`, `em-dash-overuse`,
    `marketing-buzzword`, `theater-slop-phrase`, `oversized-h1`, `flat-type-hierarchy`,
    `gray-on-color`, `text-overflow`, `text-occlusion`, `edge-flush-cards`,
    `content-hidden-at-rest`, `repeated-container-text`.
  - **Not adopted**: marketing-page and illustration rules that cannot occur in Operate screens
    built from blocks (`shape-assembled-illustration`, `buried-raster`, `italic-serif-display`,
    `straggler`, `unbalanced-heading`), and `overused-font` as a rule (it names Geist, the
    organisation font of ADR-0032).
- Rubric: cognitive load (three kinds of load, an eight-item checklist, the working-memory rule of
  about four items, eight named violations), Nielsen's ten heuristics scored 0–4 with "check for"
  lists (total of 40: 36–40 excellent … 0–11 critical), five personas; severities P0 blocking,
  P1 major, P2 minor, P3 polish. Adopted: the cognitive-load checklist and the ten heuristics as
  review questions, without the score (a score is unstable across runs and adds nothing to
  findings); personas are replaced by the product's own users from `docs/product.md`.
- Licence: Apache-2.0 section 4 – include the licence text, mark modified files, keep
  attribution; the name "Impeccable" is not used for core's standard.

## R3 Vercel web interface guidelines

- `vercel-labs/web-interface-guidelines` HEAD unchanged at
  `434b7f91364665f2f733b310ec54809bf8f37937` (2026-10-05), MIT, "Copyright (c) 2025 Vercel Labs";
  `command.md` 8,055 B, SHA-256
  `d246b026f4f29b5823a9cc857f9edf3d2507002e055e32040cadeaf3b38e0234`, identical to
  `vercel-labs/agent-skills` `5a37a63` `skills/web-design-guidelines/references/command.md`
  (that repository has no LICENSE file, so the licence comes from `web-interface-guidelines`).
- Vendored as a reference file of `af-code-review`, not as a skill: no non-`af-` skill, no
  generator change, the reviewer reads it only for axis `ui`.

## R4 Where file classes come from

- `generator/factory/policies.py` `FILE_CLASSES = ("source", "contract", "data")`;
  `generator/factory/profile.py` resolves globs from the common layer (products) and each stack
  (prefixed with its directory). Core (`kind: core`, `stacks: []`) therefore publishes empty
  classes; it needs its own `ui` globs.
- `.factory/file-classes.json` is written by `factory sync`; `af-code-review` reads it.

## R5 Current gates that a product can weaken

- `web/e2e/axe.ts` (the scan every test ends with) and `web/playwright.config.ts` are template
  files owned by the product and not in `check_catalogue_changes.py`'s protected paths.
- ESLint runs with `--no-inline-config -c eslint.config.js` (#62), so lint rules cannot be
  switched off in a file; `eslint.config.js` is protected. Rules for `e2e/` therefore hold.
