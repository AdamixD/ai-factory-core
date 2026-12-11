"""Spec Kit layers of a product in product sync (spec 199 FR-002, FR-007; constitution IV, ADR-0027).

Sync installs Spec Kit at core's pin, with the extensions, presets and bundles init uses,
into a temporary directory through init's installer, then replaces the product's Spec Kit
paths with that install; `--check` compares them instead. Hand-edited Spec Kit files are
replaced, never reported as conflicts; the product's constitution and its template overrides
are product-owned and never touched. JSON install timestamps are ignored, as in core's
`scripts/ci/check_speckit_drift.py`, so a repeated sync changes nothing.
"""

from __future__ import annotations

import fnmatch
import hashlib
import json
import os
import shutil
import subprocess
from pathlib import Path

from .init import LOCK, Runner, install_speckit

# One definition of the Spec Kit paths (plan I2); `scripts/ci/sync_exemption.py` holds an
# equal constant (a generator test keeps them equal). A pattern ending in `/**` matches
# everything below it; patterns are matched with `fnmatch` like the helper does.
SPECKIT_PATHS = {
    "include": (".specify/**", ".claude/skills/speckit-*/**", ".github/skills/speckit-*/**"),
    "exclude": (".specify/memory/constitution.md", ".specify/templates/overrides/**"),
}
# The skills directories of Spec Kit's integrations (`claude`, `copilot`), below which
# `speckit-*` belongs to the install.
SKILLS_DIRS = (".claude/skills", ".github/skills")
IGNORED_PARTS = {".cache"}  # catalog downloads of `specify extension search/add <name>`
MACHINE_LOCAL = {".specify/feature.json"}  # Spec Kit's active-feature pointer, git-ignored in products
VOLATILE_JSON_KEYS = {"installed_at", "updated_at"}


def _matches(rel: str, pattern: str) -> bool:
    return fnmatch.fnmatchcase(rel, pattern[:-2] + "*" if pattern.endswith("/**") else pattern)


def is_speckit(rel: str) -> bool:
    """Whether a product path belongs to the Spec Kit install that sync replaces."""
    if IGNORED_PARTS.intersection(rel.split("/")):
        return False
    return (any(_matches(rel, p) for p in SPECKIT_PATHS["include"])
            and not any(_matches(rel, p) for p in SPECKIT_PATHS["exclude"]))


def ignored(root: Path) -> set[str]:
    """Git-ignored files under the Spec Kit paths of a git work tree `root` (OS and editor files):
    sync neither replaces, removes nor compares them."""
    if not (root / ".git").exists():
        return set()
    done = subprocess.run(["git", "ls-files", "-z", "--others", "--ignored", "--exclude-standard", "--", ".specify", *SKILLS_DIRS],
                          cwd=root, capture_output=True, text=True)
    return set(done.stdout.split("\0")) - {""} if done.returncode == 0 else set()


def owned(root: Path) -> dict[str, Path]:
    """Spec Kit files present under `root`, by POSIX path, without git-ignored and machine-local ones.
    Symbolic links are never followed (#268 R5-2): a linked base (`.specify`,
    `.claude/skills/speckit-*`, `.github/skills/speckit-*`) is recorded as the link itself, so it
    never equals an install of directories, and a linked `.claude`, `.github` or skills directory
    hides its skills (reported missing)."""
    found: dict[str, Path] = {}
    skip = ignored(root) | MACHINE_LOCAL
    bases = [root / ".specify"]
    for rel in SKILLS_DIRS:
        skills = root / rel
        if not (skills.parent.is_symlink() or skills.is_symlink()):
            bases += sorted(skills.glob("speckit-*"))
    for base in bases:
        if base.is_symlink():
            found[base.relative_to(root).as_posix()] = base
            continue
        if not base.is_dir():
            continue
        for path in sorted(base.rglob("*")):
            rel = path.relative_to(root).as_posix()
            if (path.is_file() or path.is_symlink()) and is_speckit(rel) and rel not in skip:
                found[rel] = path
    return found


def linked_parents(product: Path, installed: Path) -> list[str]:
    """Directories under `product` that are symbolic links and hold a path of the install:
    writing there would write through the link, possibly outside the product (#268 R4-6)."""
    linked: set[str] = set()
    for rel in owned(installed):
        parent = Path(rel).parent
        while parent != Path("."):
            if (product / parent).is_symlink():
                linked.add(parent.as_posix())
            parent = parent.parent
    return sorted(linked)


