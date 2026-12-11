"""Repository profile (`.factory/factory.yaml`) and stack packages (`stacks/<stack>/stack.yaml`).

A stack declares `directory:`; its file-class globs are relative to it. The common
layer `stacks/common/` has no directory and applies to every `kind: product` profile.
A stack declares its capabilities in `provides:` (ADR-0047): `ui` (needed by file class
`ui` and a catalogue) or `api` (directory `api`, at most one per product). The shape of
a product follows from its stacks; the profile has no `ui` (ADR-0047 rule 1). A
`kind: core` profile may declare its own `file-classes:` (globs from the repository
root, spec 061 FR-001).

The external tracker (FR-49, ADR-0078, ADR-0079, spec 416): `external-tracker: none | jira`
(absent = `none`) and, only with `jira`, the block `jira:` with `site`, `project` and `label`.
They are validated here, wherever the generator loads the profile; nothing here calls Jira.

The agent tools (FR-63, ADR-0087): `agents:` lists the targets `factory sync` renders and the
Spec Kit integrations installed, from `claude` and `copilot`; a missing key means both.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field, replace
from pathlib import Path

import yaml

from .policies import FILE_CLASSES, Policy
from .scope import CAPABILITIES, matches  # CAPABILITIES: what a stack package gives a product (ADR-0047 rule 2)

PROFILE = Path(".factory/factory.yaml")
STACKS = Path("stacks")
COMMON = "common"
DIRECTORY = re.compile(r"[a-z][a-z0-9-]*")
SHA256 = re.compile(r"[0-9a-f]{64}")
API = "api"  # a backend: directory `api`, one per product (ADR-0047 rule 5)

AGENT_TOOLS = ("claude", "copilot")  # values of `agents:`, in install order; absent = all (ADR-0087)
MANAGED_COPIES = "managed-copies"  # core only: managed files core installs into itself (ADR-0098)
TRACKERS = ("none", "jira")  # external-tracker values; absent = none (ADR-0078)
JIRA_KEYS = ("site", "project", "label")
LABEL_MAX = 255  # Jira's limit for a label
LABEL = re.compile(r"af-[a-z0-9]+(?:-[a-z0-9]+)*")
JIRA_SITE = re.compile(r"https://[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.atlassian\.net")  # Jira Cloud only
JIRA_PROJECT = re.compile(r"[A-Z][A-Z0-9_]{1,9}")  # Jira Cloud's project key rule


@dataclass(frozen=True)
class Jira:
    """The `jira:` block of a profile with `external-tracker: jira` (ADR-0078)."""

    site: str  # https://<name>.atlassian.net
    project: str  # project key
    label: str  # the repository's exact Jira label (ADR-0079)


@dataclass(frozen=True)
class Profile:
    stacks: tuple[str, ...]
    type: str | None
    globs: dict[str, tuple[str, ...]]  # file class -> globs of all selected stacks, in profile order
    kind: str | None = None  # core | product
    provides: dict[str, tuple[str, ...]] = field(default_factory=dict)  # stack -> capabilities, profile order
    tracker: str = "none"  # external-tracker: none | jira (ADR-0078)
    jira: Jira | None = None  # set only for a valid jira: block with tracker jira
    agents: tuple[str, ...] = AGENT_TOOLS  # agent tools the repository is worked with (ADR-0087)
    managed_copies: tuple[str, ...] = ()  # core only: product paths of common managed files core installs into itself (ADR-0098)

    @property
    def capabilities(self) -> tuple[str, ...]:
        """What the selected stacks provide together, in the order of CAPABILITIES."""
        given = {cap for caps in self.provides.values() for cap in caps}
        return tuple(cap for cap in CAPABILITIES if cap in given)

    def selects(self, scope: tuple[str, ...]) -> bool:
        """Whether a policy or skill with these scope selectors applies to this repository."""
        return matches(scope, self.kind, self.stacks, self.type, self.capabilities)

    def policies(self, policies: list[Policy]) -> list[Policy]:
        """The policies and rules that apply to this repository (ADR-0058, per-rule scope).

        A rule applies when its policy's scope selects the repository and its scope note, if
        any, selects it too; a policy left without rules is dropped. Every target renders
        only these.
        """
        selected: list[Policy] = []
        for policy in policies:
            if not self.selects(policy.scope):
                continue
            rules = tuple(rule for rule in policy.rules if not rule.scope or self.selects(rule.scope))
            if rules:
                selected.append(replace(policy, rules=rules))
        return selected

    def paths(self, policy: Policy) -> tuple[str, ...] | None:
        """Globs for a path-scoped policy; None for an `always` policy."""
        if policy.applies_to is None:
            return None
        globs: list[str] = []
        for cls in policy.applies_to:
            for glob in self.globs.get(cls, ()):
                if glob not in globs:
                    globs.append(glob)
        return tuple(globs)


def read_yaml(root: Path, path: Path, errors: list[str]) -> dict:
    try:
        data = yaml.safe_load((root / path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        errors.append(f"{path}: missing")
        return {}
    except yaml.YAMLError as exc:
        errors.append(f"{path}: not valid YAML: {exc}")
        return {}
    if not isinstance(data, dict):
        errors.append(f"{path}: must be a mapping")
        return {}
    return data


def load_stack(source: Path, name: str, errors: list[str], *, common: bool = False) -> dict | None:
    """Validate `stacks/<name>/stack.yaml`; return the mapping or None when it is unusable."""
    if not isinstance(name, str) or not DIRECTORY.fullmatch(name):
        errors.append(f"stack name {name!r}: lower-case letters, digits and hyphens only (a stack package in core's stacks/)")
        return None
    path = STACKS / name / "stack.yaml"
    if not (source / path).is_file():
        errors.append(f"unknown stack {name!r} ({path} is missing)")
        return None
    spec = read_yaml(source, path, errors)
    if spec.get("schema") != 1:
        errors.append(f"{path}: schema must be 1")
    directory = spec.get("directory")
    if common:
        if directory is not None:
            errors.append(f"{path}: the common layer is copied to the root and has no directory")
        if "provides" in spec:
            errors.append(f"{path}: the common layer provides nothing; capabilities belong to stack packages")
    elif not isinstance(directory, str) or not DIRECTORY.fullmatch(directory):
        errors.append(f"{path}: directory must be one path segment such as web or api")
        return None
    if "ui" in spec:
        errors.append(f"{path}: ui is replaced by provides: [ui] (ADR-0047)")
    return spec


def stack_provides(spec: dict, path: Path, errors: list[str]) -> tuple[str, ...]:
    """Validated `provides:` of a stack package (ADR-0047 rules 2 and 5)."""
    provides = spec.get("provides", [])
    if provides is None:
        provides = []
    if not isinstance(provides, list) or not all(isinstance(cap, str) for cap in provides):
        errors.append(f"{path}: provides must be a list of capabilities ({', '.join(CAPABILITIES)})")
        return ()
    found: list[str] = []
    for cap in provides:
        if cap not in CAPABILITIES:
            errors.append(f"{path}: unknown capability {cap!r} in provides (known: {', '.join(CAPABILITIES)})")
        elif cap in found:
            errors.append(f"{path}: capability {cap!r} is listed twice in provides")
        else:
            found.append(cap)
    if API in found and spec.get("directory") != API:
        errors.append(f"{path}: a package that provides {API} uses directory: {API} (ADR-0047)")
    return tuple(found)


def one_backend(provides: dict[str, tuple[str, ...]], errors: list[str], where: str = "") -> None:
    """Refuse two packages providing `api` in one product (ADR-0047 rule 5)."""
    backends = [name for name, caps in provides.items() if API in caps]
    if len(backends) > 1:
        names = ", ".join(repr(name) for name in backends[:-1]) + f" and {backends[-1]!r}"
        errors.append(f"{where}two packages provide `{API}`: {names} (one backend per product, ADR-0047; a second backend is a separate product)")


@dataclass(frozen=True)
class Managed:
    source: str  # core path
    target: str  # product path
    adopts: tuple[str, ...] = ()  # SHA-256 of earlier core-shipped contents sync may replace (spec 303)


@dataclass(frozen=True)
class StackOptions:
    """Parts of `stack.yaml` used by init and the template smoke (ADR-0024)."""

    provides: tuple[str, ...]
    managed: tuple[Managed, ...]
    smoke: tuple[str, ...]
    catalogue: str | None = None  # manifest of the UI catalogue, relative to the stack (ADR-0031)
    dev_port: int | None = None  # the port of its development server, filled into the glue (ADR-0047 rule 4)


def relative_inside(value: str) -> bool:
    """A relative POSIX path without `..`, `\\` or an empty segment: it stays inside its root."""
    parts = value.split("/")
    return bool(value) and "\\" not in value and not value.startswith("/") and all(part not in ("", ".", "..") for part in parts)


def stack_options(spec: dict, path: Path, errors: list[str], *, common: bool = False) -> StackOptions:
    provides = () if common else stack_provides(spec, path, errors)
    catalogue = spec.get("catalogue")
    if catalogue is not None and (not isinstance(catalogue, str) or not catalogue):
        errors.append(f"{path}: catalogue must be the path of the catalogue manifest, such as catalogue/registry.json")
        catalogue = None
    if catalogue is not None and "ui" not in provides:
        errors.append(f"{path}: catalogue needs provides: [ui] (the catalogue is a user interface)")
        catalogue = None
    dev_port = spec.get("dev-port")
    if dev_port is not None and (isinstance(dev_port, bool) or not isinstance(dev_port, int) or not 1024 <= dev_port <= 65535):
        errors.append(f"{path}: dev-port must be a port number from 1024 to 65535")
        dev_port = None
    managed: list[Managed] = []
    entries = spec.get("managed") or []
    if not isinstance(entries, list):
        errors.append(f"{path}: managed must be a list")
        entries = []
    for entry in entries:
        if not isinstance(entry, dict) or not isinstance(entry.get("from"), str) or not isinstance(entry.get("to"), str):
            errors.append(f"{path}: managed entries are {{from: <core path>, to: <product path>}}")
            continue
        bad = [value for value in (entry["from"], entry["to"]) if not relative_inside(value)]
        if bad:
            errors.append(f"{path}: managed paths must stay inside core and the product (relative, no '..'): {', '.join(bad)}")
            continue
        adopts = entry.get("adopts") or []
        if not isinstance(adopts, list) or not all(isinstance(h, str) and SHA256.fullmatch(h) for h in adopts):
            errors.append(f"{path}: adopts of managed {entry['to']} must be a list of SHA-256 hashes (64 lowercase hex)")
            continue
        managed.append(Managed(entry["from"], entry["to"], tuple(adopts)))
    smoke = spec.get("smoke") or []
    if not isinstance(smoke, list) or not all(isinstance(c, str) and c.strip() for c in smoke):
        errors.append(f"{path}: smoke must be a list of shell commands")
        smoke = []
    return StackOptions(provides, tuple(managed), tuple(smoke), catalogue, dev_port)


def stack_globs(spec: dict, path: Path, prefix: str, errors: list[str], *, ui_allowed: bool = True) -> dict[str, list[str]]:
    globs: dict[str, list[str]] = {}
    classes = spec.get("file-classes") or {}
    if not isinstance(classes, dict):
        errors.append(f"{path}: file-classes must be a mapping")
        return globs
    for cls, patterns in classes.items():
        if cls not in FILE_CLASSES:
            errors.append(f"{path}: unknown file class {cls!r} (known: {', '.join(FILE_CLASSES)})")
            continue
        if cls == "ui" and not ui_allowed:
            errors.append(f"{path}: file class 'ui' needs provides: [ui] (only a user interface stack declares it)")
            continue
        if not isinstance(patterns, list) or not all(isinstance(p, str) and p for p in patterns):
            errors.append(f"{path}: file-classes.{cls} must be a list of globs")
            continue
        globs[cls] = [f"{prefix}{p}" for p in patterns]
    return globs


def label_error(label: str) -> str | None:
    """The first rule of ADR-0079 and spec 416 FR-005 that a repository label breaks, or None. The platform's
    technical labels (`intake`, `wrong-product`, `outside-repo`) never start with `af-`, so none can pass (ADR-0083)."""
    if len(label) > LABEL_MAX:
        return f"has {len(label)} characters; Jira allows at most {LABEL_MAX}"
    if ":" in label:
        return "must not contain a colon (colons break JQL, ADR-0079)"
    if not label.startswith("af-"):
        return "must start with af- (ADR-0079)"
    if label != label.lower():
        return "must be lower-case"
    if not LABEL.fullmatch(label):
        return "must be af- and lower-case kebab-case: letters and digits joined by single hyphens, as in af-invoices"
    return None


def external_tracker(data: dict, errors: list[str]) -> tuple[str, Jira | None]:
    """`external-tracker` and the `jira:` block of a profile (FR-49, ADR-0078, ADR-0079, spec 416).

    Every problem is one error naming its key; `Jira` is returned only for a block without errors.
    """
    tracker = "none"
    if "external-tracker" in data:
        value = data["external-tracker"]
        if isinstance(value, str) and value in TRACKERS:
            tracker = value
        else:
            errors.append(f"{PROFILE}: external-tracker must be none | jira, not {value!r} (ADR-0078)")
    if tracker != "jira":
        if "jira" in data:
            errors.append(f"{PROFILE}: jira is allowed only with `external-tracker: jira` (ADR-0078)")
        return tracker, None
    block = data.get("jira")
    if "jira" not in data:
        errors.append(f"{PROFILE}: jira: is required with external-tracker: jira (site, project and label; ADR-0078)")
        return tracker, None
    if not isinstance(block, dict):
        errors.append(f"{PROFILE}: jira must be a mapping of {', '.join(JIRA_KEYS)} (ADR-0078)")
        return tracker, None
    count = len(errors)
    for key in block:
        if key not in JIRA_KEYS:
            errors.append(f"{PROFILE}: unknown key jira.{key} (known: {', '.join(JIRA_KEYS)})")
    values: dict[str, str] = {}
    for key in JIRA_KEYS:
        if key not in block:
            errors.append(f"{PROFILE}: jira.{key} is required with external-tracker: jira (ADR-0078)")
        elif not isinstance(block[key], str):
            errors.append(f"{PROFILE}: jira.{key} must be a string, not {block[key]!r}")
        else:
            values[key] = block[key]
    if "site" in values and not JIRA_SITE.fullmatch(values["site"]):
        errors.append(f"{PROFILE}: jira.site {values['site']!r} must be https://<name>.atlassian.net "
                      "(a lower-case name, no path, port or trailing slash; Jira Cloud)")
    if "project" in values and not JIRA_PROJECT.fullmatch(values["project"]):
        errors.append(f"{PROFILE}: jira.project {values['project']!r} must be a Jira project key: an upper-case letter "
                      "followed by 1-9 upper-case letters, digits or underscores")
    if "label" in values:
        problem = label_error(values["label"])
        if problem:
            errors.append(f"{PROFILE}: jira.label {values['label']!r} {problem}")
    if len(errors) > count:
        return tracker, None
    return tracker, Jira(values["site"], values["project"], values["label"])


def parse_agents(value: object, where: str = f"{PROFILE}: ") -> tuple[tuple[str, ...], list[str]]:
    """Validated `agents:` (or `factory init --agents`): a non-empty list of AGENT_TOOLS without
    duplicates, returned in the order of AGENT_TOOLS; on an error, all tools and one error naming
    the key (ADR-0087)."""
    usage = f"{where}agents must be a non-empty list of {', '.join(AGENT_TOOLS)} (ADR-0087)"
    if not isinstance(value, list) or not value or not all(isinstance(tool, str) for tool in value):
        return AGENT_TOOLS, [f"{usage}, not {value!r}"]
    errors: list[str] = []
    for i, tool in enumerate(value):
        if tool in value[:i]:
            errors.append(f"{where}agents: {tool!r} is listed twice")
        elif tool not in AGENT_TOOLS:
            errors.append(f"{where}agents: unknown agent tool {tool!r} (known: {', '.join(AGENT_TOOLS)})")
    if errors:
        return AGENT_TOOLS, errors
    return tuple(tool for tool in AGENT_TOOLS if tool in value), []


def managed_copies(data: dict, kind: object, errors: list[str]) -> tuple[str, ...]:
    """The shape of `managed-copies:` (ADR-0098, spec 507): core only, a list of unique relative paths.

    Whether each path is the `to` of a common managed entry is checked by `copies.render`, which has
    core's sources.
    """
    if MANAGED_COPIES not in data:
        return ()
    if kind != "core":
        errors.append(f"{PROFILE}: {MANAGED_COPIES} is allowed only for kind: core (products get managed files through product sync)")
        return ()
    value = data[MANAGED_COPIES]
    if value is None:
        return ()
    if not isinstance(value, list) or not all(isinstance(path, str) and path for path in value):
        errors.append(f"{PROFILE}: {MANAGED_COPIES} must be a list of product paths of managed: entries of {STACKS.as_posix()}/{COMMON} (ADR-0098)")
        return ()
    paths: list[str] = []
    for path in value:
        if not relative_inside(path):
            errors.append(f"{PROFILE}: {MANAGED_COPIES}: {path} must be a relative path inside the repository")
        elif path in paths:
            errors.append(f"{PROFILE}: {MANAGED_COPIES} lists {path} twice")
        else:
            paths.append(path)
    return tuple(paths)


def load_profile(source: Path, target: Path | None = None) -> tuple[Profile, list[str]]:
    """Profile of `target` (default: `source`); stack packages come from `source`.

    For `kind: product` the common layer (`stacks/common/`) is always added first and
    must not be listed in `stacks:` (ADR-0022).
    """
    target = source if target is None else target
    errors: list[str] = []
    data = read_yaml(target, PROFILE, errors)
    stacks = data.get("stacks") or []
    if not isinstance(stacks, list) or not all(isinstance(s, str) for s in stacks):
        errors.append(f"{PROFILE}: stacks must be a list of names")
        stacks = []
    product_type = data.get("type")
    kind = data.get("kind")
    layers: list[tuple[str, dict, str]] = []  # (name, stack.yaml, glob prefix)
    if kind == "product":
        spec = load_stack(source, COMMON, errors, common=True)
        if spec is not None:
            layers.append((COMMON, spec, ""))
    for stack in stacks:
        if stack == COMMON:
            errors.append(f"{PROFILE}: {COMMON!r} is always applied to products and is never listed in stacks")
            continue
        spec = load_stack(source, stack, errors)
        if spec is not None:
            layers.append((stack, spec, f"{spec['directory']}/"))
    provides: dict[str, tuple[str, ...]] = {}
    for name, spec, _ in layers:
        if name != COMMON:
            provides[name] = stack_provides(spec, STACKS / name / "stack.yaml", errors)
    one_backend(provides, errors, f"{PROFILE}: ")
    globs: dict[str, list[str]] = {}
    for name, spec, prefix in layers:
        ui_allowed = "ui" in provides.get(name, ())
        for cls, patterns in stack_globs(spec, STACKS / name / "stack.yaml", prefix, errors, ui_allowed=ui_allowed).items():
            target_globs = globs.setdefault(cls, [])
            target_globs.extend(p for p in patterns if p not in target_globs)
    if "file-classes" in data:
        if kind == "core":
            # Core's own paths (its catalogue, the stack templates' UI files, design/): spec 061 FR-001.
            for cls, patterns in stack_globs(data, PROFILE, "", errors).items():
                target_globs = globs.setdefault(cls, [])
                target_globs.extend(p for p in patterns if p not in target_globs)
        else:
            errors.append(f"{PROFILE}: file-classes is allowed only for kind: core (products get them from their stacks)")
    tracker, jira = external_tracker(data, errors)
    copies = managed_copies(data, kind, errors)
    agents = AGENT_TOOLS
    if "agents" in data:
        agents, found = parse_agents(data["agents"])
        errors += found
    profile = Profile(
        stacks=tuple(stacks),
        type=product_type if isinstance(product_type, str) else None,
        globs={cls: tuple(patterns) for cls, patterns in globs.items()},
        kind=kind if isinstance(kind, str) else None,
        provides=provides,
        tracker=tracker,
        jira=jira,
        agents=agents,
        managed_copies=copies,
    )
    return profile, errors
