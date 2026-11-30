#!/usr/bin/env python3
"""Catalogue changes check of a `react` product (FR-20, ADR-0031).

The UI catalogue and the organisation tokens are owned by ai-factory-core. A pull request
into develop fails when, compared with its merge base, it adds, changes or removes any of:

- `web/src/components/ui/**` and `web/src/styles/**` (the catalogue and the stylesheet);
- `.factory/ui.lock.json` (their hashes) and `.factory/design/**` (the organisation tokens);
- the files that enforce them: `web/scripts/check-catalogue.mjs`, `web/scripts/tokens.mjs`,
  `web/eslint.config.js` (the catalogue and token rules), this script and
  `.github/workflows/react.yml`.

`web/package.json` may change (dependencies), but its `lint` script must still run ESLint,
the token check, the catalogue check and the licence gate.

Changing the files and the lock together does not help: only a `sync/` branch (updates from
core, ADR-0021) may change them. Pull requests into another branch (main) are skipped, as in
the other checks. The protected paths are fixed here, not read from a file the pull request
could change; product CI runs this script as it is at the merge base.

Usage: check_catalogue_changes.py --base REV [--head REV] [--target-branch NAME] [--head-branch NAME]
Exit code 0 = ok, 1 = protected files changed, 2 = usage or git error. Standard library only.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys

CHECKED_TARGET = "develop"
SYNC_PREFIX = "sync/"
PREFIX = "Catalogue:"
PROTECTED_DIRS = ("web/src/components/ui/", "web/src/styles/", ".factory/design/")
PROTECTED_FILES = (
    ".factory/ui.lock.json",
    "web/scripts/check-catalogue.mjs",
    "web/scripts/tokens.mjs",
    "web/eslint.config.js",
    "scripts/ci/check_catalogue_changes.py",
    ".github/workflows/react.yml",
)
PACKAGE = "web/package.json"
LINT_STEPS = (
    "eslint .",
    "node scripts/tokens.mjs --check",
    "node scripts/check-catalogue.mjs",
    "node scripts/check-licenses.mjs",
)


def git(*args: str) -> str:
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout


def protected(path: str) -> bool:
    return path.startswith(PROTECTED_DIRS) or path in PROTECTED_FILES


def lint_problems(head: str) -> list[str]:
    """Steps missing from the `lint` script of `web/package.json` at `head`."""
    try:
        package = json.loads(git("show", f"{head}:{PACKAGE}"))
    except (subprocess.CalledProcessError, json.JSONDecodeError):
        return [f"{PACKAGE} is missing or not valid JSON"]
    lint = package.get("scripts", {}).get("lint", "") if isinstance(package, dict) else ""
    lint = lint if isinstance(lint, str) else ""
    steps = [step.strip() for step in lint.split("&&")]
    missing = [step for step in LINT_STEPS if not any(part.startswith(step) for part in steps)]
    return [f"{PACKAGE}: the lint script no longer runs `{step}`" for step in missing]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--base", required=True, help="base revision, e.g. origin/develop")
    parser.add_argument("--head", default="HEAD", help="head revision (default HEAD)")
    parser.add_argument("--target-branch", default=CHECKED_TARGET, help="branch the pull request merges into")
    parser.add_argument("--head-branch", default="", help="pull request branch")
    args = parser.parse_args(argv)

    if args.target_branch != CHECKED_TARGET:
        print(f"{PREFIX} skipped (target {args.target_branch})")
        return 0
    if args.head_branch.startswith(SYNC_PREFIX):
        print(f"{PREFIX} skipped (head {args.head_branch}: updates from ai-factory-core)")
        return 0
    try:
        merge_base = git("merge-base", args.base, args.head).strip()
        changed = git("diff", "--name-only", "--no-renames", merge_base, args.head).splitlines()
    except subprocess.CalledProcessError as exc:
        print(f"{PREFIX} git {' '.join(exc.cmd[1:])} failed: {exc.stderr.strip()}", file=sys.stderr)
        return 2
    touched = sorted(path for path in changed if protected(path))
    weakened = lint_problems(args.head) if PACKAGE in changed else []
    if weakened:
        for problem in weakened:
            print(f"{PREFIX} {problem}", file=sys.stderr)
    if touched:
        print(
            f"{PREFIX} the UI catalogue and the organisation tokens are owned by ai-factory-core; "
            "this pull request changes:",
            file=sys.stderr,
        )
        for path in touched:
            print(f"  {path}", file=sys.stderr)
        print(
            "Restore them from the base branch and request the change in ai-factory-core "
            f"(updates arrive on a {SYNC_PREFIX} branch).",
            file=sys.stderr,
        )
        return 1
    if weakened:
        print("Restore the lint script; the checks are owned by ai-factory-core.", file=sys.stderr)
        return 1
    print(f"{PREFIX} ok (no catalogue, token or lock file changed)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
