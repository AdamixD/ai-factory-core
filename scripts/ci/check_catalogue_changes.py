#!/usr/bin/env python3
"""Catalogue changes check of a `react` product (FR-20, ADR-0031, ADR-0036).

The UI catalogue and the organisation tokens are owned by ai-factory-core. A pull request
(into develop, or a hotfix into main) fails when, compared with its merge base, it adds,
changes or removes any of:

- `web/src/components/ui/**`, `web/src/components/blocks/**` and `web/src/styles/**` (the
  catalogue components, its blocks and the stylesheet);
- `.factory/ui.lock.json` (their hashes) and `.factory/design/**` (the organisation tokens
  and the UX standard);
- the files that enforce them: `web/scripts/check-catalogue.mjs`, `web/scripts/tokens.mjs`,
  `web/scripts/check-licenses.mjs`, `web/scripts/check-bundle.mjs`, `web/vite.config.ts`
  (the motion chunk and the module list the bundle check reads), `web/eslint.config.js`
  (the catalogue, token, anti-slop and end-to-end rules), this script and
  `.github/workflows/react.yml`;
- the end-to-end gates (spec 061 FR-008, ADR-0037): the state helper `web/e2e/state.ts` (axe
  scan and screenshot comparison), `web/playwright.config.ts`, the baseline scripts
  `web/scripts/baselines.mjs` and `web/scripts/e2e-shots.mjs`, and the baselines of the
  catalogue showcase `web/e2e/__screenshots__/catalogue.spec.ts/`.

`web/package.json` may change (dependencies), but its `scripts` must stay exactly the
stack's: the `lint` script runs ESLint without warnings, with `--no-inline-config` (no comment
can switch a rule off) and `-c eslint.config.js` (no nested configuration applies), then the
token check, the catalogue check and the licence gate; and no other script (such as a
`prelint` or an install lifecycle script) can run before them in CI. Other build
configuration (dependencies) is left to review (ADR-0031).

Changing the files and the lock together does not help, and no branch name alone exempts a
pull request: updates from core arrive through product sync (ADR-0021), and a pull request
into develop is skipped only when scripts/ci/sync_exemption.py finds it an exempt sync pull
request (branch sync/<issue>-core-vX.Y.Z, the lock's tag, only files owned by sync; the
required job `Core sync` checks their content; ADR-0064). Any other sync/ head is checked like
any other (core ADR-0042). Product CI puts the helper next to this script: core's copy at the
tag of a sync/<issue>-core-vX.Y.Z head whose merge base has core-sync.yml, else the merge
base's, never the pull request's (core ADR-0112); without one nothing is exempt. A release
pull request from `develop` into `main` is skipped: its changes were checked on their way into
develop. The protected paths are fixed here, not read from a file the pull request could change;
product CI runs this script as it is at the merge base.

Standalone on purpose: product CI runs this script from the merge base, where
scripts/ci/process_rules.py may be absent or older, so it keeps its own RELEASE_HEAD, SYNC_TARGET
and skip_reason (core ADR-0064, ADR-0065); scripts/tests/test_process_rules.py fails when they
differ from the module.

Usage: check_catalogue_changes.py --base REV [--head REV] [--target-branch NAME] [--head-branch NAME]
Exit code 0 = ok, 1 = protected files changed, 2 = usage or git error. Standard library only.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    import sync_exemption  # noqa: E402
except ImportError:  # no helper next to this copy (the merge base has none, ADR-0064): nothing is exempt
    sync_exemption = None

RELEASE_HEAD = "develop"
SYNC_TARGET = "develop"  # sync pull requests merge into develop (ADR-0064)
PREFIX = "Catalogue:"
PROTECTED_DIRS = (
    "web/src/components/ui/",
    "web/src/components/blocks/",
    "web/src/styles/",
    ".factory/design/",
    "web/e2e/__screenshots__/catalogue.spec.ts/",
)
PROTECTED_FILES = (
    ".factory/ui.lock.json",
    "web/scripts/check-catalogue.mjs",
    "web/scripts/tokens.mjs",
    "web/scripts/check-licenses.mjs",
    "web/scripts/check-bundle.mjs",
    "web/vite.config.ts",
    "web/eslint.config.js",
    "web/e2e/state.ts",
    "web/playwright.config.ts",
    "web/scripts/baselines.mjs",
    "web/scripts/e2e-shots.mjs",
    "scripts/ci/check_catalogue_changes.py",
    ".github/workflows/react.yml",
)
PACKAGE = "web/package.json"
LINT = (
    "eslint . --max-warnings=0 --no-inline-config -c eslint.config.js && node scripts/tokens.mjs --check"
    " && node scripts/check-catalogue.mjs && node scripts/check-licenses.mjs"
)
# The npm scripts of the stack template (stacks/react/template/package.json; a core test keeps
# them equal).
SCRIPTS = {
    "dev": "vite",
    "build": "tsc -b && vite build && node scripts/check-bundle.mjs",
    "preview": "vite preview",
    "typecheck": "tsc -b --noEmit",
    "test": "vitest run",
    "e2e": "playwright test",
    "e2e:shots": "node scripts/e2e-shots.mjs",
    "e2e:accept": "node scripts/baselines.mjs accept",
    "e2e:update": "node scripts/baselines.mjs update",
    "lint": LINT,
    "tokens": "node scripts/tokens.mjs",
}


def git(*args: str) -> str:
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout


def protected(path: str) -> bool:
    return path.startswith(PROTECTED_DIRS) or path in PROTECTED_FILES


def script_problems(head: str) -> list[str]:
    """Why the `scripts` of `web/package.json` at `head` are not the stack's (empty when they are)."""
    try:
        package = json.loads(git("show", f"{head}:{PACKAGE}"))
    except (subprocess.CalledProcessError, json.JSONDecodeError):
        return [f"{PACKAGE} is missing or not valid JSON"]
    scripts = package.get("scripts") if isinstance(package, dict) else None
    scripts = scripts if isinstance(scripts, dict) else {}
    problems = []
    for name in sorted(set(scripts) | set(SCRIPTS)):
        expected, found = SCRIPTS.get(name), scripts.get(name)
        if found != expected:
            problems.append(f"{PACKAGE}: the script `{name}` must be `{expected}`, found `{found}`")
    return problems


