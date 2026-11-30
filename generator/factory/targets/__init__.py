"""Agent targets. A target maps neutral sources to one agent's files (ADR-0016, ADR-0017).

v0 has the Claude target only; GitHub Copilot is added in F2.5 as another module.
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
    from .claude import ClaudeTarget

    return [ClaudeTarget()]
