# Contract: the lock's `assets` entry and sync's bundle behaviour

## `.factory/factory.lock`

`{"schema": 1, "core": {...}, "assets": {"dashboard": {"name": "<asset_name(tag)>", "sha256": "<hex>"}}}`
– `assets` only when a bundle is installed. Readers that do not know `assets` ignore it.

## `factory sync` (apply, `--pr`)

| Case | Behaviour |
|---|---|
| Release of the tag lists `asset_name(tag)` with digest `sha256:<d>` | download; SHA-256 must be `d`; read (contract `dashboard-archive.md`); files under `.factory/dashboard/` join the expected files; lock gets the entry |
| the asset is not listed | no bundle; the report and the PR body say `Dashboard: none in <tag>`; an earlier bundle's unchanged files are removed, edited ones are conflicts |
| listed with an empty digest, download fails, SHA-256 differs, archive refused | `Refused` (exit 2) naming the asset and the cause; nothing written |
| `--unreleased` | no call; no bundle; `Dashboard: none (unreleased)` |

## `factory sync --check` (product CI `Core sync`)

| Case | Result |
|---|---|
| tag set; the download of `https://github.com/<core>/releases/download/<tag>/<asset_name(tag)>` gives bytes | expected files += members, expected lock += their SHA-256; per-file and lock comparison as today; a file under `.factory/dashboard/` that is neither a member nor in the manifest: `<path>: not in the dashboard archive` (sync keeps it as a conflict) |
| that download answers 404 | no bundle expected (lock without `assets`, no bundle files) |
| any other download failure | `[FAIL] product sync check: cannot download <url>: <cause>` – exit 1 |
| bundle file + its manifest hash + the lock's SHA-256 changed together | fails: the lock "differs" and the file "differs"/"conflict" against the Release's archive |
| `--unreleased` | no request; no bundle expected |

`<core>` is the `owner/name` of the core checkout's origin, never a value from the product.

## `factory init`

From an annotated release tag on a GitHub origin: as sync's apply (the bundle, its manifest entries
and the lock entry). From an untagged core: no call, no bundle.

## `scripts/factory_dashboard.py`

`--app` default: `dashboard/dist` if it exists, else `.factory/dashboard` if it exists, else
`dashboard/dist`; without a built application it exits 2 and names
`npm --prefix dashboard ci && npm --prefix dashboard run build` (core) and product sync (products).
