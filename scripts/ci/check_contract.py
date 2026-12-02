#!/usr/bin/env python3
"""Check that `contracts/openapi.yaml` is the only API canon (CI `Contract`, NFR-09, ADR-0024).

An OpenAPI document is a tracked or unignored `.yaml`, `.yml` or `.json` file with a
top-level `openapi` key. Source materials (`docs/sources/**`) are evidence and are
never treated as the product's API.

Errors:
1. an OpenAPI document lies outside `contracts/openapi.yaml` and
   `specs/<feature>/contracts/`;
2. with `--base <ref>` (pull requests): an OpenAPI draft under
   `specs/<feature>/contracts/` was added, changed or deleted between `<ref>` and
   HEAD, but `contracts/openapi.yaml` was not changed;
3. `contracts/openapi.yaml` has a `$ref` to `http://` or `https://` (the contract is
   self-contained, and the validator would reach the network);
4. `contracts/openapi.yaml` fails structural validation by the pinned validator
   (`openapi-spec-validator`, run through `uvx`; `AF_OPENAPI_VALIDATOR` overrides
   the command for tests).

Exit code 0 = ok, 1 = errors. Standard library only; the validator runs through uvx.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path, PurePosixPath

CANON = "contracts/openapi.yaml"
VALIDATOR = "uvx --from openapi-spec-validator==0.9.0 openapi-spec-validator"
SUFFIXES = (".yaml", ".yml", ".json")
EXCLUDED = ("docs/sources/",)
YAML_KEY = re.compile(r"^[\"']?openapi[\"']?\s*:", re.MULTILINE)
REMOTE_REF = re.compile(r"[\"']?\$ref[\"']?\s*:\s*[\"']?https?://", re.IGNORECASE)


def git(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)


def is_openapi(text: str, suffix: str) -> bool:
    if suffix == ".json":
        try:
            data = json.loads(text)
        except ValueError:
            return False
        return isinstance(data, dict) and "openapi" in data
    return bool(YAML_KEY.search(text))


def is_draft(path: str) -> bool:
    parts = PurePosixPath(path).parts
    return len(parts) >= 4 and parts[0] == "specs" and parts[2] == "contracts"


def candidates(paths: list[str]) -> list[str]:
    return [p for p in paths if p.endswith(SUFFIXES) and not p.startswith(EXCLUDED)]


def documents(root: Path) -> tuple[list[str], list[str]]:
    """OpenAPI documents in the working tree (tracked and unignored), and errors."""
    listed = git(root, "ls-files", "--cached", "--others", "--exclude-standard")
    if listed.returncode != 0:
        return [], [f"git ls-files failed: {listed.stderr.strip()}"]
    found = []
    for rel in candidates(sorted(set(listed.stdout.splitlines()))):
        path = root / rel
        if path.is_file() and is_openapi(path.read_text(encoding="utf-8", errors="replace"), path.suffix):
            found.append(rel)
    return found, []


def check_location(docs: list[str]) -> list[str]:
    return [
        f"{rel}: an OpenAPI document outside {CANON} and specs/<feature>/contracts/ – move it into the canon (core NFR-09)"
        for rel in docs
        if rel != CANON and not is_draft(rel)
    ]


def check_canon_updated(root: Path, base: str) -> list[str]:
    diff = git(root, "diff", "--name-status", "--no-renames", f"{base}...HEAD")
    if diff.returncode != 0:
        return [f"git diff {base}...HEAD failed: {diff.stderr.strip()}"]
    changed: dict[str, str] = {}
    for line in diff.stdout.splitlines():
        status, _, path = line.partition("\t")
        changed[path] = status
    drafts = []
    for path in candidates(sorted(changed)):
        if not is_draft(path):
            continue
        if changed[path] == "D":
            old = git(root, "show", f"{base}:{path}")
            text = old.stdout if old.returncode == 0 else ""
        else:
            file = root / path
            text = file.read_text(encoding="utf-8", errors="replace") if file.is_file() else ""
        if is_openapi(text, PurePosixPath(path).suffix):
            drafts.append(path)
    if drafts and CANON not in changed:
        return [
            f"{path}: this OpenAPI draft changed but {CANON} did not – update the canon in the same pull request (core NFR-09)"
            for path in drafts
        ]
    return []


def check_canon(root: Path) -> list[str]:
    path = root / CANON
    if not path.is_file():
        return []
    text = path.read_text(encoding="utf-8", errors="replace")
    errors = [
        f"{CANON}:{number}: $ref to a remote document – keep the contract self-contained"
        for number, line in enumerate(text.splitlines(), 1)
        if REMOTE_REF.search(line)
    ]
    if errors:
        return errors
    command = shlex.split(os.environ.get("AF_OPENAPI_VALIDATOR", VALIDATOR))
    if shutil.which(command[0]) is None:
        return [f"{command[0]} not found – install uv (https://docs.astral.sh/uv/) to validate {CANON}"]
    result = subprocess.run([*command, CANON], cwd=root, capture_output=True, text=True)
    if result.returncode != 0:
        output = [line.strip() for line in (result.stdout + result.stderr).splitlines() if line.strip()]
        reason = next((line for line in output if "Error" in line), output[0] if output else f"exit {result.returncode}")
        return [f"{CANON}: not a valid OpenAPI document ({reason}); run: {' '.join(command)} {CANON}"]
    return []


def check(root: Path, base: str | None) -> list[str]:
    docs, errors = documents(root)
    errors += check_location(docs)
    if base:
        errors += check_canon_updated(root, base)
    errors += check_canon(root)
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("root", nargs="?", type=Path, default=Path("."), help="repository root (default: .)")
    parser.add_argument("--base", help="base ref of the pull request (e.g. origin/develop); omit on pushes")
    args = parser.parse_args(argv)
    errors = check(args.root.resolve(), args.base)
    print(f"[{'FAIL' if errors else 'ok'}] Contract")
    for error in errors:
        print(f"  - {error}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
