"""GitHub Copilot target for the VS Code Copilot harness (ADR-0086, ADR-0087, ADR-0091, ADR-0103).

- `.github/instructions/af-<domain>.instructions.md`, only when the profile's `agents` does not list
  `claude` (ADR-0103: the Copilot harness reads `.claude/rules`, so beside a Claude target every rule
  would reach a Copilot session twice; the files are orphans then): `applyTo` with the domain's resolved
  globs as one comma-separated string, `"**"` for an `always` policy; the body is the one of
  `.claude/rules/af-<domain>.md`. A path-scoped domain without globs gets no file, as in Claude.
- `.github/skills/af-<name>/`: byte copies of `skills/<name>/` for skills the profile selects
  (`metadata.scope`, ADR-0026), the same set as `.claude/skills/af-*`, with the same
  `references/policy-<domain>.md` of each policy the skill loads (core ADR-0100).
- `.github/agents/af-<name>.agent.md`: one per agent the profile selects; the frontmatter is
  rendered for Copilot (`name`, `description`, `tools` mapped to Copilot's tool names,
  `skills`, `include-custom-instructions: true`; no `metadata`, no `model`), the body is the
  source's, byte for byte. `Agent` maps to `agent`, the delegation tool (ADR-0091).
- `.github/hooks/af-session.json` (`sessionStart`: the brief state, offline, ADR-0090) and
  `.github/hooks/af-guard.json` (`preToolUse`: the agent guard, ADR-0088); a POSIX-shell and a
  PowerShell command each. They run only where the organisation allows repository hooks (ADR-0105).
No Local-only field (`handoffs`, `agents`, `argument-hint`), no prompt files, no prompt hooks and no
`.github/copilot-instructions.md` (ADR-0086, ADR-0087). Nothing else is written or removed
(Spec Kit's `.github/skills/speckit-*` and `.github/hooks/speckit.json` stay untouched).
"""

from __future__ import annotations

import json
from pathlib import Path

from ..agents import Agent
from ..policies import Policy
from ..profile import Profile
from ..skills import IGNORED, PREFIX, Skill
from . import rules_body, skill_policy_files

INSTRUCTIONS = ".github/instructions"
INSTRUCTIONS_SUFFIX = ".instructions.md"
SKILLS = ".github/skills"
AGENTS = ".github/agents"
AGENT_SUFFIX = ".agent.md"
HOOKS = ".github/hooks"
CLAUDE = "claude"  # the agent tool whose `.claude/rules` the Copilot harness also reads (ADR-0103)


def hook_file(event: str, script: str, timeout: int) -> bytes:
    """A Copilot hook file running one script of the repository (spec 464 contracts/hook-files.md)."""
    entry = {"type": "command", "bash": f"python3 {script}", "powershell": f"python {script}", "cwd": ".",
             "timeoutSec": timeout}
    return (json.dumps({"version": 1, "hooks": {event: [entry]}}, indent=2) + "\n").encode()


HOOK_FILES = {
    f"{HOOKS}/af-session.json": hook_file("sessionStart", "scripts/factory_status.py --brief --format copilot --offline", 30),
    f"{HOOKS}/af-guard.json": hook_file("preToolUse", "scripts/hooks/agent_guard.py --format copilot", 10),
}
EVERYWHERE = "**"  # applyTo of an `always` policy
# Each tool name of an agent source (agents.TOOLS, Claude's names) -> Copilot's tool name
# (the tool aliases of Copilot custom agents); several names may map to one.
TOOL_NAMES = {
    "Read": "read",
    "Edit": "edit",
    "Write": "edit",
    "Grep": "search",
    "Glob": "search",
    "Bash": "execute",
    "WebFetch": "web",
    "WebSearch": "web",
    "TodoWrite": "todo",
    "Agent": "agent",  # the delegation tool (ADR-0091)
}


def render_instructions(policy: Policy, paths: tuple[str, ...] | None) -> str:
    apply_to = EVERYWHERE if paths is None else ",".join(paths)
    return f"---\napplyTo: {json.dumps(apply_to)}\n---\n" + rules_body(policy)


def copilot_tools(tools: tuple[str, ...]) -> list[str]:
    """Copilot's tool names for an agent's tools, without duplicates, in source order."""
    names: list[str] = []
    for tool in tools:
        name = TOOL_NAMES[tool]
        if name not in names:
            names.append(name)
    return names


def render_agent(agent: Agent) -> bytes:
    lines = ["---", f"name: {agent.name}", f"description: {json.dumps(agent.description, ensure_ascii=False)}"]
    if agent.tools is not None:
        lines.append(f"tools: [{', '.join(copilot_tools(agent.tools))}]")
    if agent.skills:
        lines.append(f"skills: [{', '.join(agent.skills)}]")
    lines += ["include-custom-instructions: true", "---"]  # a subagent sees AGENTS.md (ADR-0091)
    return ("\n".join(lines) + "\n" + agent.body).encode("utf-8")


class CopilotTarget:
    name = "copilot"

    def render(self, policies: list[Policy], profile: Profile, skills: list[Skill], agents: list[Agent]) -> dict[str, bytes]:
        out: dict[str, bytes] = dict(HOOK_FILES)
        for policy in policies if CLAUDE not in profile.agents else ():
            paths = profile.paths(policy)
            if paths is not None and not paths:
                continue  # no selected stack has files of these classes
            out[f"{INSTRUCTIONS}/{PREFIX}{policy.domain}{INSTRUCTIONS_SUFFIX}"] = render_instructions(policy, paths).encode()
        for skill in skills:
            if not profile.selects(skill.scope):
                continue
            for rel, content in skill.files.items():
                out[f"{SKILLS}/{skill.name}/{rel}"] = content
        out.update(skill_policy_files(policies, profile, skills, SKILLS))
        for agent in agents:
            if profile.selects(agent.scope):
                out[f"{AGENTS}/{agent.name}{AGENT_SUFFIX}"] = render_agent(agent)
        return out

    def existing(self, root: Path) -> set[str]:
        found: set[str] = set()
        for directory in (INSTRUCTIONS, AGENTS, HOOKS):
            base = root / directory
            if base.is_dir():
                found |= {f"{directory}/{p.name}" for p in base.glob(f"{PREFIX}*") if p.is_file() and p.name not in IGNORED}
        skills = root / SKILLS
        if skills.is_dir():
            for directory in skills.glob(f"{PREFIX}*"):
                for path in directory.rglob("*"):
                    rel = path.relative_to(root)
                    if path.is_file() and not IGNORED.intersection(rel.parts):
                        found.add(rel.as_posix())
        return found
