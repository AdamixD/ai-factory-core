"""UI catalogue of a stack (FR-20, ADR-0031): `stacks/<stack>/<catalogue>` in shadcn registry format.

`stack.yaml` names the manifest (`catalogue: catalogue/registry.json`). Each item lists its
files relative to the manifest's directory. A `registry:ui` file lands in
`src/components/ui/<file name>`; a `registry:file` names its `target`; a `registry:block` (a
composition of components, ADR-0036) names a `target` under `src/components/blocks/`, and its
first file is the module products import. Targets stay inside the managed UI directories
(`OWNED`), which the product's lock covers as a whole.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

UI_DIR = "src/components/ui"
BLOCKS_DIR = "src/components/blocks"
OWNED = (f"{UI_DIR}/", f"{BLOCKS_DIR}/", "src/styles/")  # directories the catalogue owns in the stack directory
INDEX = f"{UI_DIR}/README.md"
LOCK = ".factory/ui.lock.json"
NAME = re.compile(r"[a-z][a-z0-9-]*")
TYPES = ("registry:ui", "registry:block", "registry:file")


@dataclass(frozen=True)
class CatalogueFile:
    source: Path  # path in core, relative to the core root
    target: str  # path in the product, relative to the stack directory


@dataclass(frozen=True)
class Item:
    name: str
    type: str
    title: str
    description: str
    files: tuple[CatalogueFile, ...]


@dataclass(frozen=True)
class Catalogue:
    manifest: Path  # relative to the core root
    items: tuple[Item, ...]

    @property
    def files(self) -> tuple[CatalogueFile, ...]:
        return tuple(f for item in self.items for f in item.files)


def _relative(value: object) -> PurePosixPath | None:
    if not isinstance(value, str) or not value or "\\" in value:
        return None
    path = PurePosixPath(value)
    if path.is_absolute() or ".." in path.parts:
        return None
    return path


def load_catalogue(core: Path, stack_dir: Path, manifest: str, errors: list[str]) -> Catalogue | None:
    """Validate the manifest of a stack (`stack_dir` relative to core); None when unusable."""
    rel = _relative(manifest)
    where = stack_dir / "stack.yaml"
    if rel is None:
        errors.append(f"{where}: catalogue must be a relative path inside the stack, such as catalogue/registry.json")
        return None
    path = stack_dir / rel.as_posix()
    try:
        data = json.loads((core / path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        errors.append(f"{path}: missing (named by {where})")
        return None
    except json.JSONDecodeError as exc:
        errors.append(f"{path}: not valid JSON: {exc}")
        return None
    items = data.get("items") if isinstance(data, dict) else None
    if not isinstance(items, list) or not items:
        errors.append(f"{path}: items must be a non-empty list")
        return None
    base = path.parent
    names: set[str] = set()
    targets: dict[str, str] = {}
    result: list[Item] = []
    pending: list[tuple[str, list]] = []  # (item, registryDependencies) checked after all names are known
    for index, raw in enumerate(items):
        label = f"{path}: items[{index}]"
        if not isinstance(raw, dict):
            errors.append(f"{label} must be a mapping")
            continue
        name = raw.get("name")
        if not isinstance(name, str) or not NAME.fullmatch(name):
            errors.append(f"{label}: name must be lower-case letters, digits and hyphens")
            continue
        label = f"{path}: item {name!r}"
        if name in names:
            errors.append(f"{label} is listed twice")
            continue
        names.add(name)
        kind = raw.get("type")
        if kind not in TYPES:
            errors.append(f"{label}: type must be one of {', '.join(TYPES)}")
            continue
        description = raw.get("description")
        if not isinstance(description, str) or not description.strip() or "\n" in description:
            errors.append(f"{label}: description must be one non-empty line (agents choose components by it)")
            continue
        for key in ("dependencies", "registryDependencies"):
            value = raw.get(key, [])
            if not isinstance(value, list) or not all(isinstance(v, str) and v for v in value):
                errors.append(f"{label}: {key} must be a list of names")
        registry_deps = raw.get("registryDependencies", [])
        pending.append((name, registry_deps if isinstance(registry_deps, list) else []))
        files: list[CatalogueFile] = []
        entries = raw.get("files")
        if not isinstance(entries, list) or not entries:
            errors.append(f"{label}: files must be a non-empty list")
            continue
        for entry in entries:
            source = _relative(entry.get("path")) if isinstance(entry, dict) else None
            if source is None:
                errors.append(f"{label}: every file needs a relative path inside the catalogue")
                continue
            if not (core / base / source.as_posix()).is_file():
                errors.append(f"{label}: file {base / source.as_posix()} is missing")
                continue
            if kind == "registry:ui":
                target = f"{UI_DIR}/{source.name}"
            else:
                target_path = _relative(entry.get("target"))
                if target_path is None:
                    errors.append(f"{label}: a {kind} needs a relative target")
                    continue
                target = target_path.as_posix()
                if kind == "registry:block" and not target.startswith(f"{BLOCKS_DIR}/"):
                    errors.append(f"{label}: block target {target} must be inside {BLOCKS_DIR}/")
                    continue
            if not target.startswith(OWNED) or target == INDEX:
                errors.append(f"{label}: target {target} must be inside {' or '.join(OWNED)} and is not {INDEX}")
                continue
            if target in targets:
                errors.append(f"{label}: target {target} is also written by item {targets[target]!r}")
                continue
            targets[target] = name
            files.append(CatalogueFile(base / source.as_posix(), target))
        if kind == "registry:block" and files:
            entry = PurePosixPath(files[0].target)
            modules = [f for f in files if ".test." not in PurePosixPath(f.target).name]
            if ".test." in entry.name or (len(modules) > 1 and entry.stem != "index"):
                errors.append(
                    f"{label}: the first file of a block is the module products import "
                    f"(index.ts or index.tsx for a block of several modules), not {entry.name}"
                )
                continue
        title = raw.get("title") if isinstance(raw.get("title"), str) else name
        result.append(Item(name, kind, title, description.strip(), tuple(files)))
    for name, deps in pending:
        for dep in deps:
            if isinstance(dep, str) and dep not in names:
                errors.append(f"{path}: item {name!r} depends on {dep!r}, which is not in the catalogue")
    return Catalogue(path, tuple(result))


def _module(target: str) -> str:
    """The import path of a file in the product: `@/…` without the extension or `/index`."""
    path = PurePosixPath(target).with_suffix("")
    if path.name == "index":
        path = path.parent
    return "@/" + path.relative_to("src").as_posix()


def render_index(catalogue: Catalogue) -> str:
    """`src/components/ui/README.md`: what agents read first (skill af-ui)."""
    lines = [
        "# UI catalogue",
        "",
        "Managed by ai-factory-core (FR-20, ADR-0031, ADR-0036). The files in this directory,",
        "in `src/components/blocks/` and in `src/styles/` are owned by core and checked against",
        "`.factory/ui.lock.json` by `npm run lint` and by product CI:",
        "never edit, add or remove them here. Build screens from the blocks first, then by",
        "composing these components with the organisation tokens; follow the UX standard",
        "`.factory/design/UX.md`. A block, component or token the catalogue lacks is requested",
        "from ai-factory-core, never written in the product.",
    ]
    for kind, heading, column in (("registry:block", "Blocks", "Block"), ("registry:ui", "Components", "Component")):
        rows = [item for item in catalogue.items if item.type == kind and item.files]
        if not rows:
            continue
        lines += ["", f"## {heading}", "", f"| {column} | Import from | Use for |", "|---|---|---|"]
        for item in rows:
            description = item.description.replace("|", r"\|")
            lines.append(f"| {item.title} | `{_module(item.files[0].target)}` | {description} |")
    return "\n".join(lines) + "\n"


def sha256(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def render_lock(commit: str, files: dict[str, bytes]) -> str:
    """The lock: core commit and the SHA-256 of every file the catalogue owns in the product."""
    lock = {"schema": 1, "core-commit": commit, "files": {rel: sha256(files[rel]) for rel in sorted(files)}}
    return json.dumps(lock, indent=2) + "\n"
