# Contract: `npm run e2e:update` and the end-to-end configuration (#526)

## `node scripts/baselines.mjs update [<playwright arguments>]` (`npm run e2e:update -- …`)

Unchanged: stops with exit 1 and the existing messages when `docker` is missing or not running; runs
`npm ci` and `npx playwright test --update-snapshots=changed <arguments>` in the pinned container with
`--platform linux/amd64 --ipc=host --init`, the mount, the named `node_modules` volume and
`-e AF_BASELINES=1`.

New, only when `emulated(process.arch, process.env)`:

| When | Output | Stream |
|---|---|---|
| before `docker run` | `baselines: amd64 is emulated on this <arch> host: the run is slower, and its images may differ from CI's by a few pixels; CI's images are preferred (npm run e2e:accept -- <run-id>)` | stdout |
| `docker run` arguments | `-e AF_E2E_EMULATED=1` added after `-e AF_BASELINES=1` | – |
| the run fails | the existing failure line, then `rerun only the failed tests, one at a time: npm run e2e:update -- --last-failed --workers=1; or take CI's images: npm run e2e:accept -- <run-id>` | stderr, exit 1 |

Not emulated: no new output, no marker; the failure message is the existing one.

## `export function emulated(arch, env)`

Returns `true` when `arch !== "x64"` or `env.AF_E2E_EMULATED === "1"`, else `false`.

## `playwright.config.ts` `webServer.timeout`

`900_000` when `process.env.AF_E2E_EMULATED === "1"`, else `60_000`. Every other field unchanged.
