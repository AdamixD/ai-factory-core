# Runbook – visual baselines

Every state that an end-to-end test checks with `checkState` (`web/e2e/state.ts`) is compared
with an approved screenshot in light and dark mode (FR-24, ADR-0037). The approved
screenshots – baselines – live in `web/e2e/__screenshots__/<spec>.spec.ts/<state>-<light|dark>.png`
(in core: `stacks/react/template/e2e/__screenshots__/`, and for core's own dashboard
`dashboard/e2e/__screenshots__/`, job `Dashboard app` of `.github/workflows/dashboard.yml`; run the
commands below in `dashboard/`). They are rendered only on Linux in the
Playwright container pinned by digest, amd64 like CI: a native amd64 host produces CI's pixels,
and a host that emulates amd64 (Apple silicon) may differ by a few, so CI's images are preferred
there ("Render them locally (Docker)", #526).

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
amd64 like CI, because Chromium may rasterise a pixel differently on arm64; a named volume for
the Linux `node_modules`) with `--update-snapshots=changed`. Without `docker` it stops and
points to `e2e:accept`. Arguments after `--` go to Playwright.

On a native amd64 (x64) host the output is identical to CI's. On any other host – Apple silicon –
the container runs emulated:

- `scripts/baselines.mjs` says so before the run and passes `AF_E2E_EMULATED=1` into the container;
  `playwright.config.ts` then gives the web server 900 s to start instead of 60 s (the dashboard's
  build and the dev server take minutes under emulation; CI never sets the marker, so a server
  that does not start still fails there within a minute). A Node translated by Rosetta reports
  x64: set `AF_E2E_EMULATED=1` in your shell for the run.
- Tests may time out under emulation. Rerun only the failed ones, one at a time:

  ```bash
  npm run e2e:update -- --last-failed --workers=1
  ```

  The script prints this command when an emulated run fails. Never raise a test's time limit or
  the comparison to make it pass.
- The images may differ from CI's by a few pixels (PR #521: 2 pixels). **Prefer CI's images**
  whenever the emulated run is slow or the next CI run reports a few-pixel difference from an
  image you rendered: push and take them with `npm run e2e:accept -- <run id>` (above). Use the
  emulated run for fixing iterations, not as the last word on a baseline.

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
- Under amd64 emulation on Apple silicon (#526, 2026-12-10): the dashboard's web server did not
  start within Playwright's default 60 s (PR #521, run 48575762770) and an emulated image differed
  from CI's by 2 pixels; the marker, the 900 s limit and the printed commands are covered by the
  template's rule tests (`playwright.rules.test.ts`, `baselines.rules.test.ts`).
  Verified on an Apple silicon Mac in the pinned container with `AF_E2E_EMULATED=1`: the dashboard's
  build and `vite preview` took about 64 s to answer (over the old 60 s), then `overview.spec.ts`
  passed in light mode (9 tests, 179 s in all); the template smoke passed (78 tests).
