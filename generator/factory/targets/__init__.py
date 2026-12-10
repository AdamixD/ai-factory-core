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


def targets() -> list[Target]:
    """Every target, in the order of `profile.AGENT_TOOLS`."""
    from .claude import ClaudeTarget
    from .copilot import CopilotTarget

    return [ClaudeTarget(), CopilotTarget()]
