"""Core's copies of managed files (ADR-0098, spec 507).

A `kind: core` profile lists in `managed-copies:` the product paths (`to`) of `managed:` entries of the
common layer (`stacks/common/stack.yaml`) that core installs into itself. `factory sync` writes each copy
at the same path in core, byte for byte from the entry's source (`from`), and `--check` compares it like
every generated file. Copies never count as files sync owns on disk, so a path removed from the key
leaves its file in place as an ordinary file of core (ADR-0098 point 4). The key's shape and kind are
validated by `load_profile`; this module resolves the paths against the common layer.
"""

from __future__ import annotations

from pathlib import Path

from .profile import COMMON, PROFILE, STACKS, Profile, load_stack, stack_options

KEY = "managed-copies"


def render(root: Path, profile: Profile) -> tuple[dict[str, bytes], dict[str, str], list[str]]:
    """Expected copies `{path: bytes}`, their sources `{path: from}` and errors, from core's sources at `root`."""
    if not profile.managed_copies:
        return {}, {}, []
    errors: list[str] = []
    spec = load_stack(root, COMMON, errors, common=True)
    if spec is None:
        return {}, {}, errors
    stack = STACKS / COMMON / "stack.yaml"
    sources = {entry.target: entry.source for entry in stack_options(spec, stack, errors, common=True).managed}
    expected: dict[str, bytes] = {}
    named: dict[str, str] = {}
    for path in profile.managed_copies:
        source = sources.get(path)
        if source is None:
            errors.append(f"{PROFILE}: {KEY}: {path} is not the to of a managed: entry of {stack.as_posix()} (ADR-0098)")
        elif source == path:
            errors.append(f"{PROFILE}: {KEY}: {path} is its own source in {stack.as_posix()}; core has nothing to copy")
        elif not (root / source).is_file():
            errors.append(f"{PROFILE}: {KEY}: {path}: its source {source} is missing")
        else:
            expected[path] = (root / source).read_bytes()
            named[path] = source
    return expected, named, errors