def skip_reason(base: str, head: str, target: str, head_branch: str) -> str | None:
    """Why this check skips the pull request, or None: the release into main, an exempt sync
    pull request into develop. A hotfix into main is checked."""
    if target == "main" and head_branch == RELEASE_HEAD:
        return f"release {RELEASE_HEAD} into main"
    if target == SYNC_TARGET and sync_exemption and sync_exemption.exemption(base, head, head_branch)[0]:
        return "sync pull request from core, ADR-0064"
    return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--base", required=True, help="base revision, e.g. origin/develop")
    parser.add_argument("--head", default="HEAD", help="head revision (default HEAD)")
    parser.add_argument("--target-branch", default="develop", help="branch the pull request merges into")
    parser.add_argument("--head-branch", default="", help="pull request branch")
    args = parser.parse_args(argv)

    try:
        reason = skip_reason(args.base, args.head, args.target_branch, args.head_branch)
        if reason:
            print(f"{PREFIX} skipped ({reason})")
            return 0
        merge_base = git("merge-base", args.base, args.head).strip()
        changed = git("-c", "core.quotePath=false", "diff", "--name-only", "--no-renames", merge_base,
                      args.head).splitlines()
    except subprocess.CalledProcessError as exc:
        print(f"{PREFIX} git {' '.join(exc.cmd[1:])} failed: {exc.stderr.strip()}", file=sys.stderr)
        return 2
    touched = sorted(path for path in changed if protected(path))
    weakened = script_problems(args.head) if PACKAGE in changed else []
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
            "(updates arrive through product sync).",
            file=sys.stderr,
        )
        return 1
    if weakened:
        print("Restore the npm scripts; the checks are owned by ai-factory-core.", file=sys.stderr)
        return 1
    print(f"{PREFIX} ok (no catalogue, token or lock file changed)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