def refuse_linked_parents(product: Path, installed: Path) -> None:
    """Raise ValueError when a Spec Kit directory of the product is a symbolic link."""
    linked = linked_parents(product, installed)
    if linked:
        raise ValueError(f"Spec Kit directories are symbolic links: {', '.join(linked)} "
                         "(replace each by a directory; sync writes only inside the product)")


def _strip_volatile(value):
    if isinstance(value, dict):
        return {k: _strip_volatile(v) for k, v in value.items() if k not in VOLATILE_JSON_KEYS}
    if isinstance(value, list):
        return [_strip_volatile(v) for v in value]
    return value


def content_hash(path: Path) -> str:
    """Hash for comparison with a fresh install; JSON install timestamps are ignored."""
    data = path.read_bytes()
    if path.suffix == ".json" or path.name == ".registry":  # .registry is JSON
        try:
            data = json.dumps(_strip_volatile(json.loads(data)), sort_keys=True).encode()
        except (json.JSONDecodeError, UnicodeDecodeError):
            pass
    return hashlib.sha256(data).hexdigest()


def same(ours: Path, theirs: Path) -> str | None:
    """None when equal, else differs or mode differs. Spec Kit installs some files as relative
    symbolic links (`specify extension add --dev` links the extension's skills): a link equals
    a link with the same target; a link never equals a regular file."""
    if ours.is_symlink() or theirs.is_symlink():
        equal = ours.is_symlink() and theirs.is_symlink() and os.readlink(ours) == os.readlink(theirs)
        return None if equal else "differs"
    if content_hash(ours) != content_hash(theirs):
        return "differs"
    return None if mode(ours) == mode(theirs) else "mode differs"


def mode(path: Path) -> bool:
    """Whether the file is executable: the only permission git records (umask differences do not count)."""
    return bool(path.lstat().st_mode & 0o111)


def excluded(core: Path) -> set[str]:
    """Files the pin excludes from drift (`owned_files_excluded_from_drift`): sync writes them
    only when missing and does not compare them."""
    try:
        lock = json.loads((core / LOCK).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"{LOCK}: unreadable ({exc})") from exc
    return set(lock.get("owned_files_excluded_from_drift", [])) if isinstance(lock, dict) else set()


def fresh(core: Path, into: Path, run: Runner, presets: list[dict], bundles: list[dict],
          agents: tuple[str, ...]) -> None:
    """Install Spec Kit at core's pin into the empty directory `into` (init's installer), with the
    integrations of the product's `agents` (spec 462)."""
    into.mkdir(parents=True, exist_ok=True)
    install_speckit(core, into, run, presets, bundles, agents)


def compare(product: Path, installed: Path, skip: set[str]) -> list[tuple[str, str]]:
    """(path, differs|missing|not installed by Spec Kit) for every Spec Kit path that does not match."""
    ours, theirs = owned(product), owned(installed)
    found: list[tuple[str, str]] = []
    for rel in sorted(set(ours) | set(theirs)):
        if rel in skip:
            continue
        if rel not in ours:
            found.append((rel, "missing"))
        elif rel not in theirs:
            found.append((rel, "not installed by Spec Kit"))
        elif (what := same(ours[rel], theirs[rel])) is not None:
            found.append((rel, what))
    return found


def apply(product: Path, installed: Path, skip: set[str]) -> tuple[list[str], list[str]]:
    """Replace the product's Spec Kit paths with the install; returns (changed, removed).
    Raises ValueError, before writing anything, when a Spec Kit directory is a symbolic link."""
    refuse_linked_parents(product, installed)
    ours, theirs = owned(product), owned(installed)
    changed: list[str] = []
    removed: list[str] = []
    for rel, source in sorted(theirs.items()):
        if rel in ours and (rel in skip or same(ours[rel], source) is None):
            continue
        target = product / rel
        if target.is_symlink() or target.exists():
            target.unlink()
        target.parent.mkdir(parents=True, exist_ok=True)
        if source.is_symlink():
            target.symlink_to(os.readlink(source))  # relative, as Spec Kit wrote it
        else:
            shutil.copyfile(source, target)
            target.chmod(source.stat().st_mode & 0o777)
        changed.append(rel)
    for rel in sorted(set(ours) - set(theirs) - skip):
        remove(product, rel)
        removed.append(rel)
    return changed, removed


def remove(root: Path, rel: str) -> None:
    """Remove a file and the directories it leaves empty, up to `root`."""
    path = root / rel
    path.unlink()
    parent = path.parent
    while parent != root and root in parent.parents and not any(parent.iterdir()):
        parent.rmdir()
        parent = parent.parent
