#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml==6.0.4", "skills-ref==0.1.1"]
# ///
"""factory sync v0 – generate the Claude agent files of this repository (F1.5).

Usage:
  uv run generator/factory_sync.py            write the generated files
  uv run generator/factory_sync.py --check    fail if they differ from the sources

Sources: policies/<domain>/POLICY.md, skills/af-*/, .factory/factory.yaml and
stacks/<stack>/stack.yaml. Output: .claude/rules/af-*.md, .claude/skills/af-*/,
CLAUDE.md (ADR-0017, ADR-0020). Exit code 0 = ok, 1 = errors or differences.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from factory import compare, sync

COMMAND = "uv run generator/factory_sync.py"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="report differences without writing")
    parser.add_argument("--root", type=Path, default=Path("."), help="repository root (default: .)")
    args = parser.parse_args(argv)
    root = args.root.resolve()

    result = compare(root)[0] if args.check else sync(root)
    if result.errors:
        print("[FAIL] factory sync: invalid sources")
        for error in result.errors:
            print(f"  - {error}")
        return 1
    if args.check:
        if result.changes:
            print(f"[FAIL] generated files differ from their sources – run: {COMMAND}")
            for rel in result.differs:
                print(f"  - {rel}: differs")
            for rel in result.missing:
                print(f"  - {rel}: missing")
            for rel in result.orphaned:
                print(f"  - {rel}: no source (orphaned)")
            return 1
        print("[ok] generated files")
        return 0
    for rel in result.changes:
        print(f"  updated {rel}" if rel not in result.orphaned else f"  removed {rel}")
    print(f"[ok] factory sync ({len(result.changes)} change(s))")
    return 0


if __name__ == "__main__":
    sys.exit(main())
