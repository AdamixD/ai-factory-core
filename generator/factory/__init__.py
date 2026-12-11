"""`factory sync`: generate agent files from neutral sources (F1.5, ADR-0016, ADR-0017, ADR-0020, ADR-0029).

The profile's `agents:` selects the targets that render (ADR-0087); the files of a target it
does not select are orphans. Besides the targets' files, sync owns these tool-neutral outputs:
`.factory/file-classes.json` (the profile's resolved globs per file class, read by
`af-code-review` to select review axes, because products do not contain `stacks/`, ADR-0030),
the policies index of a product (`.factory/policies.md` and the policies' artefacts, ADR-0058,
`index.py`) and two of ADR-0047:
`.factory/capabilities.json` (what the selected stacks provide, read by CI `Roadmap` and
the router, because products do not contain `stacks/`) and the migration of the profile
(a top-level `ui:` line is removed). In core it also checks that no stack package names
another one.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from . import copies, index
from .agents import Agent, load_agents
from .policies import FILE_CLASSES, Policy, load_policies
from .profile import COMMON, MANAGED_COPIES, PROFILE, STACKS, Profile, load_profile
from .skills import IGNORED, PYTHON_TOOL_OUTPUT, Skill, load_skills
from .targets import skill_policy_path, targets

CAPABILITIES_JSON = ".factory/capabilities.json"
FILE_CLASSES_JSON = ".factory/file-classes.json"
SKILL_DIRS = (".claude/skills", ".github/skills")  # below them, sync removes directories an orphaned skill leaves empty
SKIPPED = IGNORED | PYTHON_TOOL_OUTPUT | {"node_modules", "dist", "test-results", "playwright-report"}  # build output, never distributed
LEGACY_UI = re.compile(r"^ui:.*(?:\n|$)", re.MULTILINE)  # the profile's old `ui:` (ADR-0047 rule 1); nested keys stay


@dataclass
class Result:
    errors: list[str] = field(default_factory=list)
    differs: list[str] = field(default_factory=list)
    missing: list[str] = field(default_factory=list)
    orphaned: list[str] = field(default_factory=list)
    sources: dict[str, str] = field(default_factory=dict)  # managed copy -> its managed source (ADR-0098)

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


def skill_policy_errors(policies: list[Policy], skills: list[Skill]) -> list[str]:
    """A skill-loaded policy names an existing skill and does not overwrite one of its files (core ADR-0100)."""
    by_name = {skill.name: skill for skill in skills}
    errors: list[str] = []
    for policy in policies:
        if policy.skill is None:
            continue
        where = f"policies/{policy.path.parent.name}/POLICY.md"
        skill = by_name.get(policy.skill)
        if skill is None:
            errors.append(f"{where}: applies-to names skill {policy.skill!r}, which is not in skills/")
        elif skill_policy_path(policy) in skill.files:
            errors.append(f"skills/{skill.name}/{skill_policy_path(policy)} is generated from {where}; remove it from the skill")
    return errors


def render_capabilities(profile: Profile) -> str:
    """What each selected stack provides and the union (ADR-0047 rule 2)."""
    data = {"schema": 1, "provides": list(profile.capabilities), "stacks": {name: list(caps) for name, caps in profile.provides.items()}}
    return json.dumps(data, indent=2) + "\n"


def render_file_classes(profile: Profile) -> str:
    """Every known class, with the profile's globs (empty when no selected layer declares it)."""
    classes = {cls: list(profile.globs.get(cls, ())) for cls in sorted(FILE_CLASSES)}
    return json.dumps({"schema": 1, "classes": classes}, indent=2, sort_keys=True) + "\n"


def migrated_profile(target: Path) -> bytes | None:
    """The profile without its top-level `ui:` line, or None when it has none (ADR-0047 rule 1)."""
    path = target / PROFILE
    if not path.is_file():
        return None
    text = path.read_text(encoding="utf-8")
    migrated = LEGACY_UI.sub("", text)
    return None if migrated == text else migrated.encode("utf-8")


