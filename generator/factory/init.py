"""`factory init` v0: create a product repository from core (F1.6, FR-35, ADR-0022).

Layers are copied once (kind: template): `stacks/common/template/` to the root and
each stack's `template/` to its `directory`; each stack's `sections/tech.md` and
`sections/structure.md` are appended to the common `docs/` files (ADR-0024).
Managed files listed under `managed:` in `stacks/common/stack.yaml` and in each
selected stack's `stack.yaml` are copied until product sync owns them (F2.3).
Spec Kit is installed at core's pin with the core extensions, presets and bundles
from the lock plus each stack's `ai-factory-<stack>` preset and bundle; the base
preset's constitution template becomes the product constitution (ADR-0027).
The shape of the product follows from its stacks' `provides:` (ADR-0047): there is no
`ui` value, at most one package provides `api`, and the glue entries of the common
layer (`glue:` in `stacks/common/stack.yaml`) are copied to the root when the product
provides every capability they need, filled from the providing packages.
Everything is validated before anything is written. After `factory sync`, init writes the
generated `AGENTS.md` and `.gitattributes` blocks, `.factory/manifest.json` and `.factory/factory.lock` through
product sync's functions (`product.record`, spec 199 FR-003), so a product starts as synced
to the core revision it was made from.
"""

from __future__ import annotations

import datetime
import json
import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from . import sync
from .catalogue import INDEX, LOCK as UI_LOCK, OWNED, load_catalogue, render_index, render_lock
from .profile import AGENT_TOOLS, API, CAPABILITIES, COMMON, STACKS, StackOptions, load_stack, one_backend, read_yaml, stack_options
from .skills import IGNORED, PYTHON_TOOL_OUTPUT

NOT_COPIED = IGNORED | PYTHON_TOOL_OUTPUT

PRODUCT = re.compile(r"[a-z][a-z0-9-]*")
GLUE_VALUE = re.compile(r"\{\{([a-z][a-z0-9-]*)\.([a-z][a-z0-9-]*)\}\}")  # {{<capability>.<key>}} in glue files
PROFILE = ".factory/factory.yaml"
LOCK = ".factory/speckit.lock.json"
EXTENSIONS = Path("speckit/extensions")
SECTIONS = ("tech.md", "structure.md")  # per-stack fragments appended by init
PRESETS = Path("speckit/presets")
BUNDLES = Path("speckit/bundles")
BASE_PRESET = "ai-factory-base"
CONSTITUTION = ".specify/memory/constitution.md"
CONSTITUTION_TEMPLATE = PRESETS / BASE_PRESET / "templates" / "constitution-template.md"
PLACEHOLDER = re.compile(r"\[[A-Z][A-Z0-9_]*\]")
DEFAULT_PRIORITY = 10
STACK_PRIORITY = 5  # a stack preset wins over the base preset (lower = higher precedence)
AGENTS_BLOCK = STACKS / COMMON / "agents-block.md"  # core source of the generated AGENTS.md block (spec 199)
GITATTRIBUTES_BLOCK = STACKS / COMMON / "gitattributes-block"  # the .gitattributes block: registers merge by ID (ADR-0073)

Runner = Callable[[list[str], Path], None]


@dataclass(frozen=True)
class Request:
    product: str
    stacks: tuple[str, ...]
    target: Path
    skip_speckit: bool = False
    agents: tuple[str, ...] = AGENT_TOOLS  # `agents:` of the profile (ADR-0087)


@dataclass
class FileOut:
    content: bytes
    mode: int  # permission bits of the source
    layer: str
    adopts: tuple[str, ...] = ()  # hashes of earlier contents product sync may replace (managed files)


@dataclass
class Plan:
    files: dict[str, FileOut] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)
    presets: list[dict] = field(default_factory=list)  # Spec Kit presets to install, in order
    bundles: list[dict] = field(default_factory=list)  # local bundles to install, in order

    def add(self, rel: str, out: FileOut) -> None:
        if rel in self.files:
            self.errors.append(f"{rel}: produced by both {self.files[rel].layer} and {out.layer}")
            return
        self.files[rel] = out


def layer_files(directory: Path) -> dict[str, Path]:
    return {
        path.relative_to(directory).as_posix(): path
        for path in sorted(directory.rglob("*"))
        if path.is_file() and not NOT_COPIED.intersection(path.relative_to(directory).parts)
    }


