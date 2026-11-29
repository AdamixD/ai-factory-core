#!/usr/bin/env python3
"""Skill copies check (ADR-0002, until the generator of F1.5 replaces it).

Skills are authored in skills/<name>/. Until `factory sync` exists, a skill that
Claude Code must load is copied by hand to .claude/skills/<name>/. Every file of
such a copy must be identical to its source, and the copy must not have extra files.

Exit code 0 = ok, 1 = problems found. Standard library only.
"""

from __future__ import annotations

import sys
from pathlib import Path

SOURCE = Path("skills")
COPIES = (Path(".claude/skills"),)


def files(root: Path) -> set[str]:
    return {str(p.relative_to(root)) for p in root.rglob("*") if p.is_file()}


def check(root: Path) -> list[str]:
    errors: list[str] = []
    source_root = root / SOURCE
    if not source_root.is_dir():
        return errors
    for skill in sorted(p for p in source_root.iterdir() if p.is_dir()):
        for copies in COPIES:
            copy = root / copies / skill.name
            if not copy.is_dir():
                continue
            src, dst = files(skill), files(copy)
            for rel in sorted(src - dst):
                errors.append(f"{copies / skill.name}: missing {rel}")
            for rel in sorted(dst - src):
                errors.append(f"{copies / skill.name}: extra file {rel} (edit {SOURCE / skill.name})")
            for rel in sorted(src & dst):
                if (skill / rel).read_bytes() != (copy / rel).read_bytes():
                    errors.append(f"{copies / skill.name / rel} differs from {SOURCE / skill.name / rel}")
    return errors


def main() -> int:
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    errors = check(root)
    print(f"[{'FAIL' if errors else 'ok'}] skill copies")
    for error in errors:
        print(f"  - {error}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