def package_names(root: Path) -> list[str]:
    return sorted(p.name for p in (root / STACKS).iterdir() if (p / "stack.yaml").is_file() and p.name != COMMON) if (root / STACKS).is_dir() else []


def foreign_names(root: Path) -> list[str]:
    """Files under `stacks/<a>/` (the common layer included) that name another stack package (ADR-0047 rule 2)."""
    names = package_names(root)
    if not names:
        return []
    pattern = re.compile(r"\b(" + "|".join(re.escape(n) for n in names) + r")\b", re.IGNORECASE)
    errors: list[str] = []
    for layer in sorted(p for p in (root / STACKS).iterdir() if (p / "stack.yaml").is_file()):
        for path in sorted(layer.rglob("*")):
            rel = path.relative_to(layer)
            if not path.is_file() or SKIPPED.intersection(rel.parts):
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue  # binary
            found = sorted({m.group(1).lower() for m in pattern.finditer(text)} - {layer.name})
            for name in found:
                errors.append(f"{path.relative_to(root).as_posix()}: names stack package {name!r}; packages meet only at shared canons and common glue (ADR-0047)")
    return errors


def build(root: Path, target: Path | None = None) -> tuple[dict[str, bytes], set[str], list[str]]:
    """Expected output, files currently owned on disk in `target`, and validation errors.

    Sources (policies, skills, stacks) come from `root`; the profile and the output
    belong to `target`, which defaults to `root` (a product created by init, F1.6).
    """
    expected, existing, errors, _ = build_with_sources(root, target)
    return expected, existing, errors


def build_with_sources(root: Path, target: Path | None = None) -> tuple[dict[str, bytes], set[str], list[str], dict[str, str]]:
    """`build` and the managed source of each of core's managed copies (ADR-0098)."""
    target = root if target is None else target
    policies, errors = load_policies(root)
    profile, found = load_profile(root, target)
    errors += found
    skills, found = load_skills(root)
    errors += found
    agents, found = load_agents(root, skills)
    errors += found
    errors += unselected_skills(agents, skills, profile)
    errors += skill_policy_errors(policies, skills)
    if target.resolve() == root.resolve():
        errors += foreign_names(root)  # core checks its own stack packages
    expected: dict[str, bytes] = {
        CAPABILITIES_JSON: render_capabilities(profile).encode(),
        FILE_CLASSES_JSON: render_file_classes(profile).encode(),
    }
    migrated = migrated_profile(target)
    if migrated is not None:
        expected[PROFILE.as_posix()] = migrated
    existing: set[str] = set()
    applicable = profile.policies(policies)  # per-rule scope, shared by all targets (ADR-0058)
    rendered, found = index.render(root, applicable, profile)  # products only (ADR-0058)
    expected.update(rendered)
    errors += found
    existing |= index.existing(target)
    for tool in targets():
        if tool.name in profile.agents:
            expected.update(tool.render(applicable, profile, skills, agents))
        existing |= tool.existing(target)  # a target not selected leaves only orphans
    # Core's copies of managed files (ADR-0098): expected like any output, never in `existing`, so a
    # path removed from `managed-copies:` leaves its file.
    copied, sources, found = copies.render(root, profile)
    errors += found
    for rel in sorted(set(copied) & set(expected)):
        errors.append(f"{PROFILE}: {MANAGED_COPIES}: {rel} is already a generated file of factory sync")
    expected.update(copied)
    return expected, existing, errors, sources


def compare(root: Path, target: Path | None = None) -> tuple[Result, dict[str, bytes]]:
    target = root if target is None else target
    expected, existing, errors, sources = build_with_sources(root, target)
    result = Result(errors=errors, sources=sources)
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
        # remove directories left empty below a skills directory (an orphaned skill) or
        # .factory/policies (an orphaned artefact), never the skills directory or .factory
        while parent.parent.name == "skills" or any(root / d in parent.parents for d in SKILL_DIRS) or root / index.ARTEFACTS in (parent, *parent.parents):
            if any(parent.iterdir()):
                break
            parent.rmdir()
            parent = parent.parent
    return result
