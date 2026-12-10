# Data model: The dashboard in products (#541)

## Dashboard archive (release asset)

| Field | Rule |
|---|---|
| name | `ai-factory-dashboard-<tag>.tar.gz`, `<tag>` = `vX.Y.Z` of the release |
| members | regular files of the dashboard build, relative POSIX paths, sorted, no `.vite/`, `index.html` required |
| identity | SHA-256 of the archive bytes; GitHub's `digest` of the asset is `sha256:<hex>` of the same bytes |

Lifecycle: built and packed by `release.py publish` → attached to the draft → digest checked →
tag → published. A digest mismatch deletes the draft (ADR-0060).

## Lock entry (`.factory/factory.lock`)

```json
{
  "schema": 1,
  "core": {"repository": "AdamixD/ai-factory-core", "tag": "v0.4.0", "commit": "<sha>"},
  "assets": {"dashboard": {"name": "ai-factory-dashboard-v0.4.0.tar.gz", "sha256": "<64 hex>"}}
}
```

- `assets` is present only when a bundle is installed; readers ignore it (schema stays 1).
- `name` always equals `asset_name(core.tag)`; `sha256` equals the archive's SHA-256.

## Installed bundle

- Path: `.factory/dashboard/<member path>` for each member; mode 0644.
- Each path is a key of `.factory/manifest.json` `files` with the member's SHA-256.
- State per path follows sync's rule: written / adopted / changed / removed (no longer in the
  archive, unchanged) / conflict (edited locally).

## Report additions

- `Report.dashboard`: `"<name> (sha256 <hex>)"` when installed, `"none in <tag>"` for a tag without
  the asset, `"none (unreleased)"` for `--unreleased`; printed by `print_report` and written into
  the sync pull request body.
