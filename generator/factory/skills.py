"""Skill sources in `skills/<name>/`, validated against the Agent Skills standard (skills-ref)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import skills_ref

from .scope import known_stacks, parse_scope

SKILLS = Path("skills")
PREFIX = "af-"
IGNORED = {".DS_Store", "__pycache__"}
# Local output of Python tools in a stack template, never copied or distributed (spec 195).
PYTHON_TOOL_OUTPUT = {".venv", ".mypy_cache", ".ruff_cache", ".pytest_cache", ".hypothesis", ".import_linter_cache"}
NOT_DISTRIBUTED = "evals"  # a skill's evals test it in core; products do not get them (F1.6)


@dataclass(frozen=True)
class Skill:
    name: str
    files: dict[str, bytes]  # path relative to the skill directory (POSIX) -> content
    scope: tuple[str, ...] = ("org",)  # `metadata.scope` of SKILL.md (ADR-0026); default: every repository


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
    stacks = known_stacks(root)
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
        metadata = skills_ref.read_properties(directory).metadata or {}
        scope, found = (("org",), []) if "scope" not in metadata else parse_scope(metadata["scope"], stacks, f"{where}/SKILL.md")
        if found:
            errors.extend(found)
            continue
        skills.append(Skill(name=directory.name, files=tree(directory), scope=scope))
    return skills, errors
