# Research: Visual baselines under amd64 emulation on Apple silicon (#526)

## R1 – Where the emulation is known

- **Decision**: on the host, in `scripts/baselines.mjs`, from `process.arch` (not `x64` → emulated) or a
  host `AF_E2E_EMULATED=1`; passed into the container as `-e AF_E2E_EMULATED=1`.
- **Rationale**: the container always runs `--platform linux/amd64`; inside it the process reports `x64`
  either way, and telling QEMU or Rosetta translation apart from inside (binfmt entries, `/proc/cpuinfo`)
  depends on the Docker Desktop version. The host knows its own architecture. The host override covers a
  Node translated by Rosetta, which reports `x64` (spec Edge Cases).
- **Alternatives considered**: 900 s whenever `AF_BASELINES` is set (CI would wait 15 min on a broken
  server; rejected at grilling); 900 s always (same, plus local runs without the container); detection
  inside the container (fragile, see above).

## R2 – Which limit, and where

- **Decision**: `webServer.timeout: process.env.AF_E2E_EMULATED === "1" ? 900_000 : 60_000` in both
  `playwright.config.ts` copies. 60 000 ms is Playwright's default, written explicitly so the rule test
  pins it.
- **Rationale**: the US-19 workaround used 900 s for the dashboard (`npm run build && vite preview`); the
  template's dev server compiles on demand and is no faster under emulation. The test_dashboard_tooling
  regex removes the `webServer` block before comparing, so the timeout line is asserted separately in the
  dashboard's copy.
- **Alternatives considered**: a multiplier on every Playwright limit (per-test, expect) – out of scope at
  grilling (Q2): tests that time out under emulation are rerun with `--last-failed --workers=1`.

## R3 – The rerun path

- **Decision**: document and print `npm run e2e:update -- --last-failed --workers=1`.
- **Rationale**: `e2e:update` passes its arguments to `npx playwright test` in the container (existing
  quoting). `--last-failed` reads `test-results/.last-run.json`, which the previous container run wrote
  into the mounted directory, so it survives between `docker run --rm` invocations; `--workers=1` removes
  the CPU contention that makes emulated tests time out. `--update-snapshots=changed` stays, so passing
  tests write only changed images.
- **Alternatives considered**: retrying automatically inside the script – hides instability, and in the
  container `failOnFlakyTests` must keep a flaky state visible (ADR-0037).

## R4 – Pixels under emulation

- **Decision**: the runbook and the script say images rendered under emulation may differ from CI's by a
  few pixels and that CI's images (`e2e:accept`) are preferred then; the thresholds are not raised.
- **Rationale**: PR #521 (run 48575762770) saw a 2-pixel difference; Chromium's rasteriser under
  translation is not bit-identical in every case. The runbook's "The output is identical to CI's" is true
  only on a native amd64 host.
- **Alternatives considered**: raising `maxDiffPixels` – forbidden by the runbook's rules and ADR-0037.

## R5 – Testing the script without Docker

- **Decision**: export `emulated(arch, env)` and unit-test it; test `update` end to end with a fake
  `docker` on `PATH` that answers `info` and records the `run` arguments, with the host override
  `AF_E2E_EMULATED=1` so the test is the same on arm64 and x64 runners.
- **Rationale**: the existing rule tests already run the scripts with a `PATH` of fakes; `process.arch` of
  a child cannot be set, the override can.