DIRTY = "-dirty"


def core_commit(core: Path) -> str:
    """The core revision a product records: the full SHA of HEAD, `<sha>-dirty` when the working tree has
    uncommitted changes or untracked, unignored files (init copies the working tree, not the commit;
    #203 E-4, as `git describe --dirty`), or `unknown` without git."""
    result = subprocess.run(["git", "-C", str(core), "rev-parse", "HEAD"], capture_output=True, text=True)
    if result.returncode != 0:
        return "unknown"
    status = subprocess.run(["git", "-C", str(core), "status", "--porcelain"], capture_output=True, text=True)
    dirty = status.returncode != 0 or bool(status.stdout.strip())  # an unreadable status counts as dirty
    return result.stdout.strip() + (DIRTY if dirty else "")


def dirty_warning(core: Path, commit: str) -> str | None:
    """The one warning line for a revision recorded from a dirty core, or None."""
    if not commit.endswith(DIRTY):
        return None
    return (f"warning: the core working tree {core} is dirty (uncommitted or untracked files); "
            f"the product records {commit}")


def render_profile(text: str, request: Request, commit: str) -> str:
    values = {
        "product": request.product,
        "stacks": "[" + ", ".join(request.stacks) + "]",
        "core-commit": commit,
        "agents": "[" + ", ".join(request.agents) + "]",
    }
    for key, value in values.items():
        text = text.replace("{{" + key + "}}", value)
    return text


def plan(core: Path, request: Request) -> Plan:
    """Every file init writes, or the reasons it must not write anything."""
    result = layers(core, request)
    target = request.target
    if target.exists() and (not target.is_dir() or any(target.iterdir())):
        result.errors.insert(0, f"{target}: the target must be a new or empty directory")
    return result


def layers(core: Path, request: Request) -> Plan:
    """Every file of every layer for `request`, each with its `layer`, without looking at the target.

    Product sync re-applies from it the layers it owns (`managed …`, `catalogue …`, `Spec Kit
    pin`; spec 199 FR-001) and never the template, glue, sections or constitution.
    """
    result = Plan()
    errors = result.errors
    if not PRODUCT.fullmatch(request.product):
        errors.append(f"product name {request.product!r}: lower-case letters, digits and hyphens, starting with a letter")

    common_path = STACKS / COMMON / "stack.yaml"
    common_spec = read_yaml(core, common_path, errors)
    common = stack_options(common_spec, common_path, errors, common=True)
    common_files = layer_files(core / STACKS / COMMON / "template")
    top_level = {rel.split("/", 1)[0] for rel in common_files}

    stacks: list[tuple[str, str, StackOptions]] = []  # (name, directory, options)
    provides: dict[str, tuple[str, ...]] = {}
    seen_dirs: dict[str, str] = {}
    for name in request.stacks:
        if name == COMMON:
            errors.append(f"stack {COMMON!r} is always applied; do not list it")
            continue
        if name in (s for s, _, _ in stacks):
            errors.append(f"stack {name!r} is listed twice")
            continue
        spec = load_stack(core, name, errors)
        if spec is None:
            continue
        options = stack_options(spec, STACKS / name / "stack.yaml", errors)
        provides[name] = options.provides
        directory = spec["directory"]
        if API in options.provides and any(API in provides[other] for other in seen_dirs.values()):
            continue  # both use directory `api`: one_backend below names the cause (ADR-0047 rule 5)
        if directory in seen_dirs:
            errors.append(f"stacks {seen_dirs[directory]!r} and {name!r} both use directory {directory!r}")
            continue
        if directory in top_level:
            errors.append(f"stack {name!r}: directory {directory!r} is used by the common layer")
            continue
        seen_dirs[directory] = name
        stacks.append((name, directory, options))
    one_backend(provides, errors)
    if not (core / AGENTS_BLOCK).is_file():
        errors.append(f"{AGENTS_BLOCK} is missing in core: it is the generated block of the product's AGENTS.md")

    commit = core_commit(core)
    for rel, path in common_files.items():
        content = path.read_bytes()
        if rel == PROFILE:
            content = render_profile(content.decode("utf-8"), request, commit).encode("utf-8")
        result.add(rel, FileOut(content, path.stat().st_mode & 0o777, f"layer {COMMON}"))
    for name, directory, _ in stacks:
        for rel, path in layer_files(core / STACKS / name / "template").items():
            result.add(f"{directory}/{rel}", FileOut(path.read_bytes(), path.stat().st_mode & 0o777, f"stack {name}"))
    add_sections(core, stacks, result)
    add_glue(core, common_spec, stacks, result)

    for entry in common.managed + tuple(m for _, _, options in stacks for m in options.managed):
        source = core / entry.source
        if source.exists() and not source.resolve().is_relative_to(core.resolve()):
            errors.append(f"managed file {entry.source} resolves outside core")
            continue
        if not source.is_file():
            errors.append(f"managed file {entry.source} is missing in core")
            continue
        result.add(entry.target, FileOut(source.read_bytes(), source.stat().st_mode & 0o777, f"managed {entry.source}", entry.adopts))
    # after templates and managed files, so that no other layer writes into its directories
    for name, directory, options in stacks:
        if options.catalogue is not None:
            add_catalogue(core, name, directory, options.catalogue, commit, result)
    add_speckit(core, request, [name for name, _, _ in stacks], result)
    return result


