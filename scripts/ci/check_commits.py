#!/usr/bin/env python3
"""Commit message check (constitution VIII, NFR-07).

Subjects follow Conventional Commits with the GitHub issue number:
`<type>[(scope)][!]: #<issue> <description>`, e.g. `feat: #12 add router`.

Checked: the pull request title (`--title`; the merge train makes it the squash
subject on develop) and the subject of every non-merge commit in `--range`
(merge commits come from the merge train's branch update and are skipped).
`Co-Authored-By` is not checked: whether an agent contributed is not knowable
from the commit.

Usage: check_commits.py [--title TEXT] [--range BASE..HEAD]
Exit code 0 = ok, 1 = problems found, 2 = usage or git error. Standard library only.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys

TYPES = ("build", "chore", "ci", "docs", "feat", "fix", "perf", "refactor", "revert", "style", "test")
SUBJECT = re.compile(rf"^(?:{'|'.join(TYPES)})(?:\([a-z0-9][a-z0-9-]*\))?!?: #[1-9][0-9]* \S")
EXAMPLE = "feat: #12 add router"


def check_subject(subject: str) -> str | None:
    """Return an error message, or None when the subject is valid."""
    if SUBJECT.match(subject):
        return None
    return f"not '<type>[(scope)][!]: #<issue> <description>' (e.g. '{EXAMPLE}'; types: {', '.join(TYPES)})"


def commits(rev_range: str) -> list[tuple[str, str]]:
    out = subprocess.run(
        ["git", "log", "--no-merges", "--format=%h%x09%s", rev_range],
        check=True, capture_output=True, text=True,
    ).stdout
    return [tuple(line.split("\t", 1)) for line in out.splitlines() if line]  # type: ignore[misc]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--title", help="pull request title")
    parser.add_argument("--range", dest="rev_range", help="commits to check, e.g. origin/develop..HEAD")
    args = parser.parse_args(argv)
    if args.title is None and args.rev_range is None:
        parser.error("give --title, --range or both")

    errors: list[str] = []
    if args.title is not None and (msg := check_subject(args.title)):
        errors.append(f"pull request title {args.title!r}: {msg}")
    if args.rev_range is not None:
        try:
            found = commits(args.rev_range)
        except subprocess.CalledProcessError as exc:
            print(f"check_commits: git log {args.rev_range} failed: {exc.stderr.strip()}", file=sys.stderr)
            return 2
        for sha, subject in found:
            if msg := check_subject(subject):
                errors.append(f"commit {sha} {subject!r}: {msg}")

    for error in errors:
        print(f"::error::{error}")
    if errors:
        print("Fix: reword the title or the commits (git rebase -i, or git commit --amend for the last one).")
        return 1
    print("Commit messages: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
