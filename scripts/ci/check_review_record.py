#!/usr/bin/env python3
"""Review record check (FR-19, ADR-0030; spec 057 FR-014).

A pull request into develop that adds a spec directory specs/<name>/ (the full
path, NFR-08) must carry the review record specs/<name>/review.md written by
`af-code-review`:

- the record has at least one round `## Round <n> – <YYYY-MM-DD> – `<sha>``;
- the last round's SHA is a commit on the branch (an ancestor of the head);
- after that SHA the branch has only merge commits, commits of the base, and
  commits that change nothing but review.md (recording the round or an override);
- the last round has `No findings.` or a findings table whose every row has a
  severity P0..P3 and a status `open`, `fixed in <sha>` or `overridden: <reason>`
  with a non-empty reason, and no P0 or P1 finding is `open`.

A pull request that adds no spec directory (the lean path) passes; pull requests
into another branch (main) or from sync/ branches are skipped, as in the spec
artefacts check.

Usage: check_review_record.py --base REV [--head REV] [--target-branch NAME] [--head-branch NAME]
Exit code 0 = ok, 1 = problems found, 2 = usage or git error. Standard library only.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys

CHECKED_TARGET = "develop"
SKIPPED_HEAD_PREFIX = "sync/"
PREFIX = "Review record:"
RECORD = "review.md"
ROUND = re.compile(r"^## Round (\d+) [–-] (\d{4}-\d{2}-\d{2}) [–-] `([0-9a-f]{7,40})`\s*$")
SEVERITY = re.compile(r"^P[0-3]$")
FIXED = re.compile(r"^fixed in `?[0-9a-f]{7,40}`?$")
OVERRIDDEN = re.compile(r"^overridden:(.*)$")
SEPARATOR = re.compile(r"^:?-{3,}:?$")
BLOCKING = ("P0", "P1")
CELL_BORDER = re.compile(r"(?<!\\)\|")  # a pipe not escaped as \| (GFM)


def git(*args: str) -> str:
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout


def succeeds(*args: str) -> bool:
    return subprocess.run(["git", *args], capture_output=True).returncode == 0


def new_spec_dirs(merge_base: str, head: str) -> list[str]:
    changed = git("diff", "--name-only", "--no-renames", merge_base, head).splitlines()
    existing = set(git("ls-tree", "-d", "--name-only", merge_base, "specs/").splitlines())
    found = {"/".join(path.split("/")[:2]) for path in changed if path.startswith("specs/") and path.count("/") >= 2}
    return sorted(found - existing)


def last_round(text: str) -> tuple[str | None, int | None, list[str]]:
    """(SHA, number, body lines) of the last round; SHA None when the record has no round."""
    lines = text.splitlines()
    starts = [i for i, line in enumerate(lines) if ROUND.match(line)]
    if not starts:
        return None, None, []
    start = starts[-1]
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    match = ROUND.match(lines[start])
    return match.group(3), int(match.group(1)), lines[start + 1 : end]


def findings_table(body: list[str]) -> tuple[list[str], list[list[str]]] | None:
    """(lower-case header, data rows) of the findings table of a round; None without a table."""
    rows = [[cell.strip() for cell in CELL_BORDER.split(line.strip().strip("|"))] for line in body if line.strip().startswith("|")]
    if not rows:
        return None
    data = [cells for cells in rows[1:] if not all(SEPARATOR.match(cell) for cell in cells)]
    return [cell.lower() for cell in rows[0]], data


def columns(header: list[str]) -> tuple[int, int, int | None] | None:
    """Indexes of Severity, Status and ID (None without an ID column); None without Severity or Status."""
    if "severity" not in header or "status" not in header:
        return None
    return header.index("severity"), header.index("status"), header.index("id") if "id" in header else None


def open_blocking(body: list[str]) -> list[str]:
    """IDs (or whole rows without an ID column) of the open P0 and P1 findings of a round."""
    table = findings_table(body)
    found = columns(table[0]) if table else None
    if found is None:
        return []
    header, data = table
    sev, stat, ident = found
    return [cells[ident] if ident is not None else " | ".join(cells) for cells in data
            if len(cells) == len(header) and cells[stat] == "open" and cells[sev] in BLOCKING]


def finding_problems(where: str, body: list[str]) -> list[str]:
    table = findings_table(body)
    if table is None:
        if any(line.strip() == "No findings." for line in body):
            return []
        return [f"{where}: neither a findings table nor 'No findings.'"]
    header, data = table
    found = columns(header)
    if found is None:
        return [f"{where}: the findings table needs the columns Severity and Status"]
    sev, stat, ident = found
    problems: list[str] = []
    for cells in data:
        if len(cells) != len(header):
            problems.append(f"{where}: row {' | '.join(cells)!r} has {len(cells)} cells, the header {len(header)}")
            continue
        name = cells[ident] if ident is not None else " | ".join(cells)
        severity, status = cells[sev], cells[stat]
        if not SEVERITY.match(severity):
            problems.append(f"{where}: {name}: severity {severity!r} is not P0..P3")
        override = OVERRIDDEN.match(status)
        if status == "open":
            if severity in BLOCKING:
                problems.append(f"{where}: {name}: open {severity} finding (fix it and review again, or record the maintainer's override)")
        elif override:
            if not override.group(1).strip():
                problems.append(f"{where}: {name}: override without a reason")
        elif not FIXED.match(status):
            problems.append(f"{where}: {name}: status {status!r} is not open, 'fixed in <sha>' or 'overridden: <reason>'")
    return problems


def commits_after(sha: str, head: str, base: str | None, path: str) -> list[tuple[str, list[str]]]:
    """Non-merge commits after the reviewed SHA, not on the base, that change files other than the record."""
    exclude = ["--not", base] if base else []
    found: list[tuple[str, list[str]]] = []
    for commit in git("rev-list", "--no-merges", f"{sha}..{head}", *exclude).split():
        files = git("diff-tree", "--no-commit-id", "--name-only", "-r", commit).splitlines()
        others = [f for f in files if f != path]
        if others:
            found.append((commit, others))
    return found


def check_dir(directory: str, base: str, head: str) -> list[str]:
    path = f"{directory}/{RECORD}"
    if not succeeds("cat-file", "-e", f"{head}:{path}"):
        return [f"{path}: missing; run af-code-review on the branch and commit the round (FR-19)"]
    sha, number, body = last_round(git("show", f"{head}:{path}"))
    if sha is None:
        return [f"{path}: no round '## Round <n> – <YYYY-MM-DD> – `<sha>`'"]
    where = f"{path} round {number}"
    if not succeeds("rev-parse", "--verify", "--quiet", f"{sha}^{{commit}}"):
        return [f"{where}: commit {sha} not found"]
    if not succeeds("merge-base", "--is-ancestor", sha, head):
        return [f"{where}: commit {sha} is not on the branch"]
    problems = [
        f"{where}: commit {commit[:7]} after the reviewed {sha} changes {', '.join(others[:5])}; "
        "review the new HEAD (af-code-review) and record a new round"
        for commit, others in commits_after(sha, head, base, path)
    ]
    return problems + finding_problems(where, body)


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
    if args.head_branch.startswith(SKIPPED_HEAD_PREFIX):
        print(f"{PREFIX} skipped (head {args.head_branch})")
        return 0
    try:
        merge_base = git("merge-base", args.base, args.head).strip()
        directories = new_spec_dirs(merge_base, args.head)
        problems = [problem for directory in directories for problem in check_dir(directory, args.base, args.head)]
    except subprocess.CalledProcessError as exc:
        print(f"{PREFIX} git {' '.join(exc.cmd[1:])} failed: {exc.stderr.strip()}", file=sys.stderr)
        return 2
    if problems:
        for problem in problems:
            print(f"{PREFIX} {problem}", file=sys.stderr)
        return 1
    if directories:
        print(f"{PREFIX} ok ({', '.join(f'{d}/{RECORD}' for d in directories)})")
    else:
        print(f"{PREFIX} no new spec directory (lean path)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
