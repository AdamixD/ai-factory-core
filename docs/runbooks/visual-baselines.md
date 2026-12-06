# Runbook – visual baselines

Every state that an end-to-end test checks with `checkState` (`web/e2e/state.ts`) is compared
with an approved screenshot in light and dark mode (FR-24, ADR-0037). The approved
screenshots – baselines – live in `web/e2e/__screenshots__/<spec>.spec.ts/<state>-<light|dark>.png`
(in core: `stacks/react/template/e2e/__screenshots__/`, and for core's own dashboard
`dashboard/e2e/__screenshots__/`, job `Dashboard app` of `.github/workflows/dashboard.yml`; run the
commands below in `dashboard/`). They are rendered only on Linux in the
Playwright container pinned by digest, so CI and every machine produce the same pixels.

## When
- CI fails in `End-to-end tests with axe and the visual baselines` (product job `Web`) or in
  `Template smoke` (core) with "screenshot comparison failed" or "a snapshot doesn't exist".
- You changed how a screen looks on purpose: a new screen, a new state, a token, a block.

Locally on macOS the comparison is skipped (`AF_BASELINES` is set only in the container);
axe still runs. CI is the gate.

## Look first
The job summary of the failed run says, under "Visual baselines", how many new or changed
images CI rendered or why it rendered none (the tests failed before a screenshot comparison,
or they fail for another reason than a screenshot). Then open the failed run's artefact
`e2e-results`: for each state, `*-expected.png`, `*-actual.png`
and `*-diff.png`. If the change is not intended, fix the code, not the baseline.

## Take the new baselines from CI (no container runtime needed)
In `web/` of the product (core: the template):

```bash
npm run e2e:accept -- <run id>
```

The run id is the number in the failed run's URL (`…/actions/runs/<run id>`). The script
downloads the artefact `baselines` with `gh run download` and copies the new and changed
images into `e2e/__screenshots__/` (in core add
`--into ../../stacks/react/template/e2e/__screenshots__` when you run it in a scratch product;
run in `stacks/react/template/` it writes there directly). Review the images (`git diff`
shows them, and the pull request shows them as image diffs), commit them in the same pull
request and push. The next run must pass.

## Render them locally (Docker)

```bash
npm run e2e:update
```

Runs the end-to-end tests in the pinned container (`docker run --platform linux/amd64 --ipc=host --init`:
amd64 like CI, emulated on Apple silicon, because Chromium may rasterise a pixel differently on
arm64; a named volume for
the Linux `node_modules`) with `--update-snapshots=changed`. Without `docker` it stops and
points to `e2e:accept`. The output is identical to CI's.

## Rules
- Never commit a baseline rendered outside the container (macOS or Windows fonts and
  antialiasing differ).
- CI never commits baselines; a person reviews and commits them.
- A product never changes the baselines of the catalogue showcase
  (`e2e/__screenshots__/catalogue.spec.ts/`); the `Catalogue` job fails. They come with core.
- The comparison allows rendering noise only: a per-pixel threshold of 1 % and at most 25
  differing pixels per capture (`playwright.config.ts`; `checkState` rounds open popups'
  positions to whole pixels, ai-factory-core #70). Never raise them to make a run pass;
  a difference with a cause in the page or the test is fixed there.
- A flaky state is a test defect: fix the data (deterministic mocks), the clock (fixed by the
  helper at the time of `e2e/clock.ts`) or the wait, never the comparison. In the container a
  test that passes only on its retry fails the run (`failOnFlakyTests`), so the pull request
  that made a state unstable sees it. A cause that affects many states belongs in `checkState`
  (core), not in one test; a state that cannot be made stable yet waits as `test.fixme` with a
  link to the ai-factory-core issue.
- The image digest and `@playwright/test` move together (`docs/tech.md`,
  `scripts/tests/test_playwright_pins.py`).

## Verification status
- Local run of the helper without comparison and `npm run e2e:shots`: verified on macOS
  (2026-12-01, 64 tests, 80 screenshots).
- The container run in CI and the first baselines: verified 2026-12-01 – CI run 46653693004
  (`Template smoke` in the container) failed on the missing baselines as intended and uploaded
  `baselines` (94 images, 47 states × 2 modes), accepted with `npm run e2e:accept`. Two earlier
  runs showed that a dead dev server left as a zombie holds Vite's lock: the container runs with
  `--init`.
