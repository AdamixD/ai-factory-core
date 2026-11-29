"""Skill sources in `skills/<name>/`, validated against the Agent Skills standard (skills-ref)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import skills_ref

SKILLS = Path("skills")
PREFIX = "af-"
IGNORED = {".DS_Store", "__pycache__"}


@dataclass(frozen=True)
class Skill:
    name: str
    files: dict[str, bytes]  # path relative to the skill directory (POSIX) -> content


def tree(directory: Path) -> dict[str, bytes]:
    """Every file below a directory, without editor and interpreter litter."""
    return {
        path.relative_to(directory).as_posix(): path.read_bytes()
        for path in sorted(directory.rglob("*"))
        if path.is_file() and not IGNORED.intersection(path.relative_to(directory).parts)
    }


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
