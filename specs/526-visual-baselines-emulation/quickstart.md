# Quickstart: Visual baselines under amd64 emulation on Apple silicon (#526)

## Prerequisites

Node 26, `npm ci` in `stacks/react/template` (or a scratch product) and in `dashboard/`; Docker with the
pinned Playwright image already present for scenario 3 (no other image is pulled).

## 1. Rule tests (any host)

```bash
d="$(mktemp -d)/react"; uv run generator/factory_init.py --product smoke --stack react --skip-speckit "$d" && uv run generator/stack_smoke.py --stack react "$d"
```

Expected: `playwright.rules.test.ts` passes the two limits (900 000 ms with `AF_E2E_EMULATED=1`, 60 000 ms
without); `baselines.rules.test.ts` passes `emulated()`, the marker in the fake `docker run` arguments and
the two hints on a failed run.

## 2. Dashboard copies

```bash
python3 -m unittest scripts.tests.test_dashboard_tooling
npm --prefix dashboard ci && npm --prefix dashboard run lint && npm --prefix dashboard run typecheck && npm --prefix dashboard test && npm --prefix dashboard run build
```

Expected: the copies differ from the template only in the web server command and the mount; the
dashboard's configuration has the same timeout line.

## 3. Under emulation on Apple silicon (manual)

In `dashboard/`, one test in the container, without updating images:

```bash
npm run e2e:update -- --list   # prints the emulation note; lists the tests without starting the server
```

then a single test run with the marker (see tasks.md for the exact `docker run`) – expected: the server
starts within 900 s and the test runs instead of the 60 s stop of PR #521.

## 4. Runbook

Read `docs/runbooks/visual-baselines.md` "Render them locally (Docker)": it prefers `e2e:accept` under
emulation or for a few-pixel difference, documents `--last-failed --workers=1`, and claims identity
with CI only for a native amd64 host.
