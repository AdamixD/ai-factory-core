"""Agent sources in `agents/af-<name>.md`, one tool-neutral file per agent (ADR-0008, ADR-0029).

The frontmatter is a closed set readable by Claude Code and GitHub Copilot: `name`,
`description`, `tools` (Claude tool names that Copilot accepts as aliases), `skills`
and `metadata` (`metadata.scope` selects repositories, ADR-0026). The body is the
agent's prompt. Claude Code skips a broken agent file silently, so every rule is
checked here.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import yaml

from .scope import known_stacks, parse_scope
from .skills import IGNORED, PREFIX, Skill

AGENTS = Path("agents")
FIELDS = ("name", "description", "tools", "skills", "metadata")
TOOLS = ("Read", "Edit", "Write", "Grep", "Glob", "Bash", "WebFetch", "WebSearch", "TodoWrite", "Agent")  # Agent: delegation (ADR-0091)
MAX_SKILLS = 32
MAX_BODY = 30_000  # GitHub Copilot's prompt limit
NAME = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
FENCE = "---"


@dataclass(frozen=True)
class Agent:
    name: str
    content: bytes  # the source, copied byte for byte
    scope: tuple[str, ...] = ("org",)
    skills: tuple[str, ...] = ()
    description: str = ""
    tools: tuple[str, ...] | None = None  # None: the field is absent (every tool)
    body: str = ""  # the prompt after the frontmatter, as in the source


def split(text: str) -> tuple[str, str] | None:
    """Frontmatter and body, or None when the file does not open with a closed `---` block."""
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].rstrip("\r\n") != FENCE:
        return None
    for i, line in enumerate(lines[1:], start=1):
        if line.rstrip("\r\n") == FENCE:
            return "".join(lines[1:i]), "".join(lines[i + 1 :])
    return None


def check_tools(value: object, where: str) -> list[str]:
    usage = f"{where}: tools must be a comma-separated string of {', '.join(TOOLS)}"
    if not isinstance(value, str):
        return [usage]
    names = [part.strip() for part in value.split(",")]
    if not all(names):
        return [usage]
    errors: list[str] = []
    for i, tool in enumerate(names):
        if tool not in TOOLS:
            errors.append(f"{where}: tool {tool!r} is not allowed (allowed: {', '.join(TOOLS)})")
        elif tool in names[:i]:
            errors.append(f"{where}: tool {tool!r} is listed twice")
    return errors


def check_skills(value: object, known: set[str], where: str) -> tuple[tuple[str, ...], list[str]]:
    if not isinstance(value, list) or not value or not all(isinstance(s, str) for s in value):
        return (), [f"{where}: skills must be a list of skill names"]
    if len(value) > MAX_SKILLS:
        return (), [f"{where}: skills lists at most {MAX_SKILLS} skills"]
    errors: list[str] = []
    for i, name in enumerate(value):
        if name in value[:i]:
            errors.append(f"{where}: skill {name!r} is listed twice")
        elif name not in known:
            errors.append(f"{where}: skill {name!r} is not a skill in skills/")
    return tuple(value), errors


def load_agent(root: Path, path: Path, skills: set[str], stacks: set[str]) -> tuple[Agent | None, list[str]]:
    where = path.relative_to(root).as_posix()
    content = path.read_bytes()
    parts = split(content.decode("utf-8"))
    if parts is None:
        return None, [f"{where}: must start with YAML frontmatter between '{FENCE}' lines"]
    head, body = parts
    try:
        data = yaml.safe_load(head)
    except yaml.YAMLError as exc:
        return None, [f"{where}: frontmatter is not valid YAML: {exc}"]
    if not isinstance(data, dict):
        return None, [f"{where}: frontmatter must be a mapping"]

    errors = [f"{where}: field {key!r} is not allowed (allowed: {', '.join(FIELDS)})" for key in data if key not in FIELDS]
    name = data.get("name")
    stem = path.name.removesuffix(".md")
    if name is None:
        errors.append(f"{where}: name is required")
    elif not isinstance(name, str) or not NAME.match(name):
        errors.append(f"{where}: name must be lowercase letters, digits and single hyphens")
    elif name != stem:
        errors.append(f"{where}: name {name!r} must equal the file name {stem!r}")
    description = data.get("description")
    if not isinstance(description, str) or not description.strip():
        errors.append(f"{where}: description must be a non-empty string")
    if not body.strip():
        errors.append(f"{where}: the body (the prompt) must not be empty")
    elif len(body) > MAX_BODY:
        errors.append(f"{where}: the body has {len(body)} characters; at most {MAX_BODY} characters")
    tools: tuple[str, ...] | None = None
    if "tools" in data:
        found = check_tools(data["tools"], where)
        errors += found
        if not found:
            tools = tuple(part.strip() for part in data["tools"].split(","))
    selected: tuple[str, ...] = ()
    if "skills" in data:
        selected, found = check_skills(data["skills"], skills, where)
        errors += found
    scope: tuple[str, ...] = ("org",)
    metadata = data.get("metadata", {})
    if not isinstance(metadata, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in metadata.items()):
        errors.append(f"{where}: metadata must be a mapping of strings to strings")
    elif "scope" in metadata:
        scope, found = parse_scope(metadata["scope"], stacks, where)
        errors += found
    if errors:
        return None, errors
    return Agent(name=stem, content=content, scope=scope, skills=selected, description=description, tools=tools, body=body), []


def load_agents(root: Path, skills: list[Skill]) -> tuple[list[Agent], list[str]]:
    agents: list[Agent] = []
    errors: list[str] = []
    base = root / AGENTS
    if not base.is_dir():
        return agents, errors
    known = {skill.name for skill in skills}
    stacks = known_stacks(root)
    for path in sorted(p for p in base.iterdir() if p.name not in IGNORED):
        if not (path.is_file() and path.name.startswith(PREFIX) and path.suffix == ".md"):
            where = path.relative_to(root).as_posix()
            errors.append(f"{where}: agent sources are files af-<name>.md; names must start with {PREFIX!r}")
            continue
        agent, found = load_agent(root, path, known, stacks)
        errors += found
        if agent is not None:
            agents.append(agent)
    return agents, errors
