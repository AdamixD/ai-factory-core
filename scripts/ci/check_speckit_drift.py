#!/usr/bin/env python3
"""Spec Kit drift test for AI Factory repositories.

Checks, in order:
1. Version: the installed Spec Kit version (init options and integration
   manifests) equals the pin in .factory/speckit.lock.json.
2. Integrity: every file listed in .specify/integrations/*.manifest.json
   still has the sha256 recorded by Spec Kit (no hand edits of managed files).
3. Extensions and presets: the installed copy of every core extension and
   preset listed in the lock (.specify/extensions/<id>/, .specify/presets/<id>/)
   equals its source (ADR-0004, ADR-0027).
4. Bundles: .specify/bundle-records.json records every bundle listed in the lock
   at the version of its source bundle.yml (ADR-0027).
5. Upstream (skipped with --offline): a fresh install of the pinned commit
   into a temporary directory with every integration of the lock (the first by
   `specify init`, the others by `specify integration install --force`), followed
   by `specify extension add --dev`, `specify preset add --dev` and
   `specify bundle install --offline` of the core extensions, presets and bundles
   and, with more than one integration, `specify integration use` of each other
   integration and then the first (extension commands register for the active
   integration only), produces the same managed files, byte for byte (install
   timestamps ignored). The install order is the one of `install_speckit` in
   generator/factory/init.py.

Exit code 0 = no drift, 1 = drift found, 2 = usage / environment error.
Standard library only.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

LOCK_PATH = Path(".factory/speckit.lock.json")
MANIFEST_GLOB = ".specify/integrations/*.manifest.json"
# Files Spec Kit installs but does not list in a manifest; compared in step 3.
UNLISTED_MANAGED_GLOBS = (".specify/workflows/**/*", ".specify/templates/*")
# Files written by `specify extension add` (ADR-0004); compared in step 4, and
# files under them that the fresh install does not produce are reported.
EXTENSION_GLOBS = (".specify/extensions.yml", ".specify/extensions/**/*",
                   ".specify/extensions/.registry")
# Files written by `specify preset add` and `specify bundle install` (ADR-0027).
PRESET_GLOBS = (".specify/presets/**/*", ".specify/presets/.registry", ".specify/bundle-records.json")
BUNDLE_RECORDS = Path(".specify/bundle-records.json")
# `version:` of the `bundle:` mapping in bundle.yml (standard library only, no YAML parser).
BUNDLE_VERSION = re.compile(r'^bundle:\s*\n(?:[ \t]+.*\n)*?[ \t]+version:\s*["\']?([^"\'\s]+)', re.MULTILINE)
# The skills directory of each integration; extension skills are listed in no manifest.
SKILLS_DIRS = {"claude": ".claude/skills", "copilot": ".github/skills"}
# Spec Kit's own bookkeeping inside a --dev install; not part of the source.
DEV_INSTALL_DIR = ".specify-dev"
# Catalog downloads cached by `specify extension search/add <name>`; git-ignored.
CATALOG_CACHE_DIR = ".cache"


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
    if path.suffix == ".json" or path.name == ".registry":  # .registry is JSON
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


def extension_files(root: Path, lock: dict) -> set[str]:
    """Files written by extension installs: EXTENSION_GLOBS plus the generated skills of every
    integration of the lock."""
    found: set[str] = set()
    for pattern in EXTENSION_GLOBS:
        found |= {str(p.relative_to(root)) for p in root.glob(pattern)
                  if p.is_file() and CATALOG_CACHE_DIR not in p.relative_to(root).parts}
    for ext in lock.get("extensions", []):
        for integration in lock["integrations"]:
            for skill in root.glob(f"{skills_dir(integration)}/speckit-{ext['id']}-*"):
                found |= {str(p.relative_to(root)) for p in skill.rglob("*") if p.is_file()}
    return found


def preset_files(root: Path) -> set[str]:
    """Files written by preset and bundle installs (PRESET_GLOBS)."""
    found: set[str] = set()
    for pattern in PRESET_GLOBS:
        found |= {str(p.relative_to(root)) for p in root.glob(pattern) if p.is_file()}
    return found


def compare_copy(kind: str, ident: str, rel_source: str, source: Path, installed: Path, hint: str) -> list[str]:
    """Errors where the installed copy of a component differs from its source."""
    if not source.is_dir():
        return [f"{kind} source missing: {rel_source}"]
    errors = []
    src = {str(p.relative_to(source)) for p in source.rglob("*") if p.is_file()}
    dst = {str(p.relative_to(installed)) for p in installed.rglob("*")
           if p.is_file() and DEV_INSTALL_DIR not in p.relative_to(installed).parts} if installed.is_dir() else set()
    for rel in sorted(src - dst):
        errors.append(f"{kind} {ident}: {rel} not installed ({hint})")
    for rel in sorted(dst - src):
        errors.append(f"{kind} {ident}: installed {rel} has no source ({hint})")
    for rel in sorted(src & dst):
        if (source / rel).read_bytes() != (installed / rel).read_bytes():
            errors.append(f"{kind} {ident}: installed {rel} differs from {rel_source}/{rel} ({hint})")
    return errors


def check_extensions(root: Path, lock: dict) -> list[str]:
    errors = []
    for ext in lock.get("extensions", []):
        hint = f"reinstall: specify extension add --dev {ext['source']} --force"
        errors += compare_copy("extension", ext["id"], ext["source"], root / ext["source"],
                               root / ".specify/extensions" / ext["id"], hint)
    for preset in lock.get("presets", []):
        hint = (f"reinstall: specify preset remove {preset['id']} && specify preset add --dev "
                f"{preset['source']} --priority {preset.get('priority', 10)}")
        errors += compare_copy("preset", preset["id"], preset["source"], root / preset["source"],
                               root / ".specify/presets" / preset["id"], hint)
    return errors


def bundle_version(path: Path) -> str | None:
    match = BUNDLE_VERSION.search(path.read_text(encoding="utf-8"))
    return match.group(1) if match else None


def check_bundles(root: Path, lock: dict) -> list[str]:
    bundles = lock.get("bundles", [])
    if not bundles:
        return []
    records_path = root / BUNDLE_RECORDS
    records = {}
    if records_path.is_file():
        records = {r.get("bundle_id"): r for r in load_json(records_path).get("bundles", [])}
    errors = []
    for bundle in bundles:
        source = root / bundle["source"] / "bundle.yml"
        hint = f"reinstall: specify bundle install {bundle['source']} --offline --refresh"
        if not source.is_file():
            errors.append(f"bundle source missing: {bundle['source']}/bundle.yml")
            continue
        version = bundle_version(source)
        record = records.get(bundle["id"])
        if record is None:
            errors.append(f"bundle {bundle['id']}: not recorded in {BUNDLE_RECORDS} ({hint})")
        elif record.get("version") != version:
            errors.append(f"bundle {bundle['id']}: recorded version {record.get('version')!r} != source {version!r} ({hint})")
    return errors


def skills_dir(integration: str) -> str:
    if integration not in SKILLS_DIRS:
        raise SystemExit(f"ERROR: no skills directory known for integration {integration!r}")
    return SKILLS_DIRS[integration]


def fresh_install(lock: dict, target: Path, root: Path) -> None:
    source = f"git+{lock['source']}.git@{lock['commit']}"
    first, *others = lock["integrations"]
    run(["uvx", "--from", source, "specify", "init", str(target), "--integration", first,
         "--script", lock["script"], "--non-interactive", "--ignore-agent-tools"], "fresh Spec Kit install")
    for integration in others:
        run(["uvx", "--from", source, "specify", "integration", "install", integration,
             "--script", lock["script"], "--force"], f"install of integration {integration}", cwd=target)
    for ext in lock.get("extensions", []):
        run(["uvx", "--from", source, "specify", "extension", "add", "--dev",
             str(root / ext["source"])], f"install of extension {ext['id']}", cwd=target)
    for preset in lock.get("presets", []):
        run(["uvx", "--from", source, "specify", "preset", "add", "--dev", str(root / preset["source"]),
             "--priority", str(preset.get("priority", 10))], f"install of preset {preset['id']}", cwd=target)
    for bundle in lock.get("bundles", []):
        run(["uvx", "--from", source, "specify", "bundle", "install", str(root / bundle["source"]),
             "--offline"], f"install of bundle {bundle['id']}", cwd=target)
    if others:
        for integration in [*others, first]:
            run(["uvx", "--from", source, "specify", "integration", "use", integration],
                f"selection of integration {integration}", cwd=target)


def run(cmd: list[str], what: str, cwd: Path | None = None) -> None:
    result = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd)
    if result.returncode != 0:
        print(result.stdout[-2000:], result.stderr[-2000:], sep="\n", file=sys.stderr)
        raise SystemExit(f"ERROR: {what} failed")


def check_upstream(root: Path, lock: dict) -> list[str]:
    errors = []
    excluded = set(lock.get("owned_files_excluded_from_drift", []))
    with tempfile.TemporaryDirectory() as tmp:
        fresh = Path(tmp) / "fresh"
        fresh_install(lock, fresh, root)
        expected = set(managed_files(fresh)) | extension_files(fresh, lock) | preset_files(fresh)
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
        extra = extension_files(root, lock) - extension_files(fresh, lock)
        errors += [f"extension file not produced by pinned upstream + core extensions: {rel}"
                   for rel in sorted(extra)]
        extra = preset_files(root) - preset_files(fresh)
        errors += [f"preset or bundle file not produced by pinned upstream + core presets and bundles: {rel}"
                   for rel in sorted(extra)]
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--offline", action="store_true", help="skip the fresh upstream install")
    args = parser.parse_args()
    root = args.root.resolve()
    lock = load_json(root / LOCK_PATH)

    steps = [("version", lambda: check_version(root, lock)),
             ("integrity", lambda: check_integrity(root)),
             ("extensions and presets", lambda: check_extensions(root, lock)),
             ("bundles", lambda: check_bundles(root, lock))]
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
