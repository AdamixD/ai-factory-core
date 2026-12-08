"""Product sync: re-apply ai-factory-core to a product from a release tag (spec 199, US-13).

Implements ADR-0005 (one update channel), ADR-0013 (local edits are never overwritten),
ADR-0020 (the manifest and the generated `AGENTS.md` block), ADR-0021 (command, source
revision, protection), ADR-0060 (the Release guard) and ADR-0064 (the sync branch).

What sync owns in a product (spec FR-001): the `managed:` files of the common layer and of the
product's stacks, each stack's UI catalogue with `.factory/ui.lock.json`, the Spec Kit pin
`.factory/speckit.lock.json`, the generated outputs of `factory.build()`, the block of
`AGENTS.md` between `BEGIN` and `END` (from `stacks/common/agents-block.md`) and the Spec Kit
paths (`speckit.py`). Never a template, glue or sections file, the constitution,
`.specify/templates/overrides/` or `.factory/local/`.

Files (plan I2):
- `.factory/manifest.json` `{schema: 1, core: {tag, commit}, files: {path: sha256}}` – every
  path sync writes outside the Spec Kit paths (for `AGENTS.md`, the hash of the block), not
  the profile migration, the manifest or the lock. It is the base of conflict detection.
- `.factory/factory.lock` `{schema: 1, core: {repository, tag, commit}}` – kept minimal on
  purpose: US-03 (adding a stack) and US-17 (release assets) extend it, so readers ignore keys
  they do not know. `tag` is null for `--unreleased` and for init from an untagged core.

Conflict rule per path: without an old manifest every file is adopted (written); a file
missing on disk, equal to its old manifest hash or already equal to the new content is
written, and so is a managed file whose disk content is one its `adopts:` lists (an earlier
core-shipped content, spec 303); otherwise it is a conflict – kept, its old hash stays in the manifest, and the
command and `--check` fail. A path of the old manifest that core no longer produces is
removed when unchanged and a conflict when changed.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from . import build, data_model, speckit
from .init import AGENTS_BLOCK, Request, Runner, core_commit, layers, subprocess_runner
from .profile import PROFILE, read_yaml

MANIFEST = ".factory/manifest.json"
CORE_LOCK = ".factory/factory.lock"
AGENTS = "AGENTS.md"
BEGIN = "<!-- AI-FACTORY:BEGIN -->"
END = "<!-- AI-FACTORY:END -->"
LOCAL = ".factory/local/"  # product-local layer (ADR-0013): never touched
SYNCED_LAYERS = ("managed ", "catalogue ")  # layers of init.layers() that sync re-applies
PIN_LAYER = "Spec Kit pin"
RELEASE_TAG = re.compile(r"v(\d+)\.(\d+)\.(\d+)")
GITHUB = re.compile(r"^(?:https://github\.com/|git@github\.com:|ssh://git@github\.com/)([^/\s]+)/([^/\s]+?)(?:\.git)?/?$")
ISSUE_TITLE = "Sync ai-factory-core {tag}"
BRANCH = "sync/{issue}-core-{tag}"  # ADR-0064 refines ADR-0021's sync/core-vX.Y.Z
SUBJECT = "chore: #{issue} sync ai-factory-core {tag}"
RUNBOOK = "docs/runbooks/product-sync.md"
CATALOGUE_CHECK = "scripts/ci/check_catalogue_changes.py"
EXEMPTION_HELPER = "scripts/ci/sync_exemption.py"
# GR-SEC-002 (CI `Secrets`, scripts/ci/check_env_files.py): `.gitignore` is the product's, so sync
# only names the missing rules; writing it would end the sync exemption (ADR-0064, spec 327).
ENV_RULES = "`.gitignore`: add `.env`, `.env.*` and `!.env.example` (GR-SEC-002, CI `Secrets`)"
OK, FAILED, REFUSED, USAGE = 0, 1, 2, 64
MALFORMED = "malformed"
SYMLINK = "symlink"  # a managed path that is a symbolic link never equals core's file

Shell = Callable[[list[str], Path], "subprocess.CompletedProcess[str]"]


def subprocess_shell(cmd: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    try:
        return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    except FileNotFoundError as exc:
        return subprocess.CompletedProcess(cmd, 127, "", str(exc))


class Refused(Exception):
    """Sync stops and names the reason (exit 2): the guard, the product's git state, push or gh."""


