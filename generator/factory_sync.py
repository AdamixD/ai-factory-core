#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml==6.0.4", "skills-ref==0.1.1"]
# ///
"""factory sync – generate the agent files of this repository, or sync a product from core (F1.5, US-13).

Usage:
  uv run generator/factory_sync.py            write the generated files
  uv run generator/factory_sync.py --check    fail if they differ from the sources
  uv run generator/factory_sync.py --target <product>   generate into a product (F1.6)
  uv run generator/factory_sync.py --root <core> --product <dir> [--check] [--pr] [--unreleased] [--skip-speckit]
                                              product sync from a core checkout (spec 199)

Sources: policies/<domain>/POLICY.md, skills/af-*/, agents/af-*.md, .factory/factory.yaml
and stacks/<stack>/stack.yaml. Output, for the targets the profile's `agents:` selects:
claude – .claude/rules/af-*.md, .claude/skills/af-*/, .claude/agents/af-*.md, CLAUDE.md
(ADR-0017, ADR-0020, ADR-0029); copilot – .github/skills/af-*/, .github/agents/af-*.agent.md,
.github/hooks/af-*.json and, only without the claude target, .github/instructions/af-*.instructions.md
(ADR-0087, ADR-0091, ADR-0103); in core also the
managed copies its profile lists under `managed-copies:`, byte copies of their managed sources
(ADR-0098). Exit code 0 = ok, 1 = errors or differences.

Product mode (`--product`, `generator/factory/product.py`) re-applies, from a core checkout at
a published release tag, the managed files, the UI catalogue, the Spec Kit pin and layers, the
generated files and the AGENTS.md block, and writes `.factory/manifest.json` and
`.factory/factory.lock`; locally changed files become conflicts. `--pr` opens or updates the
pull request from `sync/<issue>-core-vX.Y.Z` into develop; `--check` compares without
writing; `--unreleased` skips the Release guard (fixture products; never with `--pr`).
Exit codes in product mode: 0 done / no difference, 1 invalid sources, differences or
conflicts, 2 refused (Release guard, product git state, push or gh), 64 usage.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from factory import compare, sync
from factory.product import USAGE, run

COMMAND = "uv run generator/factory_sync.py"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="report differences without writing")
    parser.add_argument("--root", type=Path, default=Path("."), help="core root with the sources (default: .)")
    parser.add_argument("--target", type=Path, help="repository to generate into (default: --root), e.g. a product made by factory init")
    parser.add_argument("--product", type=Path, help="product sync: the product repository to sync from the core checkout --root")
    parser.add_argument("--pr", action="store_true", help="product sync: commit on sync/<issue>-core-vX.Y.Z, push and open or edit the pull request")
    parser.add_argument("--unreleased", action="store_true", help="product sync: skip the Release guard and record tag null (fixtures; not with --pr)")
    parser.add_argument("--skip-speckit", action="store_true", help="product sync: do not reinstall or compare Spec Kit")
    args = parser.parse_args(argv)
    root = args.root.resolve()

    if args.product is not None:
        if args.target is not None:
            print("[FAIL] factory sync: --product and --target are mutually exclusive")
            return USAGE
        return run(root, args.product, check=args.check, pr=args.pr, unreleased=args.unreleased, skip_speckit=args.skip_speckit)
    if args.pr or args.unreleased or args.skip_speckit:
        print("[FAIL] factory sync: --pr, --unreleased and --skip-speckit need --product")
        return USAGE

    target = args.target.resolve() if args.target else root
    result = compare(root, target)[0] if args.check else sync(root, target)
    if result.errors:
        print("[FAIL] factory sync: invalid sources")
        for error in result.errors:
            print(f"  - {error}")
        return 1
    if args.check:
        if result.changes:
            print(f"[FAIL] generated files differ from their sources – run: {COMMAND}")
            for state, paths in (("differs", result.differs), ("missing", result.missing)):
                for rel in paths:
                    source = result.sources.get(rel)
                    hint = f" (managed copy of {source}; edit the source, then run factory sync)" if source else ""
                    print(f"  - {rel}: {state}{hint}")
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
