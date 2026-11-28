#!/usr/bin/env python3
"""Document ID checks (ADR-0006 baseline).

- ADR files are named ADR-NNNN-kebab.md, numbers are unique, frontmatter has a status.
- docs/adr/README.md lists every ADR exactly once, with the status from its file.
- Requirement IDs (FR-NN, NFR-NN) in docs/requirements/requirements.md are unique.

Exit code 0 = ok, 1 = problems found. Standard library only.
"""

from __future__ import annotations

import re
import sys
from collections import Counter
from pathlib import Path

ADR_DIR = Path("docs/adr")
ADR_INDEX = ADR_DIR / "README.md"
REQUIREMENTS = Path("docs/requirements/requirements.md")
ADR_NAME = re.compile(r"^ADR-(\d{4})-[a-z0-9]+(?:-[a-z0-9]+)*\.md$")
INDEX_ROW = re.compile(r"^\|\s*\[ADR-(\d{4})\]\(([^)]+)\)\s*\|[^|]*\|\s*([^|]+?)\s*\|\s*$")
REQ_ROW = re.compile(r"^\|\s*((?:FR|NFR)-\d{2,})\s*\|")
STATUS = re.compile(r"^status:\s*(.+?)\s*$", re.MULTILINE)


def check_adrs(root: Path) -> list[str]:
    errors: list[str] = []
    adr_dir = root / ADR_DIR
    files = sorted(p for p in adr_dir.glob("ADR-*.md"))
    numbers: dict[str, Path] = {}
    statuses: dict[str, str] = {}
    for path in files:
        match = ADR_NAME.match(path.name)
        if not match:
            errors.append(f"bad ADR file name: {path.name} (expected ADR-NNNN-kebab.md)")
            continue
        number = match.group(1)
        if number in numbers:
            errors.append(f"duplicate ADR number {number}: {numbers[number].name}, {path.name}")
        numbers[number] = path
        text = path.read_text(encoding="utf-8")
        status = STATUS.search(text.split("---", 2)[1] if text.startswith("---") else "")
        if not status:
            errors.append(f"{path.name}: missing status in frontmatter")
        else:
            statuses[number] = status.group(1)

    index_path = root / ADR_INDEX
    if not index_path.is_file():
        return errors + [f"missing {ADR_INDEX}"]
    listed: Counter[str] = Counter()
    for line in index_path.read_text(encoding="utf-8").splitlines():
        row = INDEX_ROW.match(line)
        if not row:
            continue
        number, link, status = row.groups()
        listed[number] += 1
        if number not in numbers:
            errors.append(f"index lists ADR-{number}, but no such file exists")
            continue
        if link != numbers[number].name:
            errors.append(f"index link for ADR-{number} is {link}, file is {numbers[number].name}")
        if number in statuses and status != statuses[number]:
            errors.append(f"index status for ADR-{number} is {status!r}, file says {statuses[number]!r}")
    errors += [f"ADR-{n} listed {c} times in index" for n, c in listed.items() if c > 1]
    errors += [f"ADR-{n} missing from index" for n in numbers if n not in listed]
    return errors


def check_requirements(root: Path) -> list[str]:
    path = root / REQUIREMENTS
    if not path.is_file():
        return [f"missing {REQUIREMENTS}"]
    ids = [m.group(1) for line in path.read_text(encoding="utf-8").splitlines()
           if (m := REQ_ROW.match(line))]
    return [f"duplicate requirement ID {i}" for i, c in Counter(ids).items() if c > 1]


def main() -> int:
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    failed = False
    for name, check in (("adr", check_adrs), ("requirements", check_requirements)):
        errors = check(root)
        print(f"[{'FAIL' if errors else 'ok'}] {name}")
        for error in errors:
            print(f"  - {error}")
        failed |= bool(errors)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
