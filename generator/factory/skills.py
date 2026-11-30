"""Skill sources in `skills/<name>/`, validated against the Agent Skills standard (skills-ref)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import skills_ref

SKILLS = Path("skills")
PREFIX = "af-"
IGNORED = {".DS_Store", "__pycache__"}
NOT_DISTRIBUTED = "evals"  # a skill's evals test it in core; products do not get them (F1.6)


@dataclass(frozen=True)
class Skill:
    name: str
    files: dict[str, bytes]  # path relative to the skill directory (POSIX) -> content


def tree(directory: Path) -> dict[str, bytes]:
    """Every distributed file below a skill directory: no editor or interpreter litter, no `evals/`."""
    files: dict[str, bytes] = {}
    for path in sorted(directory.rglob("*")):
        parts = path.relative_to(directory).parts
        if path.is_file() and not IGNORED.intersection(parts) and parts[0] != NOT_DISTRIBUTED:
            files[path.relative_to(directory).as_posix()] = path.read_bytes()
    return files


def load_skills(root: Path) -> tuple[list[Skill], list[str]]:
    skills: list[Skill] = []
    errors: list[str] = []
    base = root / SKILLS
    if not base.is_dir():
        return skills, errors
    for directory in sorted(p for p in base.iterdir() if p.is_dir() and p.name not in IGNORED):
        where = directory.relative_to(root)
        if not directory.name.startswith(PREFIX):
            errors.append(f"{where}: skill names start with {PREFIX!r}")
            continue
        problems = skills_ref.validate(directory)
        if problems:
            errors.extend(f"{where}: {problem}" for problem in problems)
            continue
        skills.append(Skill(name=directory.name, files=tree(directory)))
    return skills, errors
