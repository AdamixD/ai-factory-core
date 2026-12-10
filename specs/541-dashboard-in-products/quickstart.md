# Quickstart: validate the dashboard in products (#541)

Prerequisites: Python 3.12, `uv`, Node 26 for the build scenario. No network or GitHub access is
needed for the tests: they use fake `gh`, `node` and `npm` and an injected download function.

## 1. The archive is deterministic and safe

```bash
python3 -m unittest discover -s scripts/tests -p 'test_dashboard_bundle.py'
npm --prefix dashboard ci && npm --prefix dashboard run build
python3 scripts/dashboard_bundle.py pack --dist dashboard/dist --out "$TMPDIR/a.tgz" --mtime 0
python3 scripts/dashboard_bundle.py pack --dist dashboard/dist --out "$TMPDIR/b.tgz" --mtime 0
cmp "$TMPDIR/a.tgz" "$TMPDIR/b.tgz" && python3 scripts/dashboard_bundle.py read "$TMPDIR/a.tgz"
```

Expected: tests pass; the two archives are identical; `read` lists `index.html` and `assets/…`, no
`.vite/`.

## 2. The release attaches the archive first

```bash
python3 -m unittest discover -s scripts/tests -p 'test_release.py'
```

Expected: the publish cases show the dashboard archive as the first asset with a matching digest;
"no Node 26" and "build failed" refuse with no draft and no tag.

## 3. Sync installs, pins and checks the bundle

```bash
uv run --no-project --with pyyaml==6.0.4 --with skills-ref==0.1.1 python -m unittest discover -s generator/tests -t generator -p 'test_product_sync.py'
uv run --no-project --with pyyaml==6.0.4 --with skills-ref==0.1.1 python -m unittest discover -s generator/tests -t generator -p 'test_init.py'
```

Expected: install, conflict, removal, "none in <tag>", digest mismatch, unsafe member, download
failure in `--check` and the tampered bundle + manifest + lock case behave as in
[contracts/factory-lock-assets.md](contracts/factory-lock-assets.md).

## 4. The product serves the installed bundle

In a product synced from a release (or a fixture with `.factory/dashboard/`):

```bash
python3 scripts/factory_dashboard.py --offline
```

Expected: `http://127.0.0.1:8765/` serves the bundle with the product's `dashboard.json`.

## 5. Repository checks

The `Checks` block of `AGENTS.md`, in particular `uv run generator/factory_sync.py --check`, the
init smoke for `react` and the scripts and generator test suites.
