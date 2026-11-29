"""`factory sync`: generate agent files from neutral sources (F1.5, ADR-0016, ADR-0017, ADR-0020)."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from .policies import load_policies
from .profile import load_profile
from .skills import load_skills
from .targets import targets


@dataclass
class Result:
    errors: list[str] = field(default_factory=list)
    differs: list[str] = field(default_factory=list)
    missing: list[str] = field(default_factory=list)
    orphaned: list[str] = field(default_factory=list)

    @property
    def changes(self) -> list[str]:
        return sorted(self.differs + self.missing + self.orphaned)


def build(root: Path) -> tuple[dict[str, bytes], set[str], list[str]]:
    """Expected output, files currently owned on disk, and validation errors."""
    policies, errors = load_policies(root)
    profile, found = load_profile(root)
    errors += found
    skills, found = load_skills(root)
    errors += found
    expected: dict[str, bytes] = {}
    existing: set[str] = set()
    for target in targets():
        expected.update(target.render(policies, profile, skills))
        existing |= target.existing(root)
    return expected, existing, errors


def compare(root: Path) -> tuple[Result, dict[str, bytes]]:
    expected, existing, errors = build(root)
    result = Result(errors=errors)
    if errors:
        return result, expected
    for rel, content in sorted(expected.items()):
        path = root / rel
        if not path.is_file():
            result.missing.append(rel)
        elif path.read_bytes() != content:
            result.differs.append(rel)
    result.orphaned = sorted(existing - set(expected))
    return result, expected


def sync(root: Path) -> Result:
    """Write the expected output and remove orphans; nothing is written on validation errors."""
    result, expected = compare(root)
    if result.errors:
        return result
    for rel in result.missing + result.differs:
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(expected[rel])
    for rel in result.orphaned:
        path = root / rel
        path.unlink()
        parent = path.parent
        # remove directories left empty below .claude/skills (an orphaned skill), never the roots
        while parent.parent.name == "skills" or root / ".claude/skills" in parent.parents:
            if any(parent.iterdir()):
                break
            parent.rmdir()
            parent = parent.parent
    return result
