#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml==6.0.4", "skills-ref==0.1.1"]
# ///
"""Template smoke – run a stack's `smoke:` commands in a product made by init (F1.6, ADR-0024).

Usage:
  uv run generator/stack_smoke.py --stack <name> <product>

Runs every command of `stacks/<name>/stack.yaml` `smoke:` with bash in
`<product>/<directory>`, in order, and stops at the first failure.
Exit code 0 = all passed, 1 = a command failed or the stack is invalid, 64 = usage.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from factory.smoke import smoke

CORE = Path(__file__).resolve().parents[1]
USAGE = 64


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--stack", required=True)
    parser.add_argument("product", type=Path)
    parser.add_argument("--root", type=Path, default=CORE, help=argparse.SUPPRESS)
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return USAGE if exc.code else 0
    errors = smoke(args.root, args.stack, args.product.resolve())
    for error in errors:
        print(f"error: {error}", file=sys.stderr)
    if not errors:
        print(f"template smoke of stack {args.stack!r} passed")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
