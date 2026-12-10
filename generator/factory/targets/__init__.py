"""Agent targets. A target maps neutral sources to one agent tool's files (ADR-0016, ADR-0017, ADR-0087).

Two targets: Claude Code (`claude.py`) and GitHub Copilot (`copilot.py`). The profile's
`agents:` selects which ones render; every target reports its files on disk, so the files of
a target the profile does not select are orphans (removed by sync, reported by `--check`).
"""

from __future__ import annotations

from pathlib import Path
from typing import Protocol

from ..agents import Agent
from ..policies import Policy
from ..profile import Profile
from ..skills import Skill


class Target(Protocol):
    name: str

    def render(self, policies: list[Policy], profile: Profile, skills: list[Skill], agents: list[Agent]) -> dict[str, bytes]:
        """Expected content of every file the target owns, keyed by POSIX path from the root."""
        ...

    def existing(self, root: Path) -> set[str]:
        """Files on disk that the target owns (to find differences and orphans)."""
        ...


def rules_body(policy: Policy) -> str:
    """The title, the rule sentences and their examples: the body every target writes (ADR-0087)."""
    lines: list[str] = []
    title = policy.domain.replace("-", " ").capitalize()
    source = policy.path.parent.name
    lines += [f"# {title} (generated from policies/{source}/POLICY.md – do not edit)", ""]
    for rule in policy.rules:
        lines += [f"- {rule.id} {rule.severity}: {rule.sentence}", ""]
        lines += [f"  {line}" if line else "" for line in rule.example]
        lines.append("")
    return "\n".join(lines).rstrip("\n") + "\n"


def skill_policy_path(policy: Policy) -> str:
    """Where a skill-loaded policy's rules go, relative to the skill directory (core ADR-0100)."""
    return f"references/policy-{policy.domain}.md"


def skill_policy_files(policies: list[Policy], profile: Profile, skills: list[Skill], skills_dir: str) -> dict[str, bytes]:
    """The rules of each skill-loaded policy in a target's copy of its skill, when the profile selects the skill.

    Such a policy gets no rules or instructions file (`Profile.paths` gives it no globs); its rules
    travel with the skill that loads it, in the body every rules file has (`rules_body`).
    """
    selected = {skill.name for skill in skills if profile.selects(skill.scope)}
    return {
        f"{skills_dir}/{policy.skill}/{skill_policy_path(policy)}": rules_body(policy).encode()
        for policy in policies
        if policy.skill is not None and policy.skill in selected
    }


def targets() -> list[Target]:
    """Every target, in the order of `profile.AGENT_TOOLS`."""
    from .claude import ClaudeTarget
    from .copilot import CopilotTarget

    return [ClaudeTarget(), CopilotTarget()]
