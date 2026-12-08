"""Add a stack package to a product made by init (spec 194, US-03, FR-41; ADR-0047 rule 7).

The command writes the one-time files init would have written for the stack and a product
with the old stacks lacks (ADR-0022): the stack's `template/` in its directory, its sections
appended to `docs/tech.md` and `docs/structure.md` (ADR-0024) and the files of every glue
entry the new stacks newly enable (ADR-0047 rule 4). It then appends the stack to `stacks:`
in the profile and runs product sync's apply in-process, which brings the managed files, the
UI catalogue, the Spec Kit pin and layers, the generated files, the `AGENTS.md` block, the
manifest and `.factory/factory.lock` (spec 199). Product sync itself does not change.

Everything is checked before the first write (spec FR-002): the stack, init's validation of
the new list, collisions with product files (ADR-0013), the Release guard (ADR-0060), the
lock's tag and product sync's comparison. Nothing is committed (spec FR-005).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from .init import SECTIONS, FileOut, Request, Runner, dirty_warning, layers, section_text, subprocess_runner
from .product import CORE_LOCK, FAILED, OK, REFUSED, RUNBOOK, ProductSync, Refused, Shell, Source, subprocess_shell
from .profile import COMMON, PROFILE, load_stack, read_yaml

STACKS_LINE = re.compile(r"^stacks:[ \t]*\[([^\]\n]*)\](.*)$", re.MULTILINE)  # one-line flow list; group 2 keeps the comment


@dataclass
class Addition:
    """What the add writes before product sync's apply (spec FR-003, FR-004)."""

    files: dict[str, FileOut] = field(default_factory=dict)  # template and newly enabled glue
    sections: dict[str, str] = field(default_factory=dict)  # docs/<doc> -> new content
    profile: str = ""  # the profile with the new `stacks:` line


def stacks_line(text: str, stacks: list[str]) -> str | None:
    """`text` with its one-line `stacks: [..]` naming `stacks`, None when there is no single such line."""
    found = STACKS_LINE.findall(text)
    if len(found) != 1:
        return None
    return STACKS_LINE.sub(lambda m: "stacks: [" + ", ".join(stacks) + "]" + m.group(2), text, count=1)


def occupied(product: Path, rel: str) -> bool:
    """`rel` exists (or is a symlink), or one of its parents is not a plain directory."""
    path = product / rel
    if path.exists() or path.is_symlink():
        return True
    for parent in Path(rel).parents:
        if parent == Path("."):
            continue
        where = product / parent
        if where.is_symlink() or (where.exists() and not where.is_dir()):
            return True
    return False


