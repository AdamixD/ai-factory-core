#!/usr/bin/env python3
"""Upstream skill drift of the stack `fastapi` (core ADR-0052; spec 195, plan decision 19).

`af-fastapi` absorbs parts of the skills FastAPI and Pydantic ship with their source. When the
template's lock file (`stacks/fastapi/template/uv.lock`) moves FastAPI or Pydantic, this script
diffs each upstream skill between the two version tags and, with `--open-issue`, opens one
issue asking to review the absorbed parts and rerun the evals of `af-fastapi`.

Usage: fastapi_skill_drift.py --base REV [--head REV] [--open-issue]
Exit code 0 = no bump or the report was written, 1 = an upstream file could not be read,
2 = usage. Standard library only; `--open-issue` runs `gh issue create`.
"""

from __future__ import annotations

import argparse
import difflib
import re
import subprocess
import sys
import urllib.error
import urllib.request

LOCK = "stacks/fastapi/template/uv.lock"
SKILLS = {
    # package: (repository, tag format, skill path at the tag)
    "fastapi": ("fastapi/fastapi", "{version}", "fastapi/.agents/skills/fastapi/SKILL.md"),
    "pydantic": ("pydantic/pydantic", "v{version}", ".agents/skills/pydantic/SKILL.md"),
}
PACKAGE = re.compile(r'^\[\[package\]\]\nname = "([^"]+)"\nversion = "([^"]+)"', re.MULTILINE)


def locked(rev: str) -> dict[str, str]:
    shown = subprocess.run(["git", "show", f"{rev}:{LOCK}"], capture_output=True, text=True, check=False)
    return dict(PACKAGE.findall(shown.stdout)) if shown.returncode == 0 else {}


def fetch(repository: str, tag: str, path: str) -> str:
    url = f"https://raw.githubusercontent.com/{repository}/{tag}/{path}"
    with urllib.request.urlopen(url, timeout=30) as response:  # noqa: S310 - a fixed https host
        return response.read().decode("utf-8")


def report(base: str, head: str) -> tuple[str, list[str]] | None:
    before, after = locked(base), locked(head)
    bumped = [name for name in SKILLS if before.get(name) and after.get(name) and before[name] != after[name]]
    if not bumped:
        return None
    parts = [
        "The template's lock file moved a library whose agent skill `af-fastapi` absorbs (core ADR-0052).",
        "Review the absorbed parts of `skills/af-fastapi/SKILL.md` against the diff below, update "
        "their version, and rerun the evals of `af-fastapi` in both arms.",
    ]
    for name in bumped:
        repository, tag_format, path = SKILLS[name]
        old_tag, new_tag = tag_format.format(version=before[name]), tag_format.format(version=after[name])
        old, new = fetch(repository, old_tag, path), fetch(repository, new_tag, path)
        diff = "".join(
            difflib.unified_diff(
                old.splitlines(keepends=True), new.splitlines(keepends=True), f"{name}@{old_tag}", f"{name}@{new_tag}"
            )
        )
        parts += [f"\n## {name} {before[name]} → {after[name]}", f"```diff\n{diff or '(no change)'}\n```"]
    return "\n".join(parts), bumped


def open_issue(title: str, body: str) -> None:
    """Open the issue as a Task (ADR-0040); only when the owner has no such type, without one
    (ADR-0043). Any other failure (authentication, network) stops the job."""
    command = ["gh", "issue", "create", "--title", title, "--body", body]
    typed = subprocess.run([*command, "--type", "Task"], capture_output=True, text=True, check=False)
    if typed.returncode == 0:
        print(typed.stdout.strip())
        return
    if "type" not in typed.stderr.lower():
        raise SystemExit(f"error: gh issue create failed: {typed.stderr.strip()}")
    subprocess.run(command, check=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--base", required=True)
    parser.add_argument("--head", default="HEAD")
    parser.add_argument("--open-issue", action="store_true")
    args = parser.parse_args(argv)
    try:
        result = report(args.base, args.head)
    except (urllib.error.URLError, TimeoutError) as exc:
        print(f"error: an upstream skill could not be read: {exc}", file=sys.stderr)
        return 1
    if result is None:
        print("fastapi skill drift: no FastAPI or Pydantic bump in the template's lock file")
        return 0
    body, bumped = result
    print(body)
    if args.open_issue:
        title = f"chore: review af-fastapi after the {' and '.join(bumped)} bump (ADR-0052)"
        open_issue(title, body)
    return 0


if __name__ == "__main__":
    sys.exit(main())
