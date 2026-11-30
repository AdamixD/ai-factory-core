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


def build(root: Path, target: Path | None = None) -> tuple[dict[str, bytes], set[str], list[str]]:
    """Expected output, files currently owned on disk in `target`, and validation errors.

    Sources (policies, skills, stacks) come from `root`; the profile and the output
    belong to `target`, which defaults to `root` (a product created by init, F1.6).
    """
    target = root if target is None else target
    policies, errors = load_policies(root)
    profile, found = load_profile(root, target)
    errors += found
    skills, found = load_skills(root)
    errors += found
    expected: dict[str, bytes] = {}
    existing: set[str] = set()
    for agent in targets():
        expected.update(agent.render(policies, profile, skills))
        existing |= agent.existing(target)
    return expected, existing, errors


def compare(root: Path, target: Path | None = None) -> tuple[Result, dict[str, bytes]]:
    target = root if target is None else target
    expected, existing, errors = build(root, target)
    result = Result(errors=errors)
    if errors:
        return result, expected
    for rel, content in sorted(expected.items()):
        path = target / rel
        if not path.is_file():
            result.missing.append(rel)
        elif path.read_bytes() != content:
            result.differs.append(rel)
    result.orphaned = sorted(existing - set(expected))
    return result, expected


def sync(root: Path, target: Path | None = None) -> Result:
    """Write the expected output and remove orphans; nothing is written on validation errors."""
    source, root = root, (root if target is None else target)
    result, expected = compare(source, root)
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
