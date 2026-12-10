"""Claude Code target (ADR-0017).

- `.claude/rules/af-<domain>.md`: `paths` as a YAML list for path-scoped policies, no
  frontmatter for `always` policies; rule sentence and example only, no rationale and no
  scope note. `render` receives only the policies and rules that apply (`Profile.policies`,
  ADR-0058).
- `.claude/skills/af-<name>/`: byte copies of `skills/<name>/` for skills the profile selects
  (`metadata.scope`, ADR-0026).
- `.claude/agents/af-<name>.md`: byte copies of `agents/af-<name>.md` for agents the profile
  selects (`metadata.scope`, ADR-0029).
- `CLAUDE.md`: exactly `@AGENTS.md`.
Nothing else is written or removed (Spec Kit's `speckit-*` files stay untouched). The
tool-neutral `.factory/file-classes.json` is written by the shared step (`factory.build`).
"""

from __future__ import annotations

import json
from pathlib import Path

from ..agents import Agent
from ..policies import Policy
from ..profile import Profile
from ..skills import IGNORED, PREFIX, Skill

RULES = ".claude/rules"
SKILLS = ".claude/skills"
AGENTS = ".claude/agents"
CLAUDE_MD = "CLAUDE.md"


def render_rules(policy: Policy, paths: tuple[str, ...] | None) -> str:
    lines: list[str] = []
    if paths is not None:
        lines += ["---", "paths:", *(f"  - {json.dumps(glob)}" for glob in paths), "---"]
    return "\n".join(lines) + ("\n" if lines else "") + rules_body(policy)


def rules_body(policy: Policy) -> str:
    """The title, the rule sentences and their examples: the body both targets write (ADR-0087)."""
    lines: list[str] = []
    title = policy.domain.replace("-", " ").capitalize()
    source = policy.path.parent.name
    lines += [f"# {title} (generated from policies/{source}/POLICY.md – do not edit)", ""]
    for rule in policy.rules:
        lines += [f"- {rule.id} {rule.severity}: {rule.sentence}", ""]
        lines += [f"  {line}" if line else "" for line in rule.example]
        lines.append("")
    return "\n".join(lines).rstrip("\n") + "\n"


class ClaudeTarget:
    name = "claude"

    def render(self, policies: list[Policy], profile: Profile, skills: list[Skill], agents: list[Agent]) -> dict[str, bytes]:
        out: dict[str, bytes] = {CLAUDE_MD: b"@AGENTS.md\n"}
        for policy in policies:
            paths = profile.paths(policy)
            if paths is not None and not paths:
                continue  # no selected stack has files of these classes
            out[f"{RULES}/{PREFIX}{policy.domain}.md"] = render_rules(policy, paths).encode()
        for skill in skills:
            if not profile.selects(skill.scope):
                continue
            for rel, content in skill.files.items():
                out[f"{SKILLS}/{skill.name}/{rel}"] = content
        for agent in agents:
            if profile.selects(agent.scope):
                out[f"{AGENTS}/{agent.name}.md"] = agent.content
        return out

    def existing(self, root: Path) -> set[str]:
        found: set[str] = set()
        if (root / CLAUDE_MD).is_file():
            found.add(CLAUDE_MD)
        rules = root / RULES
        if rules.is_dir():
            found |= {f"{RULES}/{p.name}" for p in rules.glob(f"{PREFIX}*") if p.is_file()}
        agents = root / AGENTS
        if agents.is_dir():
            found |= {f"{AGENTS}/{p.name}" for p in agents.glob(f"{PREFIX}*") if p.is_file() and p.name not in IGNORED}
        skills = root / SKILLS
        if skills.is_dir():
            for directory in skills.glob(f"{PREFIX}*"):
                for path in directory.rglob("*"):
                    rel = path.relative_to(root)
                    if path.is_file() and not IGNORED.intersection(rel.parts):
                        found.add(rel.as_posix())
        return found
