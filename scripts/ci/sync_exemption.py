#!/usr/bin/env python3
"""Sync exemption: whether a pull request is a sync pull request from core (ADR-0064, FR-07).

A pull request is exempt from `Spec artefacts`, `Review record` and `Catalogue` iff:

1. its head branch is `sync/<issue>-core-vX.Y.Z` (SYNC_BRANCH);
2. `.factory/manifest.json` and `.factory/factory.lock` exist at the head and the lock's
   `core.tag` is the `vX.Y.Z` of the branch name;
3. every path changed between the merge base and the head is a key of the manifest at the
   head or at the merge base, the manifest, the lock or a Spec Kit path (SPECKIT_PATHS).

This script does not regenerate anything: the exemption is safe only together with the
required job `Core sync`, which checks out core at the lock's tag and runs
`factory_sync.py --product . --check` (ADR-0064). Any other `sync/` head is checked like a
`feat/` head (ADR-0042). The three checks import this file as a sibling module, so a copy run
from `$RUNNER_TEMP` needs this file copied next to it.

Usage: sync_exemption.py --base REV [--head REV] --head-branch NAME
  stdout: exempt=true|false
          reason=<one line>
Exit code 0 = decided, 2 = git error. Standard library only.
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import re
import subprocess
import sys

SYNC_BRANCH = re.compile(r"^sync/([1-9][0-9]*)-core-v(\d+\.\d+\.\d+)$")  # issue, version
MANIFEST = ".factory/manifest.json"
LOCK = ".factory/factory.lock"
# Files installed by Spec Kit that sync replaces (the same constant as generator/factory/speckit.py;
# a generator test keeps them equal). A pattern ending in `/**` matches everything below it.
SPECKIT_PATHS = {
    "include": (".specify/**", ".claude/skills/speckit-*/**"),
    "exclude": (".specify/memory/constitution.md", ".specify/templates/overrides/**"),
}
MAX_LISTED = 5


def _matches(path: str, pattern: str) -> bool:
    if pattern.endswith("/**"):
        return fnmatch.fnmatchcase(path, pattern[:-2] + "*")
    return fnmatch.fnmatchcase(path, pattern)


def speckit_path(path: str) -> bool:
    """Whether a path is installed by Spec Kit and owned by sync (not product-owned)."""
    return (any(_matches(path, p) for p in SPECKIT_PATHS["include"])
            and not any(_matches(path, p) for p in SPECKIT_PATHS["exclude"]))


def git(*args: str) -> str:
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout


def read(rev: str, path: str) -> str | None:
    found = subprocess.run(["git", "show", f"{rev}:{path}"], capture_output=True, text=True)
    return found.stdout if found.returncode == 0 else None


def manifest_files(text: str | None) -> set[str]:
    if text is None:
        return set()
    try:
        files = json.loads(text).get("files", {})
    except (ValueError, AttributeError):
        return set()
    return set(files) if isinstance(files, dict) else set()


def exemption(base: str, head: str, head_branch: str) -> tuple[bool, str]:
    """(exempt, reason). Raises subprocess.CalledProcessError on a git error."""
    match = SYNC_BRANCH.match(head_branch or "")
    if not match:
        return False, f"head branch {head_branch!r} is not sync/<issue>-core-vX.Y.Z"
    tag = f"v{match.group(2)}"
    head_sha = git("rev-parse", "--verify", f"{head}^{{commit}}").strip()
    merge_base = git("merge-base", base, head_sha).strip()
    manifest = read(head_sha, MANIFEST)
    if manifest is None:
        return False, f"no {MANIFEST} at the head"
    lock_text = read(head_sha, LOCK)
    if lock_text is None:
        return False, f"no {LOCK} at the head"
    try:
        locked = json.loads(lock_text)["core"]["tag"]
    except (ValueError, KeyError, TypeError):
        return False, f"{LOCK} at the head is not valid (schema 1)"
    if locked != tag:
        return False, f"{LOCK} names core tag {locked} but the branch names {tag}"
    allowed = manifest_files(manifest) | manifest_files(read(merge_base, MANIFEST)) | {MANIFEST, LOCK}
    changed = [p for p in git("-c", "core.quotePath=false", "diff", "--name-only", "--no-renames", merge_base,
                              head_sha).splitlines() if p]
    outside = [p for p in changed if p not in allowed and not speckit_path(p)]
    if outside:
        more = f" … and {len(outside) - MAX_LISTED} more" if len(outside) > MAX_LISTED else ""
        return False, ("changes outside the manifest, the lock and Spec Kit files: "
                       f"{', '.join(outside[:MAX_LISTED])}{more}")
    return True, f"sync pull request from core {tag}: {len(changed)} file(s), all owned by sync"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--base", required=True, help="base revision, e.g. origin/develop")
    parser.add_argument("--head", default="HEAD", help="head revision (default HEAD)")
    parser.add_argument("--head-branch", required=True, help="pull request branch")
    args = parser.parse_args(argv)
    try:
        exempt, reason = exemption(args.base, args.head, args.head_branch)
    except subprocess.CalledProcessError as exc:
        print(f"Sync exemption: git {' '.join(exc.cmd[1:])} failed: {exc.stderr.strip()}", file=sys.stderr)
        return 2
    print(f"exempt={'true' if exempt else 'false'}")
    print(f"reason={reason}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
