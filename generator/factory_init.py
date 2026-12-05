#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml==6.0.4", "skills-ref==0.1.1"]
# ///
"""factory init v0 – create a product repository from this core (F1.6, FR-11, ADR-0022).

Usage:
  uv run generator/factory_init.py --product <name> --ui none|web [--stack <s>]... <target>

Copies the common layer to the root and each stack to its directory, the managed
files and the Spec Kit pin, installs Spec Kit with the core extension, runs
factory sync into the target and runs `git init` on `develop` without a commit.
Missing values are asked for only on a terminal; an agent asks the product owner
in the chat and passes arguments. Exit code 0 = created, 1 = refused or failed,
64 = usage.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from factory.init import Request, init

CORE = Path(__file__).resolve().parents[1]
USAGE = 64


def ask(prompt: str, default: str | None = None) -> str:
    suffix = f" [{default}]" if default is not None else ""
    answer = input(f"{prompt}{suffix}: ").strip()
    return answer or (default or "")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("target", type=Path, nargs="?", help="new or empty directory for the product")
    parser.add_argument("--product", help="product name, e.g. formula-maker (repository ai-factory-<name>)")
    parser.add_argument("--ui", choices=["none", "web"], help="user interface of the product (ADR-0011)")
    parser.add_argument("--stack", action="append", default=[], help="stack package from core/stacks (repeatable)")
    parser.add_argument("--skip-speckit", action="store_true", help="do not install Spec Kit (tests, offline)")
    args = parser.parse_args(argv)

    missing = [name for name in ("target", "product", "ui") if getattr(args, name) is None]
    if missing:
        if not sys.stdin.isatty():
            flags = ", ".join("<target>" if name == "target" else f"--{name}" for name in missing)
            print(f"[FAIL] factory init: missing {flags} (an agent asks the product owner and passes them)")
            return USAGE
        if args.product is None:
            args.product = ask("Product name (lower-case, e.g. formula-maker)")
        if args.ui is None:
            args.ui = ask("User interface (none or web)", "none")
        if not args.stack:
            available = sorted(p.parent.name for p in (CORE / "stacks").glob("*/stack.yaml") if p.parent.name != "common")
            answer = ask(f"Stacks, space-separated (available: {', '.join(available) or 'none yet'})", "")
            args.stack = answer.split()
        if args.target is None:
            args.target = Path(ask("Target directory", f"ai-factory-{args.product}"))

    target = args.target.resolve()
    request = Request(args.product, args.ui, tuple(args.stack), target, args.skip_speckit)
    errors = init(CORE, request)
    if errors:
        print("[FAIL] factory init")
        for error in errors:
            print(f"  - {error}")
        return 1
    print(f"[ok] factory init: {target}")
    print("Next: the maintainer follows docs/runbooks/bootstrap.md in the product (the GitHub")
    print("repository, a bootstrap issue, the first commit, main, the first push, the default branch).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
