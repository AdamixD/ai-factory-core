#!/usr/bin/env python3
"""Spec Kit drift test for AI Factory repositories.

Checks, in order:
1. Version: the installed Spec Kit version (init options and integration
   manifests) equals the pin in .factory/speckit.lock.json.
2. Integrity: every file listed in .specify/integrations/*.manifest.json
   still has the sha256 recorded by Spec Kit (no hand edits of managed files).
3. Upstream (skipped with --offline): a fresh install of the pinned commit
   into a temporary directory produces the same managed files, byte for byte.

Exit code 0 = no drift, 1 = drift found, 2 = usage / environment error.
Standard library only.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

LOCK_PATH = Path(".factory/speckit.lock.json")
MANIFEST_GLOB = ".specify/integrations/*.manifest.json"
# Files Spec Kit installs but does not list in a manifest; compared in step 3.
UNLISTED_MANAGED_GLOBS = (".specify/workflows/**/*", ".specify/templates/*")


VOLATILE_JSON_KEYS = {"installed_at", "updated_at"}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _strip_volatile(value):
    if isinstance(value, dict):
        return {k: _strip_volatile(v) for k, v in value.items() if k not in VOLATILE_JSON_KEYS}
    if isinstance(value, list):
        return [_strip_volatile(v) for v in value]
    return value


def content_hash(path: Path) -> str:
    """Hash for upstream comparison; JSON install timestamps are ignored."""
    if path.suffix == ".json":
        data = _strip_volatile(json.loads(path.read_text(encoding="utf-8")))
        return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()
    return sha256(path)


def load_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        print(f"ERROR: missing {path}", file=sys.stderr)
        sys.exit(2)


def managed_files(root: Path) -> dict[str, str]:
    """Map of managed file path -> sha256 recorded in the manifests."""
    files: dict[str, str] = {}
    for manifest in sorted(root.glob(MANIFEST_GLOB)):
        files.update(load_json(manifest).get("files", {}))
    return files


def check_version(root: Path, lock: dict) -> list[str]:
    errors = []
    pinned = lock["version"]
    installed = load_json(root / ".specify/init-options.json").get("speckit_version")
    if installed != pinned:
        errors.append(f"init-options speckit_version {installed!r} != pin {pinned!r}")
    for manifest in sorted(root.glob(MANIFEST_GLOB)):
        version = load_json(manifest).get("version")
        if version != pinned:
            errors.append(f"{manifest.relative_to(root)} version {version!r} != pin {pinned!r}")
    return errors


def check_integrity(root: Path) -> list[str]:
    errors = []
    for rel, expected in sorted(managed_files(root).items()):
        path = root / rel
        if not path.is_file():
            errors.append(f"missing managed file {rel}")
        elif sha256(path) != expected:
            errors.append(f"hand-edited managed file {rel} (hash differs from manifest)")
    return errors


def fresh_install(lock: dict, target: Path) -> None:
    source = f"git+{lock['source']}.git@{lock['commit']}"
    for index, integration in enumerate(lock["integrations"]):
        if index == 0:
            cmd = ["uvx", "--from", source, "specify", "init", str(target),
                   "--integration", integration, "--script", lock["script"],
                   "--non-interactive", "--ignore-agent-tools"]
        else:
            # Additional integrations are verified in PoC F1.2; fail loudly until then.
            raise SystemExit(f"ERROR: multi-integration drift check not implemented ({integration})")
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            print(result.stdout[-2000:], result.stderr[-2000:], sep="\n", file=sys.stderr)
            raise SystemExit("ERROR: fresh Spec Kit install failed")


def check_upstream(root: Path, lock: dict) -> list[str]:
    errors = []
    excluded = set(lock.get("owned_files_excluded_from_drift", []))
    with tempfile.TemporaryDirectory() as tmp:
        fresh = Path(tmp) / "fresh"
        fresh_install(lock, fresh)
        expected = set(managed_files(fresh))
        for pattern in UNLISTED_MANAGED_GLOBS:
            expected |= {str(p.relative_to(fresh)) for p in fresh.glob(pattern) if p.is_file()}
        for rel in sorted(expected - excluded):
            ours, theirs = root / rel, fresh / rel
            if not ours.is_file():
                errors.append(f"upstream file missing in repo: {rel}")
            elif content_hash(ours) != content_hash(theirs):
                errors.append(f"differs from pinned upstream: {rel}")
        extra = set(managed_files(root)) - set(managed_files(fresh))
        errors += [f"managed file not produced by pinned upstream: {rel}" for rel in sorted(extra)]
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--offline", action="store_true", help="skip the fresh upstream install")
    args = parser.parse_args()
    root = args.root.resolve()
    lock = load_json(root / LOCK_PATH)

    steps = [("version", lambda: check_version(root, lock)),
             ("integrity", lambda: check_integrity(root))]
    if not args.offline:
        steps.append(("upstream", lambda: check_upstream(root, lock)))

    failed = False
    for name, step in steps:
        errors = step()
        status = "FAIL" if errors else "ok"
        print(f"[{status}] {name}")
        for error in errors:
            print(f"  - {error}")
        failed |= bool(errors)
    if failed:
        print(f"Spec Kit drift detected against pin {lock['tag']} ({lock['commit'][:7]}).")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
