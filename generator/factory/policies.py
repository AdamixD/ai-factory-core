"""Policy sources: parse and validate `policies/<domain>/POLICY.md` (ADR-0016, ADR-0020)."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import yaml

from .scope import known_stacks, parse_scope

POLICIES = Path("policies")
FILE_CLASSES = ("source", "contract", "data", "ui")
KEYS = ("domain", "scope", "applies-to", "version")

DOMAIN = re.compile(r"^[a-z][a-z0-9-]*$")
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")
RULE_ID = re.compile(r"^GR-([A-Z]{2,5})-\d{3}$")
SKILL_PREFIX = "skill:"  # `applies-to: [skill:<name>]`: the rules travel with that skill (core ADR-0100)
SKILL_NAME = re.compile(r"^af-[a-z0-9]+(?:-[a-z0-9]+)*$")
SEVERITY = re.compile(r"^\*\*(MUST|SHOULD)\*\*(?: \((scope: [^)]+)\))? – (\S.*)$")


@dataclass(frozen=True)
class Rule:
    id: str
    severity: str
    scope_note: str | None  # the note as written, `scope: <selectors>`
    sentence: str
    example: tuple[str, ...]  # the fenced block, fence lines included
    rationale: str
    scope: tuple[str, ...] = ()  # the note's selectors (scope.py); empty without a note

    @property
    def prefix(self) -> str:
        return self.id.split("-")[1]


@dataclass(frozen=True)
class Policy:
    domain: str
    scope: tuple[str, ...]  # selectors (scope.py); any match selects
    applies_to: tuple[str, ...] | None  # None means `always`; () for a skill-loaded policy
    version: str
    intro: str
    rules: tuple[Rule, ...]
    path: Path
    skill: str | None = None  # the skill that loads the policy (`applies-to: [skill:<name>]`), else None

    @property
    def always(self) -> bool:
        return self.applies_to is None


def split_frontmatter(text: str) -> tuple[str, str] | None:
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---\n", 4)
    if end == -1:
        return None
    return text[4:end], text[end + 5 :]


def parse_rule(where: str, rule_id: str, lines: list[str], errors: list[str], stacks: set[str]) -> Rule | None:
    """Parse the lines after `### <id>`: severity line with an optional scope note, one fenced example, rationale."""
    content = [line for line in lines if line.strip()]
    start = len(errors)
    if not RULE_ID.match(rule_id):
        errors.append(f"{where}: heading {rule_id!r} is not GR-<DOM>-NNN")
    severity = SEVERITY.match(content[0]) if content else None
    if not severity:
        errors.append(f"{where}: {rule_id}: first line must be '**MUST** – …' or '**SHOULD** – …'")
        return None
    note = severity.group(2)
    scope: tuple[str, ...] = ()
    if note is not None:
        scope, found = parse_scope(note[len("scope: ") :], stacks, f"{where}: {rule_id}")
        errors += found
    rest = lines[lines.index(content[0]) + 1 :]
    fence_open = next((i for i, line in enumerate(rest) if line.startswith("```")), None)
    fence_close = (
        next((i for i in range(fence_open + 1, len(rest)) if rest[i].strip() == "```"), None)
        if fence_open is not None
        else None
    )
    if fence_open is None or fence_close is None:
        errors.append(f"{where}: {rule_id}: missing fenced Incorrect / Correct example")
        return None
    example = rest[fence_open : fence_close + 1]
    markers = [i for i, line in enumerate(example) if line.startswith("# Incorrect")]
    correct = [i for i, line in enumerate(example) if line.startswith("# Correct")]
    if len(markers) != 1 or len(correct) != 1 or markers[0] > correct[0]:
        errors.append(f"{where}: {rule_id}: example needs one '# Incorrect' before one '# Correct'")
    before = [line for line in rest[:fence_open] if line.strip()]
    after = [line for line in rest[fence_close + 1 :] if line.strip()]
    if before:
        errors.append(f"{where}: {rule_id}: unexpected text before the example: {before[0]!r}")
    if len(after) != 1 or not after[0].startswith("Rationale: "):
        errors.append(f"{where}: {rule_id}: expected exactly one 'Rationale: …' line after the example")
    if len(errors) > start:
        return None
    return Rule(
        id=rule_id,
        severity=severity.group(1),
        scope_note=note,
        sentence=severity.group(3),
        example=tuple(example),
        rationale=after[0][len("Rationale: ") :],
        scope=scope,
    )


def parse_policy(root: Path, path: Path) -> tuple[Policy | None, list[str]]:
    where = str(path.relative_to(root))
    errors: list[str] = []
    parts = split_frontmatter(path.read_text(encoding="utf-8"))
    if parts is None:
        return None, [f"{where}: missing YAML frontmatter"]
    raw, body = parts
    try:
        meta = yaml.safe_load(raw) or {}
    except yaml.YAMLError as exc:
        return None, [f"{where}: frontmatter is not valid YAML: {exc}"]
    if not isinstance(meta, dict):
        return None, [f"{where}: frontmatter must be a mapping"]

    keys = set(meta)
    for key in KEYS:
        if key not in keys:
            errors.append(f"{where}: frontmatter is missing {key!r}")
    for key in sorted(keys - set(KEYS)):
        errors.append(f"{where}: unknown frontmatter field {key!r}")
    domain = str(meta.get("domain", ""))
    if domain != path.parent.name or not DOMAIN.match(domain):
        errors.append(f"{where}: domain {domain!r} must equal the directory name {path.parent.name!r}")
    stacks = known_stacks(root)
    scope, found = parse_scope(meta.get("scope"), stacks, where)
    errors += found
    if not SEMVER.match(str(meta.get("version", ""))):
        errors.append(f"{where}: version {meta.get('version')!r} is not MAJOR.MINOR.PATCH")
    applies = meta.get("applies-to")
    applies_to: tuple[str, ...] | None = None
    skill: str | None = None
    shape = "applies-to must be 'always', a non-empty list of file classes, or [skill:<name>] alone"
    if applies == "always":
        applies_to = None
    elif isinstance(applies, list) and applies and all(isinstance(c, str) for c in applies):
        skills = [c for c in applies if c.startswith(SKILL_PREFIX)]
        if skills and len(applies) > 1:
            errors.append(f"{where}: {shape}")
        elif skills:
            applies_to, skill = (), skills[0][len(SKILL_PREFIX) :]
            if not SKILL_NAME.match(skill):
                errors.append(f"{where}: applies-to: {skill!r} is not a skill name (af-<name>)")
        else:
            applies_to = tuple(applies)
            for cls in applies_to:
                if cls not in FILE_CLASSES:
                    errors.append(f"{where}: unknown file class {cls!r} (known: {', '.join(FILE_CLASSES)})")
    else:
        errors.append(f"{where}: {shape}")

    lines = body.splitlines()
    title = next((line for line in lines if line.strip()), "")
    if title != f"# Policy: {domain}":
        errors.append(f"{where}: first heading must be '# Policy: {domain}'")
    sections: list[tuple[str, list[str]]] = []
    intro: list[str] = []
    for line in lines[lines.index(title) + 1 if title in lines else 0 :]:
        if line.startswith("### "):
            sections.append((line[4:].strip(), []))
        elif line.startswith("#") and not sections:
            errors.append(f"{where}: unexpected heading {line!r}")
        elif sections:
            if line.startswith("## ") or line.startswith("# Policy"):
                errors.append(f"{where}: unexpected heading {line!r}")
            sections[-1][1].append(line)
        else:
            intro.append(line)
    intro_text = "\n".join(intro).strip()
    if applies_to is None and applies == "always" and not intro_text.startswith("Always on: "):
        errors.append(f"{where}: an 'always' policy must justify it in an intro starting 'Always on: '")
    if not sections:
        errors.append(f"{where}: no rules ('### GR-<DOM>-NNN')")

    rules: list[Rule] = []
    for rule_id, rule_lines in sections:
        rule = parse_rule(where, rule_id, rule_lines, errors, stacks)
        if rule:
            rules.append(rule)
    prefixes = {rule.prefix for rule in rules}
    if len(prefixes) > 1:
        errors.append(f"{where}: rules use several ID prefixes: {', '.join(sorted(prefixes))}")
    if errors:
        return None, errors
    return (
        Policy(
            domain=domain,
            scope=scope,
            applies_to=applies_to,
            version=str(meta["version"]),
            intro=intro_text,
            rules=tuple(rules),
            path=path,
            skill=skill,
        ),
        [],
    )


def load_policies(root: Path) -> tuple[list[Policy], list[str]]:
    """Parse every policy and check IDs and prefixes across policies."""
    policies: list[Policy] = []
    errors: list[str] = []
    base = root / POLICIES
    if not base.is_dir():
        return policies, errors
    for directory in sorted(p for p in base.iterdir() if p.is_dir()):
        path = directory / "POLICY.md"
        if not path.is_file():
            errors.append(f"{path.relative_to(root)}: missing")
            continue
        policy, found = parse_policy(root, path)
        errors.extend(found)
        if policy:
            policies.append(policy)
    seen: dict[str, str] = {}
    owners: dict[str, str] = {}
    for policy in policies:
        for rule in policy.rules:
            if rule.id in seen:
                errors.append(f"{rule.id} is defined in both {seen[rule.id]} and {policy.domain}")
            seen.setdefault(rule.id, policy.domain)
            owner = owners.setdefault(rule.prefix, policy.domain)
            if owner != policy.domain:
                errors.append(f"prefix GR-{rule.prefix} is used by both {owner} and {policy.domain}")
    return policies, sorted(set(errors), key=errors.index)
