"""`factory init` v0: create a product repository from core (F1.6, FR-11, ADR-0022).

Layers are copied once (kind: template): `stacks/common/template/` to the root and
each stack's `template/` to its `directory`; each stack's `sections/tech.md` and
`sections/structure.md` are appended to the common `docs/` files (ADR-0024).
Managed files listed under `managed:` in `stacks/common/stack.yaml` and in each
selected stack's `stack.yaml` are copied until product sync owns them (F2.3).
Everything is validated before anything is written.
"""

from __future__ import annotations

import json
import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from . import sync
from .profile import COMMON, STACKS, StackOptions, load_stack, read_yaml, stack_options
from .skills import IGNORED

PRODUCT = re.compile(r"[a-z][a-z0-9-]*")
UIS = ("none", "web")
PROFILE = ".factory/factory.yaml"
LOCK = ".factory/speckit.lock.json"
EXTENSIONS = Path("speckit/extensions")
SECTIONS = ("tech.md", "structure.md")  # per-stack fragments appended by init

Runner = Callable[[list[str], Path], None]


@dataclass(frozen=True)
class Request:
    product: str
    ui: str
    stacks: tuple[str, ...]
    target: Path
    skip_speckit: bool = False


@dataclass
class FileOut:
    content: bytes
    mode: int  # permission bits of the source
    layer: str


@dataclass
class Plan:
    files: dict[str, FileOut] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)

    def add(self, rel: str, out: FileOut) -> None:
        if rel in self.files:
            self.errors.append(f"{rel}: produced by both {self.files[rel].layer} and {out.layer}")
            return
        self.files[rel] = out


def layer_files(directory: Path) -> dict[str, Path]:
    return {
        path.relative_to(directory).as_posix(): path
        for path in sorted(directory.rglob("*"))
        if path.is_file() and not IGNORED.intersection(path.relative_to(directory).parts)
    }


def core_commit(core: Path) -> str:
    result = subprocess.run(["git", "-C", str(core), "rev-parse", "HEAD"], capture_output=True, text=True)
    return result.stdout.strip() if result.returncode == 0 else "unknown"


def render_profile(text: str, request: Request, commit: str) -> str:
    values = {
        "product": request.product,
        "ui": request.ui,
        "stacks": "[" + ", ".join(request.stacks) + "]",
        "core-commit": commit,
    }
    for key, value in values.items():
        text = text.replace("{{" + key + "}}", value)
    return text


def plan(core: Path, request: Request) -> Plan:
    """Every file init writes, or the reasons it must not write anything."""
    result = Plan()
    errors = result.errors
    if not PRODUCT.fullmatch(request.product):
        errors.append(f"product name {request.product!r}: lower-case letters, digits and hyphens, starting with a letter")
    if request.ui not in UIS:
        errors.append(f"ui {request.ui!r}: one of {', '.join(UIS)}")
    target = request.target
    if target.exists() and (not target.is_dir() or any(target.iterdir())):
        errors.append(f"{target}: the target must be a new or empty directory")

    common_path = STACKS / COMMON / "stack.yaml"
    common = stack_options(read_yaml(core, common_path, errors), common_path, errors)
    common_files = layer_files(core / STACKS / COMMON / "template")
    top_level = {rel.split("/", 1)[0] for rel in common_files}

    stacks: list[tuple[str, str, StackOptions]] = []  # (name, directory, options)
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
        directory = spec["directory"]
        if directory in seen_dirs:
            errors.append(f"stacks {seen_dirs[directory]!r} and {name!r} both use directory {directory!r}")
            continue
        if directory in top_level:
            errors.append(f"stack {name!r}: directory {directory!r} is used by the common layer")
            continue
        seen_dirs[directory] = name
        stacks.append((name, directory, stack_options(spec, STACKS / name / "stack.yaml", errors)))

    ui_stacks = [name for name, _, options in stacks if options.ui]
    if request.ui == "web" and not ui_stacks:
        errors.append("ui 'web' needs a stack with a user interface (ui: true in its stack.yaml), for example --stack react")
    if request.ui == "none" and ui_stacks:
        errors.append(f"stack {ui_stacks[0]!r} is a user interface; use --ui web")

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

    for entry in common.managed + tuple(m for _, _, options in stacks for m in options.managed):
        source = core / entry.source
        if not source.is_file():
            errors.append(f"managed file {entry.source} is missing in core")
            continue
        result.add(entry.target, FileOut(source.read_bytes(), source.stat().st_mode & 0o777, f"managed {entry.source}"))
    lock = core / LOCK
    if lock.is_file():
        result.add(LOCK, FileOut(lock.read_bytes(), 0o644, "Spec Kit pin"))
    else:
        errors.append(f"{LOCK} is missing in core")
    return result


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
            fragment = core / STACKS / name / "sections" / doc
            if not fragment.is_file():
                result.errors.append(f"{STACKS / name / 'sections' / doc} is missing")
                continue
            body = fragment.read_text(encoding="utf-8").strip("\n")
            text += f"\n## Stack {name} (`{directory}/`)\n\n{body}\n"
        base.content = text.encode("utf-8")


def subprocess_runner(cmd: list[str], cwd: Path) -> None:
    done = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if done.returncode != 0:
        tail = (done.stdout[-1500:] + "\n" + done.stderr[-1500:]).strip()
        raise RuntimeError(f"{' '.join(cmd[:4])} … failed:\n{tail}")


def install_speckit(core: Path, target: Path, run: Runner) -> None:
    """Spec Kit at core's pin with the core extensions (verified: writes only `.specify/`
    and `.claude/skills/speckit-*`, works in an empty directory)."""
    lock = json.loads((core / LOCK).read_text(encoding="utf-8"))
    source = f"git+{lock['source']}.git@{lock['commit']}"
    integration = lock["integrations"][0]
    run(["uvx", "--from", source, "specify", "init", "--here", "--integration", integration,
         "--script", lock["script"], "--non-interactive", "--ignore-agent-tools"], target)
    for ext in lock.get("extensions", []):
        run(["uvx", "--from", source, "specify", "extension", "add", "--dev", str(core / ext["source"])], target)


def init(core: Path, request: Request, run: Runner = subprocess_runner) -> list[str]:
    """Create the product; returns errors (empty on success)."""
    result = plan(core, request)
    if result.errors:
        return result.errors
    target = request.target
    target.mkdir(parents=True, exist_ok=True)
    try:
        if not request.skip_speckit:
            install_speckit(core, target, run)
        for rel, out in sorted(result.files.items()):
            path = target / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(out.content)
            path.chmod(out.mode)
        synced = sync(core, target)
        if synced.errors:
            return [f"factory sync: {error}" for error in synced.errors]
        run(["git", "init", "--quiet", "-b", "develop"], target)
        run(["git", "config", "core.hooksPath", "scripts/hooks"], target)
    except (RuntimeError, OSError) as exc:
        return [f"{exc}", f"{target} is incomplete: remove it and run init again"]
    return []
