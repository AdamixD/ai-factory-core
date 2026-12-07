#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml==6.0.4", "skills-ref==0.1.1"]
# ///
"""factory stack – add a stack package to a product made by factory init (US-03, FR-41).

Usage:
  uv run generator/factory_stack.py add <stack> --root <core> --product <dir> [--unreleased] [--skip-speckit]

From a core checkout at the release tag the product's `.factory/factory.lock` names, writes
the stack's template, its sections in `docs/tech.md` and `docs/structure.md` and the glue the
new stacks enable (e.g. `compose.yaml` for [ui, api]), appends the stack to `stacks:` and runs
product sync (`generator/factory/stack.py`, ADR-0047 rule 7). Nothing is committed: the
product's own feature pull request carries the change. Refused, with nothing written, when the
stack is listed or unknown, a second backend, its directory or a glue file exists, the core
fails the Release guard, the lock names another tag, or the product differs from its lock.
`--unreleased` skips the guard and the tag comparison (fixtures; records tag null).
Exit codes: 0 added, 1 invalid sources or conflicts in the sync step, 2 refused (nothing written) or a
failure after the first write (restore the working tree with git), 64 usage.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from factory.product import USAGE
from factory.stack import run


class Usage(Exception):
    pass


class Parser(argparse.ArgumentParser):
    def error(self, message: str):  # exit 64, not argparse's 2 (2 is a refusal)
        raise Usage(message)


def main(argv: list[str] | None = None) -> int:
    parser = Parser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True, parser_class=Parser)
    add = commands.add_parser("add", help="add a stack package to the product")
    add.add_argument("stack", help="stack package from core's stacks/, e.g. fastapi")
    add.add_argument("--root", type=Path, default=Path("."), help="core checkout at the product's release tag (default: .)")
    add.add_argument("--product", type=Path, required=True, help="the product repository made by factory init")
    add.add_argument("--unreleased", action="store_true", help="skip the Release guard and the tag comparison (fixtures; tag null)")
    add.add_argument("--skip-speckit", action="store_true", help="do not reinstall or compare Spec Kit")
    try:
        args = parser.parse_args(argv)
    except Usage as exc:
        print(f"[FAIL] factory stack: {exc}")
        parser.print_usage()
        return USAGE
    return run(args.root, args.product, args.stack, unreleased=args.unreleased, skip_speckit=args.skip_speckit)


if __name__ == "__main__":
    sys.exit(main())
