"""`factory sync`: generate agent files from neutral sources (F1.5, ADR-0016, ADR-0017, ADR-0020, ADR-0029)."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from .agents import Agent, load_agents
from .policies import load_policies
from .profile import Profile, load_profile
from .skills import Skill, load_skills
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


def unselected_skills(agents: list[Agent], skills: list[Skill], profile: Profile) -> list[str]:
    """A selected agent may preload only skills the same repository gets (ADR-0029)."""
    selected = {skill.name for skill in skills if profile.selects(skill.scope)}
    errors: list[str] = []
    for agent in agents:
        if not profile.selects(agent.scope):
            continue
        for name in agent.skills:
            if name not in selected:
                errors.append(f"agents/{agent.name}.md: skill {name!r} is not selected for this repository (check the skill's metadata.scope)")
    return errors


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
    agents, found = load_agents(root, skills)
    errors += found
    errors += unselected_skills(agents, skills, profile)
    expected: dict[str, bytes] = {}
    existing: set[str] = set()
    for tool in targets():
        expected.update(tool.render(policies, profile, skills, agents))
        existing |= tool.existing(target)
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