def sha256(data: bytes | str) -> str:
    return hashlib.sha256(data.encode("utf-8") if isinstance(data, str) else data).hexdigest()


def parse(done: subprocess.CompletedProcess[str], step: str, default: str):
    """JSON output of a command, or a refusal naming the step."""
    try:
        return json.loads(done.stdout or default)
    except json.JSONDecodeError:
        raise Refused(f"{step}: unexpected output {done.stdout.strip()[:200]!r}") from None


def dump(data: dict) -> bytes:
    return (json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


# --- the AGENTS.md block ---------------------------------------------------------------

def render_block(core: Path) -> str:
    body = (core / AGENTS_BLOCK).read_text(encoding="utf-8").strip("\n")
    return f"{BEGIN}\n{body}\n{END}"


def current_block(text: str) -> str | None:
    """The block from BEGIN to END inclusive, None without markers; ValueError when malformed."""
    begins = re.findall(rf"^{re.escape(BEGIN)}$", text, re.MULTILINE)
    ends = re.findall(rf"^{re.escape(END)}$", text, re.MULTILINE)
    if not begins and not ends:
        return None
    match = re.search(rf"^{re.escape(BEGIN)}$.*?^{re.escape(END)}$", text, re.MULTILINE | re.DOTALL)
    if len(begins) != 1 or len(ends) != 1 or match is None:
        raise ValueError(f"{AGENTS}: the markers {BEGIN} and {END} must appear once each, in this order")
    return match.group(0)


def with_block(text: str | None, block: str) -> str:
    """`text` with its block replaced, or the block appended after one blank line."""
    if text is None or not text.strip():
        return block + "\n"
    found = current_block(text)
    if found is None:
        return text.rstrip("\n") + "\n\n" + block + "\n"
    return text.replace(found, block, 1)


# --- what core produces for this product ------------------------------------------------

@dataclass
class Wanted:
    content: bytes
    mode: int | None  # permission bits of a core file; None for generated output
    adopts: tuple[str, ...] = ()  # earlier core-shipped contents sync replaces without a conflict


@dataclass
class Expected:
    files: dict[str, Wanted] = field(default_factory=dict)  # manifest files except AGENTS.md
    block: str = ""
    profile: bytes | None = None  # the profile migration (ADR-0047): written, not in the manifest
    orphans: set[str] = field(default_factory=set)  # generated files on disk without a source
    presets: list[dict] = field(default_factory=list)
    bundles: list[dict] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    def hashes(self) -> dict[str, str]:
        found = {rel: sha256(out.content) for rel, out in self.files.items()}
        found[AGENTS] = sha256(self.block)
        return dict(sorted(found.items()))


def expected(core: Path, product: Path) -> Expected:
    """Every file sync writes into `product` from the core checkout `core`."""
    result = Expected()
    errors = result.errors
    profile = read_yaml(product, PROFILE, errors)
    if errors:
        return result
    if profile.get("kind") != "product":
        errors.append(f"{PROFILE}: kind is not product – product sync runs on a repository made by factory init")
        return result
    stacks = profile.get("stacks") or []
    request = Request(str(profile.get("product")), tuple(s for s in stacks if isinstance(s, str)), product, skip_speckit=True)
    plan = layers(core, request)
    errors += plan.errors
    result.presets, result.bundles = plan.presets, plan.bundles
    for rel, out in plan.files.items():
        if out.layer.startswith(SYNCED_LAYERS) or out.layer == PIN_LAYER:
            result.files[rel] = Wanted(out.content, out.mode, out.adopts)
    generated, existing, found = build(core, product)
    errors += [e for e in found if e not in errors]
    result.profile = generated.pop(PROFILE.as_posix(), None)
    for rel, content in generated.items():
        if rel in result.files:
            errors.append(f"{rel}: produced by both {plan.files[rel].layer} and the generator")
        result.files[rel] = Wanted(content, None)
    result.orphans = existing - set(generated)
    for rel in result.files:
        if rel.startswith(LOCAL) or rel in (AGENTS, MANIFEST, CORE_LOCK) or speckit.is_speckit(rel):
            errors.append(f"{rel}: core must not write it in product sync (ADR-0013, spec 199 FR-001)")
    if (core / AGENTS_BLOCK).is_file():
        result.block = render_block(core)
    return result


# --- core checkout: repository, tags, guard ---------------------------------------------

@dataclass(frozen=True)
class Source:
    tag: str | None
    commit: str
    repository: str
    release: str | None = None  # URL of the GitHub Release


def git(shell: Shell, cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return shell(["git", *args], cwd)


def repository(core: Path, shell: Shell = subprocess_shell) -> tuple[str | None, str]:
    """(`owner/name` of core's GitHub origin or None, the raw origin URL or "unknown")."""
    done = git(shell, core, "config", "--get", "remote.origin.url")  # not get-url: no insteadOf rewrite
    url = done.stdout.strip() if done.returncode == 0 else ""
    match = GITHUB.match(url)
    return (f"{match.group(1)}/{match.group(2)}" if match else None), (url or "unknown")


def release_tags(core: Path, shell: Shell = subprocess_shell, *, annotated: bool = True) -> list[str]:
    """Tags `vX.Y.Z` at core's HEAD (annotated ones only by default), highest first."""
    done = git(shell, core, "tag", "--points-at", "HEAD")
    tags = [t for t in done.stdout.split() if RELEASE_TAG.fullmatch(t)] if done.returncode == 0 else []
    if annotated:
        tags = [t for t in tags if git(shell, core, "cat-file", "-t", f"refs/tags/{t}").stdout.strip() == "tag"]
    return sorted(tags, key=lambda t: tuple(int(n) for n in RELEASE_TAG.fullmatch(t).groups()), reverse=True)


def guard(core: Path, shell: Shell) -> Source:
    """Only an annotated tag vX.Y.Z reachable from origin/main with a published Release (ADR-0060)."""
    commit = core_commit(core)
    owner_name, url = repository(core, shell)
    tags = release_tags(core, shell, annotated=False)
    if not tags:
        raise Refused(f"core HEAD {commit[:12]} is not at a release tag vX.Y.Z: product sync runs only from a published "
                      "release (ADR-0021) – check out the tag, or use --unreleased for a fixture product")
    annotated = release_tags(core, shell)
    if not annotated:
        raise Refused(f"{tags[0]} is a lightweight tag: a release tag is annotated (ADR-0060)")
    tag = annotated[0]
    if owner_name is None:
        raise Refused(f"core's origin {url!r} is not a GitHub repository: the Release of {tag} cannot be checked")
    fetched = git(shell, core, "fetch", "--quiet", "origin", "main")
    if fetched.returncode != 0:
        raise Refused(f"cannot fetch origin/main of core: {fetched.stderr.strip()}")
    dirty = git(shell, core, "status", "--porcelain")
    if dirty.returncode != 0 or dirty.stdout.strip():
        raise Refused(f"the core working tree is not clean: sync writes what the checkout holds, so it must be exactly {tag}")
    if git(shell, core, "merge-base", "--is-ancestor", "HEAD", "origin/main").returncode != 0:
        raise Refused(f"{tag} is not reachable from origin/main: a release is tagged on main (ADR-0060)")
    remote = git(shell, core, "ls-remote", "origin", f"refs/tags/{tag}")
    local = git(shell, core, "rev-parse", f"refs/tags/{tag}").stdout.strip()
    if remote.returncode != 0 or remote.stdout.split()[:1] != [local]:
        raise Refused(f"{tag} differs from the tag on origin (or origin has none): fetch the release tag and check it out")
    done = shell(["gh", "release", "view", tag, "--repo", owner_name, "--json", "isDraft,url"], core)
    if done.returncode != 0:
        reason = (done.stderr.strip().splitlines() or ["no output"])[0]
        raise Refused(f"no GitHub Release {tag} in {owner_name}: publish the Release first (ADR-0060; gh: {reason})")
    release = parse(done, "gh release view", "{}")
    if not isinstance(release, dict):
        raise Refused(f"gh release view: unexpected output {done.stdout.strip()[:200]!r}")
    if release.get("isDraft"):
        raise Refused(f"GitHub Release {tag} is a draft (unpublished, ADR-0060): publish it before syncing products")
    return Source(tag, commit, owner_name, release.get("url"))


def unreleased(core: Path, shell: Shell) -> Source:
    owner_name, url = repository(core, shell)
    return Source(None, core_commit(core), owner_name or url)


def render_manifest(source: Source, files: dict[str, str]) -> bytes:
    return dump({"schema": 1, "core": {"tag": source.tag, "commit": source.commit}, "files": dict(sorted(files.items()))})


def render_core_lock(source: Source) -> bytes:
    return dump({"schema": 1, "core": {"repository": source.repository, "tag": source.tag, "commit": source.commit}})


def record(core: Path, product: Path, shell: Shell = subprocess_shell) -> list[str]:
    """For `factory init`: insert the block and write the manifest and the lock of what init wrote.

    The tag is the annotated release tag at core's HEAD, else null. This is the starting point
    later stories extend (US-03 adds a stack, US-17 release assets in the lock).
    """
    exp = expected(core, product)
    if exp.errors:
        return exp.errors
    tags = release_tags(core, shell)
    owner_name, url = repository(core, shell)
    source = Source(tags[0] if tags else None, core_commit(core), owner_name or url)
    path = product / AGENTS
    try:
        text = with_block(path.read_text(encoding="utf-8") if path.is_file() else None, exp.block)
    except ValueError as exc:
        return [str(exc)]
    path.write_text(text, encoding="utf-8")
    (product / MANIFEST).parent.mkdir(parents=True, exist_ok=True)
    (product / MANIFEST).write_bytes(render_manifest(source, exp.hashes()))
    (product / CORE_LOCK).write_bytes(render_core_lock(source))
    return []


# --- sync and check ---------------------------------------------------------------------

@dataclass
class Report:
    source: Source
    changed: list[str] = field(default_factory=list)
    adopted: list[str] = field(default_factory=list)
    removed: list[str] = field(default_factory=list)
    conflicts: list[tuple[str, str]] = field(default_factory=list)  # (path, reason)
    required: list[str] = field(default_factory=list)  # product changes sync never makes (#299)

    @property
    def touched(self) -> list[str]:
        return sorted(set(self.changed + self.adopted + self.removed))

    @property
    def version(self) -> str:
        return self.source.tag or f"{self.source.commit[:12]} (unreleased)"


class ProductSync:
    def __init__(self, core: Path, product: Path, *, unreleased: bool = False, skip_speckit: bool = False,
                 shell: Shell = subprocess_shell, speckit_runner: Runner = subprocess_runner,
                 out: Callable[[str], None] = print) -> None:
        self.core, self.product = core, product
        self.unreleased, self.skip_speckit = unreleased, skip_speckit
        self.shell, self.speckit_runner, self.out = shell, speckit_runner, out

    # helpers
    def git(self, *args: str) -> subprocess.CompletedProcess[str]:
        return git(self.shell, self.product, *args)

    def gh(self, *args: str) -> subprocess.CompletedProcess[str]:
        return self.shell(["gh", *args], self.product)

    def load(self, rel: str) -> dict | None:
        path = self.product / rel
        if not path.is_file():
            return None
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            raise ValueError(f"{rel}: not valid JSON ({exc})") from exc
        if not isinstance(data, dict):
            raise ValueError(f"{rel}: not a JSON object")
        return data

    def disk_hash(self, rel: str) -> str | None:
        path = self.product / rel
        if path.is_symlink():
            return SYMLINK
        if not path.is_file():
            return None
        if rel != AGENTS:
            return sha256(path.read_bytes())
        try:
            block = current_block(path.read_text(encoding="utf-8"))
        except ValueError:
            return MALFORMED
        return None if block is None else sha256(block)

    def source(self) -> Source:
        return unreleased(self.core, self.shell) if self.unreleased else guard(self.core, self.shell)

    def invalid(self, errors: list[str]) -> int:
        self.out("[FAIL] product sync: invalid sources")
        for error in errors:
            self.out(f"  - {error}")
        return FAILED

    def install_speckit(self, exp: Expected, into: Path) -> None:
        try:
            speckit.fresh(self.core, into, self.speckit_runner, exp.presets, exp.bundles)
        except (RuntimeError, OSError, KeyError, json.JSONDecodeError) as exc:
            raise Refused(f"Spec Kit install at core's pin failed: {exc}") from exc

    def excluded(self) -> set[str]:
        try:
            return speckit.excluded(self.core)
        except ValueError as exc:
            raise Refused(str(exc)) from exc

    # writing
    def write(self, rel: str, out: Wanted) -> bool:
        path = self.product / rel
        if path.is_symlink():
            path.unlink()
        changed = not path.is_file() or path.read_bytes() != out.content
        if changed:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(out.content)
        if out.mode is not None and path.stat().st_mode & 0o777 != out.mode:
            path.chmod(out.mode)
            changed = True
        return changed

    def write_agents(self, block: str) -> bool:
        path = self.product / AGENTS
        old = path.read_text(encoding="utf-8") if path.is_file() else None
        new = with_block(old, block)
        if new == old:
            return False
        path.write_text(new, encoding="utf-8")
        return True

    def apply(self, source: Source) -> Report | None:
        """Write everything core produces, keeping conflicts; None on invalid sources (reported)."""
        exp = expected(self.core, self.product)
        if exp.errors:
            self.invalid(exp.errors)
            return None
        try:
            old = self.load(MANIFEST)
        except ValueError as exc:
            self.invalid([str(exc)])
            return None
        recorded: dict[str, str] | None = old.get("files") if old is not None else None
        if old is not None and not isinstance(recorded, dict):
            self.invalid([f"{MANIFEST}: files must be an object"])
            return None
        report = Report(source)
        with tempfile.TemporaryDirectory(prefix="factory-speckit-") as tmp:
            installed = Path(tmp) / "speckit"
            if not self.skip_speckit:
                self.install_speckit(exp, installed)  # before anything is written
                try:
                    speckit.refuse_linked_parents(self.product, installed)
                except ValueError as exc:
                    raise Refused(str(exc)) from exc
            wanted = exp.hashes()
            manifest: dict[str, str] = {}
            for rel, new in wanted.items():
                disk = self.disk_hash(rel)
                adopted = exp.files[rel].adopts if rel in exp.files else ()
                keep = recorded is not None and disk is not None and disk not in (recorded.get(rel), new, *adopted)
                if not keep:
                    try:
                        written = self.write_agents(exp.block) if rel == AGENTS else self.write(rel, exp.files[rel])
                    except ValueError:  # malformed block markers
                        keep = True
                if keep:
                    known = recorded is not None and rel in recorded
                    report.conflicts.append((rel, "changed locally" if known else "exists and is not from core"))
                    if known:
                        manifest[rel] = recorded[rel]
                    continue
                manifest[rel] = new
                if recorded is None:
                    report.adopted.append(rel)
                elif written:
                    report.changed.append(rel)
            for rel in sorted(set(recorded or {}) - set(wanted)):
                disk = self.disk_hash(rel)
                if disk is None:
                    continue
                if disk == recorded[rel]:
                    speckit.remove(self.product, rel)
                    report.removed.append(rel)
                else:
                    report.conflicts.append((rel, "dropped by core and changed locally"))
                    manifest[rel] = recorded[rel]
            for rel in sorted(exp.orphans - set(recorded or {}) - set(wanted)):
                speckit.remove(self.product, rel)  # generated output without a source
                report.removed.append(rel)
            if exp.profile is not None and self.write(PROFILE.as_posix(), Wanted(exp.profile, None)):
                report.changed.append(PROFILE.as_posix())
            if not self.skip_speckit:
                changed, removed = speckit.apply(self.product, installed, self.excluded())
                report.changed += changed
                report.removed += removed
        data_model.regenerate(self.product, self.shell, report)  # the package of docs/data-model.md (ADR-0068)
        for rel, content in ((MANIFEST, render_manifest(source, manifest)), (CORE_LOCK, render_core_lock(source))):
            if self.write(rel, Wanted(content, None)):
                report.changed.append(rel)
        report.required = self.required_changes()
        return report

    def required_changes(self) -> list[str]:
        """Changes to product-owned files that the product's CI needs and sync never makes (#299)."""
        ignored = self.git("check-ignore", "-q", "--no-index", ".env").returncode == 0  # as check_env_files.py
        return [] if ignored else [ENV_RULES]

    def print_report(self, report: Report) -> None:
        for kind, paths in (("changed", report.changed), ("adopted", report.adopted), ("removed", report.removed)):
            for rel in paths:
                self.out(f"  {kind} {rel}")
        for rel, reason in report.conflicts:
            self.out(f"  conflict {rel} ({reason})")
        status = "[FAIL]" if report.conflicts else "[ok]"
        self.out(f"{status} product sync {report.version} ({len(report.touched)} change(s), {len(report.conflicts)} conflict(s))")
        if report.conflicts:
            self.out(f"  resolve each conflict ({RUNBOOK}): take core's version, or request the change in core")
        for change in report.required:
            self.out(f"  required product change: {change}")
        if report.required:
            self.out(f"  make it in a separate product pull request before the sync merges (ai-factory-core {RUNBOOK})")

    def sync(self) -> int:
        report = self.apply(self.source())
        if report is None:
            return FAILED
        self.print_report(report)
        return FAILED if report.conflicts else OK

    def check_source(self, lock: dict | None) -> tuple[Source, list[tuple[str, str]]]:
        """The source the product's lock must name: core HEAD at the lock's tag (or unreleased)."""
        if self.unreleased:
            return unreleased(self.core, self.shell), []
        owner_name, url = repository(self.core, self.shell)
        tags = release_tags(self.core, self.shell, annotated=False)  # a checkout may keep only the peeled tag
        named = ((lock or {}).get("core") or {}).get("tag")
        source = Source(named if named in tags else (tags[0] if tags else None), core_commit(self.core), owner_name or url)
        if lock is None or named in tags:
            return source, []
        return source, [(CORE_LOCK, f"names {named or 'no tag'}, the core checkout is at {', '.join(tags) or 'no release tag'}")]

    def check(self) -> int:
        """Compare the product with a fresh regeneration; writes nothing (spec FR-007)."""
        exp = expected(self.core, self.product)
        if exp.errors:
            return self.invalid(exp.errors)
        try:
            old, lock = self.load(MANIFEST), self.load(CORE_LOCK)
        except ValueError as exc:
            return self.invalid([str(exc)])
        recorded = (old or {}).get("files") or {}
        source, diffs = self.check_source(lock)
        wanted = exp.hashes()
        for rel, new in wanted.items():
            disk = self.disk_hash(rel)
            if disk == new:
                mode = exp.files[rel].mode if rel in exp.files else None
                if mode is not None and bool((self.product / rel).stat().st_mode & 0o111) != bool(mode & 0o111):  # git's bit only
                    diffs.append((rel, "mode differs"))
                if old is not None and recorded.get(rel) != new:
                    diffs.append((rel, "not regenerated"))  # the manifest does not record the regenerated file
            elif disk is None:
                diffs.append((rel, "missing"))
            elif rel in recorded and disk != recorded[rel]:
                diffs.append((rel, "conflict"))
            else:
                diffs.append((rel, "differs"))
        for rel in sorted(set(recorded) - set(wanted)):
            disk = self.disk_hash(rel)
            if disk is not None:
                diffs.append((rel, "conflict" if disk != recorded[rel] else "not regenerated"))
        for rel in sorted(exp.orphans - set(recorded) - set(wanted)):
            diffs.append((rel, "not regenerated"))
        if exp.profile is not None:
            diffs.append((PROFILE.as_posix(), "differs"))  # the profile still has the old `ui:` line
        for rel, content in ((MANIFEST, render_manifest(source, wanted)), (CORE_LOCK, render_core_lock(source))):
            path = self.product / rel
            if any(d[0] == rel for d in diffs):
                continue
            if not path.is_file():
                diffs.append((rel, "missing"))
            elif path.read_bytes() != content:
                diffs.append((rel, "differs"))
        if not self.skip_speckit:
            with tempfile.TemporaryDirectory(prefix="factory-speckit-") as tmp:
                installed = Path(tmp) / "speckit"
                self.install_speckit(exp, installed)
                diffs += speckit.compare(self.product, installed, self.excluded())
        version = source.tag or f"{source.commit[:12]} (unreleased)"
        if diffs:
            self.out(f"[FAIL] product differs from ai-factory-core {version} – run product sync ({RUNBOOK})")
            for rel, what in diffs:
                self.out(f"  {rel}: {what}")
            return FAILED
        self.out(f"[ok] product matches ai-factory-core {version}")
        return OK

    # pull request
    def restore(self, original: tuple[str, ...]) -> None:
        """Switch back to the branch (or detached commit) the product was on; Refused when git fails."""
        done = self.git("switch", "--quiet", *original)
        if done.returncode != 0:
            raise Refused(f"cannot switch the product back to {original[-1]}: {done.stderr.strip()}")

    def rollback(self, original: tuple[str, ...]) -> list[str]:
        """Drop what sync wrote and switch back; returns what failed. The tree had no untracked or
        changed files before (checked), so a hard reset and `git clean` without `-x` (ignored files
        stay) remove exactly sync's writes."""
        problems: list[str] = []
        for step in (("reset", "--quiet", "--hard"), ("clean", "-fdq")):
            done = self.git(*step)
            if done.returncode != 0:
                problems.append(f"git {step[0]}: {done.stderr.strip()}")
        try:
            self.restore(original)
        except Refused as exc:
            problems.append(str(exc))
        return problems

    def stage(self, paths: list[str]) -> None:
        """`git add` the written and removed paths; a removed path git never tracked is left out."""
        if not paths:
            return
        tracked = set(self.git("ls-files", "-z", "--", *paths).stdout.split("\0"))
        paths = [rel for rel in paths if (self.product / rel).exists() or (self.product / rel).is_symlink() or rel in tracked]
        if not paths:
            return
        done = self.git("add", "-A", "--", *paths)
        if done.returncode != 0:
            raise Refused(f"git add failed (is a synced path git-ignored in the product?): {done.stderr.strip()}")

    def issue(self, source: Source) -> int:
        """The product issue `Sync ai-factory-core vX.Y.Z`: reused by its exact title, else created."""
        title = ISSUE_TITLE.format(tag=source.tag)
        done = self.gh("issue", "list", "--search", f'"{title}" in:title', "--state", "all", "--json", "number,title", "--limit", "100")
        if done.returncode != 0:
            raise Refused(f"gh issue list failed: {done.stderr.strip()}")
        issues = parse(done, "gh issue list", "[]")
        try:
            found = sorted(int(i["number"]) for i in issues if i.get("title") == title)
        except (TypeError, KeyError, AttributeError, ValueError):
            raise Refused(f"gh issue list: unexpected output {done.stdout.strip()[:200]!r}") from None
        if found:
            return found[0]
        body = f"Sync the product with ai-factory-core {source.tag}: {source.release}\n\nOpened by `factory sync --pr` (ai-factory-core ADR-0021, ADR-0064)."
        create = ["issue", "create", "--title", title, "--body", body]
        done = self.gh(*create, "--type", "Task")
        if done.returncode != 0:  # the owner has no issue types (core docs/runbooks/issue-types.md)
            done = self.gh(*create)
        match = re.search(r"/issues/(\d+)\s*$", done.stdout.strip())
        if done.returncode != 0 or match is None:
            raise Refused(f"gh issue create failed: {done.stderr.strip() or done.stdout.strip()}")
        return int(match.group(1))

    def base_has(self, rel: str) -> bool:
        return self.git("cat-file", "-e", f"origin/develop:{rel}").returncode == 0

    def body(self, report: Report, issue: int) -> str:
        tag = report.source.tag
        lines = [f"Sync with ai-factory-core {tag}: {report.source.release}", "", f"Closes #{issue}", "",
                 "Opened by `factory sync --pr` (ai-factory-core ADR-0021); the branch name carries the sync issue (ADR-0064)."]
        for title, paths in (("Changed", report.changed), ("Adopted", report.adopted), ("Removed", report.removed)):
            if paths:
                lines += ["", f"### {title} ({len(paths)})", *(f"- `{rel}`" for rel in paths)]
        if report.conflicts:
            lines += ["", f"### Conflicts ({len(report.conflicts)})", *(f"- `{rel}` – {reason}" for rel, reason in report.conflicts),
                      "", f"Resolve each conflict per `{RUNBOOK}`: take core's version, or request the change in core. "
                      "CI `Core sync` stays red until then."]
        if report.required:
            lines += ["", f"### Required product changes ({len(report.required)})", *(f"- [ ] {change}" for change in report.required),
                      "", "Sync never writes these product files (a file outside the sync would end its exemption, ADR-0064): "
                      f"make each change in a separate product pull request and merge it before this one (ai-factory-core `{RUNBOOK}`)."]
        if not self.base_has(EXEMPTION_HELPER):
            checks = "`Spec artefacts`, `Review record`" + (" and `Catalogue`" if self.base_has(CATALOGUE_CHECK) else "")
            lines += ["", f"First sync of a product created before ai-factory-core US-13: the merge base has no sync helper "
                      f"and no `Core sync` workflow, so {checks} fail. The merge train never overrides a check and nothing "
                      f"merges with red checks (GR-GIT-005): such a product has no supported sync path. Do not merge this "
                      f"pull request; open an issue in ai-factory-core first (ai-factory-core ADR-0070, `{RUNBOOK}`)."]
        return "\n".join(lines) + "\n"

    def pull_request(self) -> int:
        source = self.source()
        if self.git("status", "--porcelain").stdout.strip():
            raise Refused("the product working tree is not clean: commit or stash first")
        fetched = self.git("fetch", "--quiet", "origin", "develop")
        if fetched.returncode != 0:
            raise Refused(f"cannot fetch origin/develop of the product: {fetched.stderr.strip()}")
        branch_name = self.git("symbolic-ref", "--short", "-q", "HEAD").stdout.strip()
        original = (branch_name,) if branch_name else ("--detach", self.git("rev-parse", "HEAD").stdout.strip())
        if self.git("switch", "--quiet", "--detach", "origin/develop").returncode != 0:
            raise Refused("cannot check out origin/develop of the product")
        try:
            report = self.apply(source)
            if report is None:
                self.restore(original)
                return FAILED
            self.stage(report.touched)
            self.print_report(report)
            if self.git("diff", "--cached", "--quiet").returncode == 0:
                self.restore(original)
                self.out(f"  origin/develop already matches ai-factory-core {source.tag}: no pull request")
                return FAILED if report.conflicts else OK
            return self.publish(source, report)
        except Exception as exc:  # any failure, not only a refusal (R2-6)
            problems = self.rollback(original)
            if problems:
                raise Refused(f"{exc}; restoring the product failed too: {'; '.join(problems)}") from exc
            raise

    def publish(self, source: Source, report: Report) -> int:
        """Issue, branch, commit, push and the pull request; Refused names the failed step."""
        issue = self.issue(source)
        branch = BRANCH.format(issue=issue, tag=source.tag)
        subject = SUBJECT.format(issue=issue, tag=source.tag)
        if self.git("switch", "--quiet", "-C", branch).returncode != 0:
            raise Refused(f"cannot create the branch {branch}")
        committed = self.git("commit", "--quiet", "-m", subject, "-m",
                             f"Synced by `factory sync --pr` from ai-factory-core {source.tag} ({source.commit}).")
        if committed.returncode != 0:
            raise Refused(f"git commit failed: {committed.stderr.strip()}")
        lease = self.git("rev-parse", "-q", "--verify", f"refs/remotes/origin/{branch}").stdout.strip()
        pushed = self.git("push", "--quiet", f"--force-with-lease=refs/heads/{branch}:{lease}", "origin", f"{branch}:refs/heads/{branch}")
        if pushed.returncode != 0:
            raise Refused(f"push of {branch} failed (changed on origin since the last fetch?): {pushed.stderr.strip()}")
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as handle:
            handle.write(self.body(report, issue))
        body = Path(handle.name)
        try:
            done = self.gh("pr", "list", "--head", branch, "--state", "open", "--json", "number")
            if done.returncode != 0:
                raise Refused(f"gh pr list failed after the push: {done.stderr.strip()}; rerun sync to edit or create the pull request")
            open_prs = parse(done, "gh pr list", "[]")
            try:
                number = str(int(open_prs[0]["number"])) if open_prs else None
            except (TypeError, KeyError, IndexError, ValueError):
                raise Refused(f"gh pr list: unexpected output {done.stdout.strip()[:200]!r}") from None
            if number:
                step = ["pr", "edit", number, "--title", subject, "--body-file", str(body)]
            else:
                step = ["pr", "create", "--base", "develop", "--head", branch, "--title", subject, "--body-file", str(body)]
            done = self.gh(*step)
            if done.returncode != 0:
                raise Refused(f"gh {step[0]} {step[1]} failed after the push: {done.stderr.strip()}; "
                              "rerun sync to edit or create the pull request")
        finally:
            body.unlink()
        self.out(f"  pull request {done.stdout.strip() or '#' + str(number)} from {branch} (issue #{issue})")
        return FAILED if report.conflicts else OK

def run(core: Path, product: Path, *, check: bool = False, pr: bool = False, unreleased: bool = False,
        skip_speckit: bool = False, shell: Shell = subprocess_shell, speckit_runner: Runner = subprocess_runner,
        out: Callable[[str], None] = print) -> int:
    """Product-mode `factory sync` (plan I1): 0 done, 1 invalid/differences/conflicts, 2 refused, 64 usage."""
    if pr and (check or unreleased):
        out("[FAIL] factory sync: --pr cannot be combined with --check or --unreleased")
        return USAGE
    sync = ProductSync(core.resolve(), product.resolve(), unreleased=unreleased, skip_speckit=skip_speckit,
                       shell=shell, speckit_runner=speckit_runner, out=out)
    try:
        if check:
            return sync.check()
        return sync.pull_request() if pr else sync.sync()
    except Refused as exc:
        out(f"[FAIL] product sync refused: {exc}")
        return REFUSED