class StackAdd:
    def __init__(self, core: Path, product: Path, name: str, *, unreleased: bool = False, skip_speckit: bool = False,
                 shell: Shell = subprocess_shell, speckit_runner: Runner = subprocess_runner,
                 out: Callable[[str], None] = print) -> None:
        self.core, self.product, self.name = core, product, name
        self.unreleased, self.skip_speckit = unreleased, skip_speckit
        self.shell, self.speckit_runner, self.out = shell, speckit_runner, out

    def sync(self, out: Callable[[str], None]) -> ProductSync:
        return ProductSync(self.core, self.product, unreleased=self.unreleased, skip_speckit=self.skip_speckit,
                           shell=self.shell, speckit_runner=self.speckit_runner, out=out)

    def plan(self) -> Addition:
        """The one-time files, sections and profile; Refused before anything is written (spec FR-002, FR-003)."""
        errors: list[str] = []
        profile = read_yaml(self.product, PROFILE, errors)
        if errors:
            raise Refused("; ".join(errors))
        if profile.get("kind") != "product":
            raise Refused(f"{PROFILE}: kind is not product – a stack is added to a repository made by factory init")
        old = [s for s in (profile.get("stacks") or []) if isinstance(s, str)]
        name = self.name
        if name == COMMON:
            raise Refused(f"stack {COMMON!r} is always applied; do not list it")
        if name in old:
            raise Refused(f"stack {name!r} is already in stacks: ({', '.join(old)})")
        spec = load_stack(self.core, name, errors)
        if spec is None:
            raise Refused("; ".join(errors))
        directory = spec["directory"]
        product_name = str(profile.get("product"))
        before = layers(self.core, Request(product_name, tuple(old), self.product, skip_speckit=True))
        after = layers(self.core, Request(product_name, (*old, name), self.product, skip_speckit=True))
        if before.errors or after.errors:
            raise Refused("; ".join(dict.fromkeys(before.errors + after.errors)))  # second api, directory clash, …

        result = Addition()
        for rel, out in sorted(after.files.items()):
            if out.layer == f"stack {name}" or (out.layer.startswith("glue ") and rel not in before.files):
                result.files[rel] = out
        clashes = [rel for rel in [directory, *result.files] if occupied(self.product, rel)]
        if clashes:
            raise Refused("; ".join(f"{rel}: exists in the product (ADR-0013: product files are never overwritten)"
                                    for rel in clashes))
        for doc in SECTIONS:
            rel = f"docs/{doc}"
            path = self.product / rel
            if path.is_symlink() or not path.is_file():
                raise Refused(f"{rel}: missing in the product – stack sections are appended to it (ADR-0024)")
            text = path.read_text(encoding="utf-8").rstrip("\n") + "\n" + section_text(self.core, name, directory, doc, errors)
            result.sections[rel] = text
        if errors:
            raise Refused("; ".join(errors))
        text = (self.product / PROFILE).read_text(encoding="utf-8")
        new = stacks_line(text, [*old, name])
        if new is None:
            raise Refused(f"{PROFILE}: stacks: must be a one-line flow list such as `stacks: [react]` to be rewritten")
        result.profile = new
        return result

    def ready(self, sync: ProductSync) -> Source:
        """The Release guard, the lock's tag and product sync's comparison (spec FR-002)."""
        source = sync.source()
        if not self.unreleased:
            try:
                lock = sync.load(CORE_LOCK)
            except ValueError as exc:
                raise Refused(str(exc)) from exc
            named = ((lock or {}).get("core") or {}).get("tag")
            if named != source.tag:
                raise Refused(f"the product is at {named or 'no tag'}; sync it to {source.tag} first ({RUNBOOK})")
        lines: list[str] = []
        checker = self.sync(lines.append)
        if checker.check() != OK:
            raise Refused("the product differs from its core lock – " + "\n".join(lines))
        return source

    def run(self) -> int:
        """0 added, 1 invalid sources or conflicts in the sync step, 2 refused (spec FR-005)."""
        name = self.name
        try:
            addition = self.plan()
            sync = self.sync(self.out)
            source = self.ready(sync)
            warning = dirty_warning(self.core, source.commit)  # only --unreleased: a release add refuses a dirty core
            if warning:
                self.out(warning)
        except Refused as exc:
            self.out(f"[FAIL] stack {name} refused: {exc}")
            return REFUSED
        written: list[str] = []
        try:
            for rel, out in addition.files.items():
                path = self.product / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(out.content)
                path.chmod(out.mode)
                written.append(rel)
                self.out(f"  added {rel}")
            for rel, text in addition.sections.items():
                (self.product / rel).write_bytes(text.encode("utf-8"))
                written.append(rel)
                self.out(f"  appended {rel}")
            (self.product / PROFILE).write_bytes(addition.profile.encode("utf-8"))
            written.append(PROFILE.as_posix())
            self.out(f"  changed {PROFILE.as_posix()}")
            report = sync.apply(source)
        except (OSError, Refused) as exc:
            self.out(f"[FAIL] stack {name}: {exc}")
            self.out(f"  {len(written)} file(s) written before the failure; restore the working tree with git "
                     "(git checkout -- . && git clean -fd) and run the command again")
            return REFUSED
        if report is None:
            self.out(f"[FAIL] stack {name}: product sync found invalid sources after the one-time files were written; "
                     "restore the working tree with git")
            return FAILED
        sync.print_report(report)
        if report.conflicts:
            self.out(f"[FAIL] stack {name} added from ai-factory-core {report.version} with conflicts ({RUNBOOK})")
            return FAILED
        self.out(f"[ok] stack {name} added from ai-factory-core {report.version}")
        return OK


def run(core: Path, product: Path, name: str, *, unreleased: bool = False, skip_speckit: bool = False,
        shell: Shell = subprocess_shell, speckit_runner: Runner = subprocess_runner,
        out: Callable[[str], None] = print) -> int:
    """`factory_stack.py add` (plan Interface): 0 added, 1 invalid sources or conflicts, 2 refused."""
    return StackAdd(core.resolve(), product.resolve(), name, unreleased=unreleased, skip_speckit=skip_speckit,
                    shell=shell, speckit_runner=speckit_runner, out=out).run()
