# Data Model: Visual baselines under amd64 emulation on Apple silicon (#526)

No stored data. The feature has one marker and two values.

## Emulation marker `AF_E2E_EMULATED`

| Where | Value | Set by | Read by |
|---|---|---|---|
| Host environment | `1` (optional) | the developer (a Node translated by Rosetta) | `scripts/baselines.mjs` `emulated()` |
| Container environment | `1`, or absent | `scripts/baselines.mjs update` when `emulated()` | `playwright.config.ts` |

`emulated(arch, env)` = `arch !== "x64" || env.AF_E2E_EMULATED === "1"`. Any other value of the
variable counts as unset.

## Server start limit (`webServer.timeout`)

| Marker in the container | Limit |
|---|---|
| `AF_E2E_EMULATED=1` | 900 000 ms |
| absent (CI, x64 hosts, local runs outside the container) | 60 000 ms |
