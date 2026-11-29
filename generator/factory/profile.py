"""Repository profile (`.factory/factory.yaml`) and stack packages (`stacks/<stack>/stack.yaml`)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

from .policies import FILE_CLASSES, Policy

PROFILE = Path(".factory/factory.yaml")
STACKS = Path("stacks")


@dataclass(frozen=True)
class Profile:
    stacks: tuple[str, ...]
    type: str | None
    globs: dict[str, tuple[str, ...]]  # file class -> globs of all selected stacks, in profile order

    def selects(self, policy: Policy) -> bool:
        if policy.scope == "org":
            return True
        kind, _, name = policy.scope.partition(":")
        if kind == "stack":
            return name in self.stacks
        return kind == "type" and name == self.type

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


def load_profile(root: Path) -> tuple[Profile, list[str]]:
    errors: list[str] = []
    data = read_yaml(root, PROFILE, errors)
    stacks = data.get("stacks") or []
    if not isinstance(stacks, list) or not all(isinstance(s, str) for s in stacks):
        errors.append(f"{PROFILE}: stacks must be a list of names")
        stacks = []
    kind = data.get("type")
    globs: dict[str, list[str]] = {}
    for stack in stacks:
        path = STACKS / stack / "stack.yaml"
        if not (root / path).is_file():
            errors.append(f"{PROFILE}: unknown stack {stack!r} ({path} is missing)")
            continue
        spec = read_yaml(root, path, errors)
        if spec.get("schema") != 1:
            errors.append(f"{path}: schema must be 1")
        classes = spec.get("file-classes") or {}
        if not isinstance(classes, dict):
            errors.append(f"{path}: file-classes must be a mapping")
            continue
        for cls, patterns in classes.items():
            if cls not in FILE_CLASSES:
                errors.append(f"{path}: unknown file class {cls!r} (known: {', '.join(FILE_CLASSES)})")
                continue
            if not isinstance(patterns, list) or not all(isinstance(p, str) and p for p in patterns):
                errors.append(f"{path}: file-classes.{cls} must be a list of globs")
                continue
            target = globs.setdefault(cls, [])
            target.extend(p for p in patterns if p not in target)
    profile = Profile(
        stacks=tuple(stacks),
        type=kind if isinstance(kind, str) else None,
        globs={cls: tuple(patterns) for cls, patterns in globs.items()},
    )
    return profile, errors
