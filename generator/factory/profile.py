"""Repository profile (`.factory/factory.yaml`) and stack packages (`stacks/<stack>/stack.yaml`).

A stack declares `directory:`; its file-class globs are relative to it. The common
layer `stacks/common/` has no directory and applies to every `kind: product` profile.
Class `ui` is accepted only in a stack with `ui: true`. A `kind: core` profile may
declare its own `file-classes:` (globs from the repository root, spec 061 FR-001).
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import yaml

from .policies import FILE_CLASSES, Policy
from .scope import matches

PROFILE = Path(".factory/factory.yaml")
STACKS = Path("stacks")
COMMON = "common"
DIRECTORY = re.compile(r"[a-z][a-z0-9-]*")


@dataclass(frozen=True)
class Profile:
    stacks: tuple[str, ...]
    type: str | None
    globs: dict[str, tuple[str, ...]]  # file class -> globs of all selected stacks, in profile order
    kind: str | None = None  # core | product

    def selects(self, scope: tuple[str, ...]) -> bool:
        """Whether a policy or skill with these scope selectors applies to this repository."""
        return matches(scope, self.kind, self.stacks, self.type)

    def paths(self, policy: Policy) -> tuple[str, ...] | None:
        """Globs for a path-scoped policy; None for an `always` policy."""
        if policy.applies_to is None:
            return None
        globs: list[str] = []
        for cls in policy.applies_to:
            for glob in self.globs.get(cls, ()):
                if glob not in globs:
                    globs.append(glob)
        return tuple(globs)


def read_yaml(root: Path, path: Path, errors: list[str]) -> dict:
    try:
        data = yaml.safe_load((root / path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        errors.append(f"{path}: missing")
        return {}
    except yaml.YAMLError as exc:
        errors.append(f"{path}: not valid YAML: {exc}")
        return {}
    if not isinstance(data, dict):
        errors.append(f"{path}: must be a mapping")
        return {}
    return data


def load_stack(source: Path, name: str, errors: list[str], *, common: bool = False) -> dict | None:
    """Validate `stacks/<name>/stack.yaml`; return the mapping or None when it is unusable."""
    path = STACKS / name / "stack.yaml"
    if not (source / path).is_file():
        errors.append(f"unknown stack {name!r} ({path} is missing)")
        return None
    spec = read_yaml(source, path, errors)
    if spec.get("schema") != 1:
        errors.append(f"{path}: schema must be 1")
    directory = spec.get("directory")
    if common:
        if directory is not None:
            errors.append(f"{path}: the common layer is copied to the root and has no directory")
    elif not isinstance(directory, str) or not DIRECTORY.fullmatch(directory):
        errors.append(f"{path}: directory must be one path segment such as web or api")
        return None
    return spec


@dataclass(frozen=True)
class Managed:
    source: str  # core path
    target: str  # product path


@dataclass(frozen=True)
class StackOptions:
    """Parts of `stack.yaml` used by init and the template smoke (ADR-0024)."""

    ui: bool
    managed: tuple[Managed, ...]
    smoke: tuple[str, ...]
    catalogue: str | None = None  # manifest of the UI catalogue, relative to the stack (ADR-0031)


def stack_options(spec: dict, path: Path, errors: list[str]) -> StackOptions:
    ui = spec.get("ui", False)
    if not isinstance(ui, bool):
        errors.append(f"{path}: ui must be true or false")
        ui = False
    catalogue = spec.get("catalogue")
    if catalogue is not None and (not isinstance(catalogue, str) or not catalogue):
        errors.append(f"{path}: catalogue must be the path of the catalogue manifest, such as catalogue/registry.json")
        catalogue = None
    if catalogue is not None and not ui:
        errors.append(f"{path}: catalogue needs ui: true (the catalogue is a user interface)")
        catalogue = None
    managed: list[Managed] = []
    entries = spec.get("managed") or []
    if not isinstance(entries, list):
        errors.append(f"{path}: managed must be a list")
        entries = []
    for entry in entries:
        if not isinstance(entry, dict) or not isinstance(entry.get("from"), str) or not isinstance(entry.get("to"), str):
            errors.append(f"{path}: managed entries are {{from: <core path>, to: <product path>}}")
            continue
        managed.append(Managed(entry["from"], entry["to"]))
    smoke = spec.get("smoke") or []
    if not isinstance(smoke, list) or not all(isinstance(c, str) and c.strip() for c in smoke):
        errors.append(f"{path}: smoke must be a list of shell commands")
        smoke = []
    return StackOptions(ui, tuple(managed), tuple(smoke), catalogue)


def stack_globs(spec: dict, path: Path, prefix: str, errors: list[str], *, ui_allowed: bool = True) -> dict[str, list[str]]:
    globs: dict[str, list[str]] = {}
    classes = spec.get("file-classes") or {}
    if not isinstance(classes, dict):
        errors.append(f"{path}: file-classes must be a mapping")
        return globs
    for cls, patterns in classes.items():
        if cls not in FILE_CLASSES:
            errors.append(f"{path}: unknown file class {cls!r} (known: {', '.join(FILE_CLASSES)})")
            continue
        if cls == "ui" and not ui_allowed:
            errors.append(f"{path}: file class 'ui' needs ui: true (only a user interface stack declares it)")
            continue
        if not isinstance(patterns, list) or not all(isinstance(p, str) and p for p in patterns):
            errors.append(f"{path}: file-classes.{cls} must be a list of globs")
            continue
        globs[cls] = [f"{prefix}{p}" for p in patterns]
    return globs


def load_profile(source: Path, target: Path | None = None) -> tuple[Profile, list[str]]:
    """Profile of `target` (default: `source`); stack packages come from `source`.

    For `kind: product` the common layer (`stacks/common/`) is always added first and
    must not be listed in `stacks:` (ADR-0022).
    """
    target = source if target is None else target
    errors: list[str] = []
    data = read_yaml(target, PROFILE, errors)
    stacks = data.get("stacks") or []
    if not isinstance(stacks, list) or not all(isinstance(s, str) for s in stacks):
        errors.append(f"{PROFILE}: stacks must be a list of names")
        stacks = []
    product_type = data.get("type")
    kind = data.get("kind")
    layers: list[tuple[str, dict, str]] = []  # (name, stack.yaml, glob prefix)
    if kind == "product":
        spec = load_stack(source, COMMON, errors, common=True)
        if spec is not None:
            layers.append((COMMON, spec, ""))
    for stack in stacks:
        if stack == COMMON:
            errors.append(f"{PROFILE}: {COMMON!r} is always applied to products and is never listed in stacks")
            continue
        spec = load_stack(source, stack, errors)
        if spec is not None:
            layers.append((stack, spec, f"{spec['directory']}/"))
    globs: dict[str, list[str]] = {}
    for name, spec, prefix in layers:
        ui_allowed = spec.get("ui", False) is True
        for cls, patterns in stack_globs(spec, STACKS / name / "stack.yaml", prefix, errors, ui_allowed=ui_allowed).items():
            target_globs = globs.setdefault(cls, [])
            target_globs.extend(p for p in patterns if p not in target_globs)
    if "file-classes" in data:
        if kind == "core":
            # Core's own paths (its catalogue, the stack templates' UI files, design/): spec 061 FR-001.
            for cls, patterns in stack_globs(data, PROFILE, "", errors).items():
                target_globs = globs.setdefault(cls, [])
                target_globs.extend(p for p in patterns if p not in target_globs)
        else:
            errors.append(f"{PROFILE}: file-classes is allowed only for kind: core (products get them from their stacks)")
    profile = Profile(
        stacks=tuple(stacks),
        type=product_type if isinstance(product_type, str) else None,
        globs={cls: tuple(patterns) for cls, patterns in globs.items()},
        kind=kind if isinstance(kind, str) else None,
    )
    return profile, errors
