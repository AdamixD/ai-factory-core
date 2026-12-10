#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml==6.0.4", "skills-ref==0.1.1"]
# ///
"""factory init v0 – create a product repository from this core (F1.6, FR-35, ADR-0022).

Usage:
  uv run generator/factory_init.py --product <name> [--stack <s>]... [--agents claude,copilot] <target>

Copies the common layer to the root and each stack to its directory, the managed
files and the Spec Kit pin, installs Spec Kit with the core extension, runs
factory sync into the target and runs `git init` on `develop` without a commit.
The shape of the product follows from what its stacks provide (ADR-0047): there is
no `--ui`. `--agents` names the agent tools the product is worked with (the profile's
`agents:`, default both): the generated files and the Spec Kit integrations of each (ADR-0087).
Missing values are asked for only on a terminal; an agent asks the product owner
in the chat and passes arguments. Exit code 0 = created, 1 = refused or failed,
64 = usage.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from factory.init import Request, core_commit, dirty_warning, init
from factory.profile import AGENT_TOOLS, parse_agents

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
    parser.add_argument("--ui", help=argparse.SUPPRESS)  # gone (ADR-0047): refused with a pointer to --stack
    parser.add_argument("--stack", action="append", default=[], help="stack package from core/stacks (repeatable)")
    parser.add_argument("--agents", default=",".join(AGENT_TOOLS),
                        help=f"comma-separated agent tools the product is worked with (default: {','.join(AGENT_TOOLS)})")
    parser.add_argument("--skip-speckit", action="store_true", help="do not install Spec Kit (tests, offline)")
    args = parser.parse_args(argv)
    if args.ui is not None:
        print("[FAIL] factory init: --ui is gone (ADR-0047): the shape of the product follows from what its stacks provide; pass --stack")
        return USAGE

    agents, errors = parse_agents([part.strip() for part in args.agents.split(",")], "factory init --")
    if errors:
        print("[FAIL] factory init: invalid --agents")
        for error in errors:
            print(f"  - {error}")
        return USAGE

    missing = [name for name in ("target", "product") if getattr(args, name) is None]
    if missing:
        if not sys.stdin.isatty():
            flags = ", ".join("<target>" if name == "target" else f"--{name}" for name in missing)
            print(f"[FAIL] factory init: missing {flags} (an agent asks the product owner and passes them)")
            return USAGE
        if args.product is None:
            args.product = ask("Product name (lower-case, e.g. formula-maker)")
        if not args.stack:
            available = sorted(p.parent.name for p in (CORE / "stacks").glob("*/stack.yaml") if p.parent.name != "common")
            answer = ask(f"Stacks, space-separated (available: {', '.join(available) or 'none yet'})", "")
            args.stack = answer.split()
        if args.target is None:
            args.target = Path(ask("Target directory", f"ai-factory-{args.product}"))

    target = args.target.resolve()
    request = Request(args.product, tuple(args.stack), target, args.skip_speckit, agents)
    warning = dirty_warning(CORE, core_commit(CORE))
    if warning:
        print(warning, file=sys.stderr)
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