def speckit_layers(core: Path, lock: dict, stacks: list[str]) -> tuple[list[dict], list[dict]]:
    """Presets and bundles for a product: the lock's, then `ai-factory-<stack>` per stack."""
    presets = [dict(entry) for entry in lock.get("presets", [])]
    bundles = [dict(entry) for entry in lock.get("bundles", [])]
    for name in stacks:
        layer = f"ai-factory-{name}"
        if (core / PRESETS / layer / "preset.yml").is_file():
            presets.append({"id": layer, "source": (PRESETS / layer).as_posix(), "priority": STACK_PRIORITY})
        if (core / BUNDLES / layer / "bundle.yml").is_file():
            bundles.append({"id": layer, "source": (BUNDLES / layer).as_posix()})
    return presets, bundles


def render_constitution(text: str, product: str, today: str) -> str:
    for key, value in {"PROJECT_NAME": product, "RATIFICATION_DATE": today, "LAST_AMENDED_DATE": today}.items():
        text = text.replace(f"[{key}]", value)
    return text


def add_speckit(core: Path, request: Request, stacks: list[str], result: Plan) -> None:
    """The product's Spec Kit lock, the layers to install and the constitution (ADR-0027)."""
    path = core / LOCK
    if not path.is_file():
        result.errors.append(f"{LOCK} is missing in core")
        return
    raw = path.read_bytes()
    try:
        lock = json.loads(raw)
    except json.JSONDecodeError as exc:
        result.errors.append(f"{LOCK}: invalid JSON ({exc})")
        return
    result.presets, result.bundles = speckit_layers(core, lock, stacks)
    for kind, entries in (("presets", result.presets), ("bundles", result.bundles)):
        for entry in entries:
            if not (core / entry["source"]).is_dir():
                result.errors.append(f"{LOCK}: {kind} source {entry['source']} is missing in core")
    if result.presets != lock.get("presets", []) or result.bundles != lock.get("bundles", []):
        lock = {**lock, "presets": result.presets, "bundles": result.bundles}
        raw = (json.dumps(lock, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    result.add(LOCK, FileOut(raw, 0o644, "Spec Kit pin"))
    if request.skip_speckit:
        return
    template = core / CONSTITUTION_TEMPLATE
    if not template.is_file():
        result.errors.append(f"{CONSTITUTION_TEMPLATE} is missing in core: it is the product constitution")
        return
    text = render_constitution(template.read_text(encoding="utf-8"), request.product, datetime.date.today().isoformat())
    left = sorted(set(PLACEHOLDER.findall(text)))
    if left:
        result.errors.append(f"{CONSTITUTION_TEMPLATE}: placeholders init does not fill: {', '.join(left)}")
        return
    result.add(CONSTITUTION, FileOut(text.encode("utf-8"), 0o644, f"preset {BASE_PRESET}"))


def add_catalogue(core: Path, name: str, directory: str, manifest: str, commit: str, result: Plan) -> None:
    """The stack's UI catalogue, its index for agents and the lock of every file it owns (ADR-0031)."""
    catalogue = load_catalogue(core, STACKS / name, manifest, result.errors)
    if catalogue is None:
        return
    layer = f"catalogue {name}"
    owned: dict[str, bytes] = {}
    for file in catalogue.files:
        source = core / file.source
        content = source.read_bytes()
        rel = f"{directory}/{file.target}"
        result.add(rel, FileOut(content, source.stat().st_mode & 0o777, layer))
        owned[rel] = content
    index = render_index(catalogue).encode("utf-8")
    result.add(f"{directory}/{INDEX}", FileOut(index, 0o644, layer))
    owned[f"{directory}/{INDEX}"] = index
    prefixes = tuple(f"{directory}/{owned_dir}" for owned_dir in OWNED)
    for rel, out in result.files.items():
        if rel.startswith(prefixes) and rel not in owned:
            result.errors.append(f"{rel}: {out.layer} writes into {', '.join(prefixes)}, which the catalogue owns")
    result.add(UI_LOCK, FileOut(render_lock(commit, owned).encode("utf-8"), 0o644, layer))


def add_sections(core: Path, stacks: list[tuple[str, str, StackOptions]], result: Plan) -> None:
    """Append each stack's `sections/<doc>` to the common `docs/<doc>` (ADR-0024)."""
    if not stacks:
        return
    for doc in SECTIONS:
        rel = f"docs/{doc}"
        base = result.files.get(rel)
        if base is None:
            result.errors.append(f"{STACKS / COMMON / 'template' / rel} is missing: stack sections are appended to it")
            continue
        text = base.content.decode("utf-8").rstrip("\n") + "\n"
        for name, directory, _ in stacks:
            text += section_text(core, name, directory, doc, result.errors)
        base.content = text.encode("utf-8")


def section_text(core: Path, name: str, directory: str, doc: str, errors: list[str]) -> str:
    """The section of stack `name` for `docs/<doc>`, appended after the text with one trailing newline
    (ADR-0024); init and `factory_stack.py add` share it (spec 194 FR-003, FR-006). "" when missing."""
    fragment = core / STACKS / name / "sections" / doc
    if not fragment.is_file():
        errors.append(f"{STACKS / name / 'sections' / doc} is missing")
        return ""
    body = fragment.read_text(encoding="utf-8").strip("\n")
    return f"\n## Stack {name} (`{directory}/`)\n\n{body}\n"


def glue_values(stacks: list[tuple[str, str, StackOptions]]) -> dict[str, dict[str, str]]:
    """Values a glue file may use, by capability: the `directory` and `dev-port` of the first package
    (in profile order) that provides it, both from that one package."""
    values: dict[str, dict[str, str]] = {}
    for _, directory, options in stacks:
        for cap in options.provides:
            if cap in values:
                continue
            values[cap] = {"directory": directory}
            if options.dev_port is not None:
                values[cap]["dev-port"] = str(options.dev_port)
    return values


def add_glue(core: Path, spec: dict, stacks: list[tuple[str, str, StackOptions]], result: Plan) -> None:
    """Copy each glue entry of the common layer whose capabilities the product provides (ADR-0047 rule 4)."""
    path = STACKS / COMMON / "stack.yaml"
    entries = spec.get("glue") or []
    if not isinstance(entries, list):
        result.errors.append(f"{path}: glue must be a list of {{needs: [<capability>...], template: <directory>}}")
        return
    values = glue_values(stacks)
    for entry in entries:
        needs = entry.get("needs") if isinstance(entry, dict) else None
        template = entry.get("template") if isinstance(entry, dict) else None
        if (not isinstance(needs, list) or not needs or not all(cap in CAPABILITIES for cap in needs)
                or not isinstance(template, str) or not (core / STACKS / COMMON / template).is_dir()):
            result.errors.append(f"{path}: glue entry {entry!r} needs a non-empty list of capabilities "
                                 f"({', '.join(CAPABILITIES)}) and an existing template directory under stacks/{COMMON}/")
            continue
        if not all(cap in values for cap in needs):
            continue
        layer = f"glue {template}"
        for rel, source in layer_files(core / STACKS / COMMON / template).items():
            content = source.read_bytes()
            try:
                text = content.decode("utf-8")
            except UnicodeDecodeError:
                result.add(rel, FileOut(content, source.stat().st_mode & 0o777, layer))
                continue

            def fill(match: re.Match[str], rel: str = rel) -> str:
                cap, key = match.groups()
                value = values.get(cap, {}).get(key) if cap in needs else None
                if value is None:
                    result.errors.append(f"stacks/{COMMON}/{template}/{rel}: {match.group(0)} is not declared by the packages "
                                         f"that provide {', '.join(needs)} (directory, dev-port)")
                    return match.group(0)
                return value

            text = GLUE_VALUE.sub(fill, text)
            result.add(rel, FileOut(text.encode("utf-8"), source.stat().st_mode & 0o777, layer))


def subprocess_runner(cmd: list[str], cwd: Path) -> None:
    done = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if done.returncode != 0:
        tail = (done.stdout[-1500:] + "\n" + done.stderr[-1500:]).strip()
        raise RuntimeError(f"{' '.join(cmd[:4])} … failed:\n{tail}")


def integrations(lock: dict, agents: tuple[str, ...] = AGENT_TOOLS) -> list[str]:
    """The lock's integrations that the profile's `agents` lists, in the lock's order (ADR-0087,
    #462): a repository worked only in Claude Code gets no Copilot integration."""
    chosen = [integration for integration in lock["integrations"] if integration in agents]
    if not chosen:
        raise RuntimeError(f"{LOCK}: no integration of {lock['integrations']} is in the profile's agents {list(agents)}")
    return chosen


def install_speckit(core: Path, target: Path, run: Runner, presets: list[dict], bundles: list[dict],
                    agents: tuple[str, ...] = AGENT_TOOLS) -> None:
    """Spec Kit at core's pin with every integration of the lock and the core extensions,
    presets and bundles (verified with 1.5.0: writes only `.specify/`, `.claude/skills/speckit-*`
    and `.github/skills/speckit-*`, works in an empty directory). The first integration is the
    default; a further one needs `--force` beside it. A local bundle carries no payloads, so its
    components are added first (ADR-0027). Spec Kit registers extension commands for the active
    integration only, so `integration use` selects each further integration and then the first
    again: Spec Kit itself renders the extension skills for every integration (ADR-0087, spec 463).
    Only the integrations the profile's `agents` lists are installed (`integrations`, spec 462)."""
    lock = json.loads((core / LOCK).read_text(encoding="utf-8"))
    source = f"git+{lock['source']}.git@{lock['commit']}"
    first, *others = integrations(lock, agents)
    specify = ["uvx", "--from", source, "specify"]
    run([*specify, "init", "--here", "--integration", first,
         "--script", lock["script"], "--non-interactive", "--ignore-agent-tools"], target)
    for integration in others:
        run([*specify, "integration", "install", integration, "--script", lock["script"], "--force"], target)
    for ext in lock.get("extensions", []):
        run([*specify, "extension", "add", "--dev", str(core / ext["source"])], target)
    for preset in presets:
        run([*specify, "preset", "add", "--dev", str(core / preset["source"]),
             "--priority", str(preset.get("priority", DEFAULT_PRIORITY))], target)
    for bundle in bundles:
        run([*specify, "bundle", "install", str(core / bundle["source"]), "--offline"], target)
    if others:
        for integration in [*others, first]:
            run([*specify, "integration", "use", integration], target)


def init(core: Path, request: Request, run: Runner = subprocess_runner) -> list[str]:
    """Create the product; returns errors (empty on success)."""
    result = plan(core, request)
    if result.errors:
        return result.errors
    target = request.target
    target.mkdir(parents=True, exist_ok=True)
    try:
        if not request.skip_speckit:
            install_speckit(core, target, run, result.presets, result.bundles, request.agents)
        for rel, out in sorted(result.files.items()):
            path = target / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(out.content)
            path.chmod(out.mode)
        synced = sync(core, target)
        if synced.errors:
            return [f"factory sync: {error}" for error in synced.errors]
        from .product import record  # product sync imports this module

        recorded = record(core, target)
        if recorded:
            return [f"product sync record: {error}" for error in recorded]
        run(["git", "init", "--quiet", "-b", "develop"], target)
        run(["git", "config", "core.hooksPath", "scripts/hooks"], target)
    except (RuntimeError, OSError) as exc:
        return [f"{exc}", f"{target} is incomplete: remove it and run init again"]
    return []
