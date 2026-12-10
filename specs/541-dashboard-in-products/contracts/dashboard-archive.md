# Contract: the dashboard archive (`scripts/dashboard_bundle.py`)

Standard library only; imported by `scripts/release.py` and by `generator/factory/product.py`.

## Functions

| Function | Contract |
|---|---|
| `asset_name(tag: str) -> str` | `ai-factory-dashboard-<tag>.tar.gz`; `ValueError` unless `tag` is `vX.Y.Z` |
| `pack(dist: Path, out: Path, mtime: int) -> str` | writes the archive of the regular files under `dist` (`.vite/` left out, symbolic links and an empty `dist` refused, `index.html` required) and returns its SHA-256 hex; equal files and `mtime` give equal bytes |
| `read(data: bytes) -> dict[str, bytes]` | the members by relative path; `ValueError` naming the member for: not a regular file, an absolute path, an empty / `.` / `..` component or a backslash, a duplicate, a case collision, more than 2,000 members, more than 64 MB unpacked, no `index.html`, not a gzip tar |
| `sha256(data: bytes) -> str` | hex digest |

## CLI

```text
python3 scripts/dashboard_bundle.py pack --dist dashboard/dist --out <file> --mtime <unix seconds>
python3 scripts/dashboard_bundle.py read <file>    # lists path, size, sha256 per member; exit 1 on a refusal
```

Exit codes: 0 done, 1 refused (message on stderr), 64 usage.

## `release.py publish` additions

- Before the yes: `node --version` is `v26.*`, `dashboard/package.json` exists at the tagged commit,
  the worktree build succeeds; otherwise exit 1 (refused) with the cause, nothing created.
- The log line `asset ai-factory-dashboard-vX.Y.Z.tar.gz: sha256 <hex> (dashboard, built from <sha7>)`.
- The archive is the first asset of `gh release create`; the existing digest check covers it; a
  `--asset` with the same file name is refused.
