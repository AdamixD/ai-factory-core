#!/usr/bin/env python3
"""Product list of the core workflow `Product sync` (spec 266, ADR-0021).

The list `.github/sync-products.json` names the products a core release is synced into:
  {"schema": 1, "products": [{"repository": "<owner>/ai-factory-<name>"}]}
Each entry is unique, all share one owner (the sync GitHub App's installation), and core
itself is never one (case-insensitive).

  sync_products.py check     [--file F]                 the format (core pull request CI)
  sync_products.py matrix    [--file F] [--product R]   prints `owner=<owner>` and
                                                        `matrix={"include": [{"repository", "name"}]}`;
                                                        --product keeps one entry (empty = all)
  sync_products.py preflight [--file F] --installed J   every entry is in the App installation's
                                                        repositories: J is the output of
                                                        `gh api --paginate --slurp /installation/repositories`
                                                        (a list of pages), one page, or a list of names

Exit code 0 = ok, 1 = problems found, 2 = usage or unreadable file. Standard library only.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

LIST = Path(__file__).resolve().parents[2] / ".github/sync-products.json"
SCHEMA = 1
REPOSITORY = re.compile(r"^(?P<owner>[A-Za-z0-9][A-Za-z0-9-]{0,38})/(?P<name>ai-factory-[a-z0-9]+(?:-[a-z0-9]+)*)$")
CORE = "ai-factory-core"
PREFIX = "Product list:"


class Unreadable(Exception):
    """A file that is missing or not JSON (exit 2)."""


def load(path: Path) -> object:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise Unreadable(f"cannot read {path}: {exc}") from exc


def problems(data: object) -> list[str]:
    """Every rule the list breaks; empty when it is valid."""
    if not isinstance(data, dict):
        return ["the list must be a JSON object with `schema` and `products`"]
    found = [f"unknown key `{key}` at the top level" for key in sorted(set(data) - {"schema", "products"})]
    if data.get("schema") != SCHEMA:
        found.append(f"`schema` must be {SCHEMA}")
    products = data.get("products")
    if not isinstance(products, list):
        return found + ["`products` must be a list"]
    if not products:
        found.append("no products: list at least one `{\"repository\": \"<owner>/ai-factory-<name>\"}`")
    seen: dict[str, str] = {}
    owners: set[str] = set()
    for index, item in enumerate(products):
        where = f"products[{index}]"
        if not isinstance(item, dict):
            found.append(f"{where} must be an object {{\"repository\": …}}")
            continue
        found += [f"{where}: unknown key `{key}`" for key in sorted(set(item) - {"repository"})]
        repository = item.get("repository")
        match = REPOSITORY.match(repository) if isinstance(repository, str) else None
        if not match:
            found.append(f"{where}: repository {repository!r} is not `<owner>/ai-factory-<name>` (lowercase kebab-case name)")
            continue
        if match["name"] == CORE:
            found.append(f"{where}: {repository} is ai-factory-core itself; core is never a sync target")
        key = repository.lower()
        if key in seen:
            found.append(f"{where}: duplicate of {seen[key]}")
        seen.setdefault(key, repository)
        owners.add(match["owner"].lower())
    if len(owners) > 1:
        found.append(f"products of one owner only (the sync App's installation), found {', '.join(sorted(owners))}")
    return found


def entries(data: dict) -> list[str]:
    return [item["repository"] for item in data["products"]]


def installed_names(data: object) -> set[str]:
    """Repository full names from the installation answer (pages, one page or names)."""
    pages = data if isinstance(data, list) else [data]
    names: set[str] = set()
    for page in pages:
        if isinstance(page, str):
            names.add(page.lower())
        elif isinstance(page, dict) and isinstance(page.get("repositories"), list):
            for repository in page["repositories"]:
                if not isinstance(repository, dict) or not isinstance(repository.get("full_name"), str):
                    raise Unreadable("installation answer: a repository without `full_name`")
                names.add(repository["full_name"].lower())
        else:
            raise Unreadable("installation answer: expected pages of /installation/repositories or a list of names")
    return names


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("check", "matrix", "preflight"):
        command = sub.add_parser(name)
        command.add_argument("--file", type=Path, default=LIST)
        if name == "matrix":
            command.add_argument("--product", default="")
        if name == "preflight":
            command.add_argument("--installed", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        data = load(args.file)
        found = problems(data)
        if found:
            for problem in found:
                print(f"{PREFIX} {problem}")
            return 1
        listed = entries(data)
        if args.command == "check":
            print(f"{PREFIX} ok ({len(listed)} product(s))")
            return 0
        if args.command == "matrix":
            if args.product:
                listed = [r for r in listed if r.lower() == args.product.lower()]
                if not listed:
                    print(f"{PREFIX} {args.product} is not in {args.file.name}")
                    return 1
            owner = listed[0].split("/", 1)[0]
            matrix = {"include": [{"repository": r, "name": r.split("/", 1)[1]} for r in listed]}
            print(f"owner={owner}")
            print(f"matrix={json.dumps(matrix, separators=(',', ':'))}")
            return 0
        names = installed_names(load(args.installed))
        missing = [r for r in listed if r.lower() not in names]
        for repository in missing:
            print(f"{PREFIX} the sync App is not installed on {repository}: install it there "
                  "(docs/runbooks/sync-app.md) or remove the entry")
        if missing:
            return 1
        print(f"{PREFIX} the sync App is installed on all {len(listed)} product(s)")
        return 0
    except Unreadable as exc:
        print(f"{PREFIX} {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
