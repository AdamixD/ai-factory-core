#!/usr/bin/env python3
"""Catalogue changes check of a `react` product (FR-20, ADR-0031).

The UI catalogue and the organisation tokens are owned by ai-factory-core. A pull request
(into develop, or a hotfix into main) fails when, compared with its merge base, it adds,
changes or removes any of:

- `web/src/components/ui/**` and `web/src/styles/**` (the catalogue and the stylesheet);
- `.factory/ui.lock.json` (their hashes) and `.factory/design/**` (the organisation tokens);
- the files that enforce them: `web/scripts/check-catalogue.mjs`, `web/scripts/tokens.mjs`,
  `web/scripts/check-licenses.mjs`, `web/eslint.config.js` (the catalogue and token
  rules), this script and `.github/workflows/react.yml`.

Lint cannot be switched off around them either: an added line under `web/` with an ESLint
comment (`eslint-disable…` or an inline `/* eslint <rule>: … */` configuration) that names a
guarded rule – the catalogue, token and import-boundary rules of the stack (ADR-0024,
ADR-0031) – or that disables every rule, and any ESLint configuration file under `web/`
besides `web/eslint.config.js`, fail the check.

`web/package.json` may change (dependencies), but its `lint` script must stay exactly the
script of the stack (ESLint without warnings, the token check, the catalogue check and the
licence gate), so no check can be removed or neutralised.

Changing the files and the lock together does not help: only a `sync/` branch (updates from
core, ADR-0021) may change them. A release pull request from `develop` into `main` is
skipped: its changes were checked on their way into develop. The protected paths are fixed
here, not read from a file the pull request could change; product CI runs this script as it
is at the merge base.

Usage: check_catalogue_changes.py --base REV [--head REV] [--target-branch NAME] [--head-branch NAME]
Exit code 0 = ok, 1 = protected files changed, 2 = usage or git error. Standard library only.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys

RELEASE_HEAD = "develop"
SYNC_PREFIX = "sync/"
PREFIX = "Catalogue:"
PROTECTED_DIRS = ("web/src/components/ui/", "web/src/styles/", ".factory/design/")
PROTECTED_FILES = (
    ".factory/ui.lock.json",
    "web/scripts/check-catalogue.mjs",
    "web/scripts/tokens.mjs",
    "web/scripts/check-licenses.mjs",
    "web/eslint.config.js",
    "scripts/ci/check_catalogue_changes.py",
    ".github/workflows/react.yml",
)
# Rules that keep product code on the catalogue, the tokens and the import boundaries.
GUARDED_RULES = (
    "no-restricted-imports",
    "no-restricted-syntax",
    "better-tailwindcss/no-unknown-classes",
    "better-tailwindcss/no-restricted-classes",
    "import-x/no-restricted-paths",
)
# An ESLint directive comment: eslint-disable[-line|-next-line] or an inline rule configuration.
DIRECTIVE = re.compile(r"(?://|/\*)\s*(eslint(?:-disable(?:-next-line|-line)?)?)\b(.*)")
ESLINT_CONFIG = re.compile(r"(^|/)(eslint\.config\.[cm]?[jt]s|\.eslintrc(\.[a-z]+)?)$")
PACKAGE = "web/package.json"
LINT = (
    "eslint . --max-warnings=0 && node scripts/tokens.mjs --check && node scripts/check-catalogue.mjs"
    " && node scripts/check-licenses.mjs"
)


def git(*args: str) -> str:
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout


def protected(path: str) -> bool:
    return path.startswith(PROTECTED_DIRS) or path in PROTECTED_FILES


def lint_problems(head: str) -> list[str]:
    """Why the `lint` script of `web/package.json` at `head` is not the stack's (empty when it is)."""
    try:
        package = json.loads(git("show", f"{head}:{PACKAGE}"))
    except (subprocess.CalledProcessError, json.JSONDecodeError):
        return [f"{PACKAGE} is missing or not valid JSON"]
    scripts = package.get("scripts") if isinstance(package, dict) else None
    lint = scripts.get("lint") if isinstance(scripts, dict) else None
    if lint != LINT:
        return [f"{PACKAGE}: the lint script must be `{LINT}`, found `{lint}`"]
    return []


def lint_bypasses(merge_base: str, head: str, changed: list[str]) -> list[str]:
    """Added `eslint-disable` comments for guarded rules and extra ESLint configurations under web/."""
    problems = [
        f"{path}: an ESLint configuration besides web/eslint.config.js"
        for path in changed
        if path.startswith("web/") and path != "web/eslint.config.js" and ESLINT_CONFIG.search(path)
    ]
    diff = git("-c", "core.quotePath=false", "diff", "--unified=0", "--no-renames", merge_base, head,
               "--", "web/")
    path = ""
    for line in diff.splitlines():
        if line.startswith("+++ "):
            target = line[4:].strip('"')
            path = target[2:] if target.startswith("b/") else ""
            continue
        if not line.startswith("+") or not path:
            continue
        match = DIRECTIVE.search(line)
        if not match:
            continue
        kind, rest = match.groups()
        named = rest.split("*/")[0].split("--")[0]  # rule names, without the comment end
        blanket = kind.startswith("eslint-disable") and not named.strip()
        if blanket or any(rule in named for rule in GUARDED_RULES):
            problems.append(f"{path}: `{line[1:].strip()}` switches off a guarded lint rule")
    return problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--base", required=True, help="base revision, e.g. origin/develop")
    parser.add_argument("--head", default="HEAD", help="head revision (default HEAD)")
    parser.add_argument("--target-branch", default="develop", help="branch the pull request merges into")
    parser.add_argument("--head-branch", default="", help="pull request branch")
    args = parser.parse_args(argv)

    if args.target_branch == "main" and args.head_branch == RELEASE_HEAD:
        print(f"{PREFIX} skipped (release {RELEASE_HEAD} into main)")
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
    try:
        weakened += lint_bypasses(merge_base, args.head, changed)
    except subprocess.CalledProcessError as exc:
        print(f"{PREFIX} git {' '.join(exc.cmd[1:])} failed: {exc.stderr.strip()}", file=sys.stderr)
        return 2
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
        print("Restore the lint script and remove the bypasses; the checks are owned by ai-factory-core.",
              file=sys.stderr)
        return 1
    print(f"{PREFIX} ok (no catalogue, token or lock file changed)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
