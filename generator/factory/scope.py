"""Selectors that decide which repositories get a policy or a skill (ADR-0017, ADR-0026).

A scope is one or more space-separated selectors; any match selects:
`org` (every repository), `kind:<core|product>`, `stack:<name>` (a stack package in
`stacks/`, never `common`), `provides:<capability>` (a capability one of the selected
stacks provides, ADR-0047) and `type:<name>` (the profile's product type).
"""

from __future__ import annotations

import re
from pathlib import Path

KINDS = ("core", "product")
CAPABILITIES = ("ui", "api")  # what a stack package gives a product (`provides:`, ADR-0047 rule 2)
SELECTOR = re.compile(r"^(org|kind:[a-z][a-z0-9-]*|stack:[a-z][a-z0-9-]*|provides:[a-z][a-z0-9-]*|type:[a-z][a-z0-9-]*)$")
GRAMMAR = "org, kind:<core|product>, stack:<stack>, provides:<capability> or type:<type>, separated by spaces"


def known_stacks(root: Path) -> set[str]:
    """Stack packages in `root/stacks/` that can be selected (the common layer cannot)."""
    base = root / "stacks"
    if not base.is_dir():
        return set()
    return {p.name for p in base.iterdir() if (p / "stack.yaml").is_file() and p.name != "common"}


def parse_scope(text: object, stacks: set[str], where: str) -> tuple[tuple[str, ...], list[str]]:
    """Selectors of a scope value and the errors that make it unusable."""
    if not isinstance(text, str) or not text.split():
        return (), [f"{where}: scope must be {GRAMMAR}"]
    selectors = tuple(text.split())
    errors: list[str] = []
    for selector in selectors:
        if not SELECTOR.match(selector):
            errors.append(f"{where}: scope selector {selector!r} must be {GRAMMAR}")
            continue
        key, _, name = selector.partition(":")
        if key == "kind" and name not in KINDS:
            errors.append(f"{where}: scope selector {selector!r} names an unknown kind (known: {', '.join(KINDS)})")
        elif key == "stack" and name not in stacks:
            known = ", ".join(sorted(stacks)) or "none"
            errors.append(f"{where}: scope selector {selector!r} names an unknown stack (known: {known})")
        elif key == "provides" and name not in CAPABILITIES:
            errors.append(f"{where}: scope selector {selector!r} names an unknown capability (known: {', '.join(CAPABILITIES)})")
    return (selectors if not errors else ()), errors


def matches(
    selectors: tuple[str, ...], kind: str | None, stacks: tuple[str, ...], type_: str | None, provides: tuple[str, ...] = ()
) -> bool:
    for selector in selectors:
        key, _, name = selector.partition(":")
        if key == "org":
            return True
        if (key == "kind" and name == kind) or (key == "stack" and name in stacks) or (key == "type" and name == type_):
            return True
        if key == "provides" and name in provides:
            return True
    return False
