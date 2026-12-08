"""Add a stack to an existing product (spec 194 US1–US3, SC-001; FR-41, ADR-0013, ADR-0022, ADR-0047 rule 7).

The fixture is product sync's (`test_product_sync.ProductCase`): a throwaway core tagged
`v0.2.0` with a published Release (fake `gh`), and a product made by init `[ui]` from it. The
core gets the `[ui, api]` glue of the common layer and a second backend package `be2`.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from factory import product, stack
from factory.init import Request, init

from .test_init import COMMON, CORE
from .test_product_sync import CI, REPOSITORY, ProductCase, git

CLI = Path(__file__).resolve().parents[1] / "factory_stack.py"
GLUE = ("compose.yaml", ".env.example", "docs/runbooks/local-development.md")


def snapshot(root: Path) -> dict[str, tuple[bytes, int]]:
    """Every file under `root` except `.git`, with its content and permission bits."""
    found: dict[str, tuple[bytes, int]] = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if not (Path(dirpath) == root and d == ".git")]
        for name in filenames:
            path = Path(dirpath) / name
            rel = path.relative_to(root).as_posix()
            found[rel] = (os.readlink(path).encode() if path.is_symlink() else path.read_bytes(), path.lstat().st_mode & 0o777)
    return found


def assert_same_files(case: unittest.TestCase, grown: Path, made: Path) -> None:
    """FR-006: the grown product has exactly the files (content and mode) of the product made with all stacks."""
    got, want = snapshot(grown), snapshot(made)
    case.assertEqual(sorted(got), sorted(want))
    for rel in want:
        case.assertEqual(got[rel], want[rel], rel)


class AddCase(ProductCase):
    def extra_core(self) -> None:
        self.write("stacks/common/stack.yaml", COMMON + "glue:\n  - {needs: [ui, api], template: glue/ui-api}\n")
        self.write("stacks/common/glue/ui-api/compose.yaml", "include: [{{api.directory}}/compose.yaml]\nport: {{api.dev-port}}\n")
        self.write("stacks/common/glue/ui-api/.env.example", "API_ORIGIN=http://localhost:{{api.dev-port}}\nWEB={{ui.directory}}\n")
        self.write("stacks/common/glue/ui-api/docs/runbooks/local-development.md", "# Local development\n")
        self.write("stacks/be/template/run.sh", "#!/bin/sh\n").chmod(0o755)
        self.write("stacks/be2/stack.yaml", "schema: 1\ndirectory: api\nprovides: [api]\ndev-port: 9000\n")
        self.write("stacks/be2/template/main.py", "app = 2\n")
        self.write("stacks/be2/sections/tech.md", "Second backend.\n")
        self.write("stacks/be2/sections/structure.md", "Second backend layout.\n")

    def add(self, name: str, target: Path | None = None, **options) -> tuple[int, str]:
        lines: list[str] = []
        options.setdefault("skip_speckit", True)
        code = stack.run(self.root, target or self.product, name, out=lines.append, **options)
        return code, "\n".join(lines)

    def init_at(self, name: str, *stacks: str) -> Path:
        target = self.work / name
        self.assertEqual(init(self.root, Request("demo", stacks, target, skip_speckit=True)), [])
        return target

    def check(self, target: Path, **options) -> None:
        lines: list[str] = []
        code = product.run(self.root, target, check=True, skip_speckit=True, out=lines.append, **options)
        self.assertEqual(code, 0, "\n".join(lines))

    def assertEquivalent(self, grown: Path, made: Path) -> None:
        assert_same_files(self, grown, made)


class Adds(AddCase):
    """US1, US3, FR-003–FR-006."""

    def test_backend_added_equals_init_with_both(self) -> None:
        head = git(self.product, "rev-parse", "HEAD")
        code, out = self.add("be")
        self.assertEqual(code, 0, out)
        for line in ("  added api/main.py", "  added api/run.sh", "  added compose.yaml", "  added .env.example",
                     "  added docs/runbooks/local-development.md", "  appended docs/tech.md", "  appended docs/structure.md",
                     "  changed .factory/factory.yaml", f"[ok] stack be added from ai-factory-core {self.TAG}"):
            self.assertIn(line, out)
        commit = git(self.root, "rev-parse", "HEAD")
        self.assertEqual(self.lock(), {"schema": 1, "core": {"repository": REPOSITORY, "tag": self.TAG, "commit": commit}})
        self.assertEqual(self.pout("compose.yaml"), "include: [api/compose.yaml]\nport: 8000\n")
        self.assertEquivalent(self.product, self.init_at("made", "ui", "be"))
        self.check(self.product)
        # US1.3: nothing committed, the change is in the working tree of the same branch
        self.assertEqual(git(self.product, "rev-parse", "HEAD"), head)
        self.assertEqual(git(self.product, "branch", "--show-current"), "develop")
        self.assertIn("?? api/", self.status())

    def test_ui_added_to_a_backend_equals_init_with_both(self) -> None:
        grown = self.init_at("grown", "be")
        code, out = self.add("ui", grown)
        self.assertEqual(code, 0, out)
        self.assertIn("  added web/package.json", out)
        self.assertIn("  changed .factory/ui.lock.json", out)  # the catalogue comes through sync
        self.assertEqual((grown / "compose.yaml").read_text(encoding="utf-8"), "include: [api/compose.yaml]\nport: 8000\n")
        self.assertEquivalent(grown, self.init_at("made", "be", "ui"))
        self.check(grown)

    def test_no_glue_without_both_capabilities(self) -> None:
        grown = self.init_at("grown", "be")
        code, out = self.add("py", grown)
        self.assertEqual(code, 0, out)
        self.assertNotIn("compose.yaml", out)
        self.assertFalse((grown / "compose.yaml").exists())
        self.assertEquivalent(grown, self.init_at("made", "be", "py"))

    def test_unreleased_records_tag_null(self) -> None:
        self.write("stacks/common/managed/ci.yml", "name: ci next\n")
        git(self.root, "commit", "--quiet", "-am", "next")  # untagged
        grown = self.init_at("grown", "ui")
        code, out = self.add("be", grown, unreleased=True)
        self.assertEqual(code, 0, out)
        commit = git(self.root, "rev-parse", "HEAD")
        self.assertIn(f"[ok] stack be added from ai-factory-core {commit[:12]} (unreleased)", out)
        lock = json.loads((grown / product.CORE_LOCK).read_text(encoding="utf-8"))
        self.assertEqual(lock["core"], {"repository": REPOSITORY, "tag": None, "commit": commit})
        self.assertEquivalent(grown, self.init_at("made", "ui", "be"))
        self.check(grown, unreleased=True)

    def test_unreleased_from_a_dirty_core_records_dirty_and_warns(self) -> None:  # spec 352 US3, #203 E-4
        git(self.root, "commit", "--quiet", "--allow-empty", "-m", "next")  # untagged
        self.write("stacks/be/template/main.py", "app = 'uncommitted'\n")
        grown = self.init_at("grown", "ui")  # the lock must name the same dirty core, or add refuses
        code, out = self.add("be", grown, unreleased=True)
        self.assertEqual(code, 0, out)
        commit = git(self.root, "rev-parse", "HEAD") + "-dirty"
        self.assertRegex(out, r"^warning: the core working tree \S+ is dirty .* records " + commit + "\n")
        lock = json.loads((grown / product.CORE_LOCK).read_text(encoding="utf-8"))
        self.assertEqual(lock["core"]["commit"], commit)

    def test_a_release_add_refuses_a_dirty_core(self) -> None:  # spec 352 FR-006
        grown = self.init_at("grown", "ui")
        self.write("stacks/be/template/main.py", "app = 'uncommitted'\n")
        code, out = self.add("be", grown)
        self.assertEqual(code, stack.REFUSED, out)
        self.assertIn("the core working tree is not clean", out)

    def test_profile_keeps_comments_and_other_keys(self) -> None:
        profile = self.product / ".factory/factory.yaml"
        text = profile.read_text(encoding="utf-8").replace("stacks: [ui]\n", "stacks: [ui]   # packages\n")
        profile.write_text("# head comment\n" + text + "extra: kept\n", encoding="utf-8")
        code, out = self.add("be")
        self.assertEqual(code, 0, out)
        self.assertEqual(profile.read_text(encoding="utf-8"),
                         "# head comment\n" + text.replace("[ui]", "[ui, be]") + "extra: kept\n")

    def test_failure_after_the_first_write_names_the_written_files(self) -> None:
        with mock.patch.object(product.ProductSync, "apply", side_effect=OSError("disk full")):
            code, out = self.add("be")
        self.assertEqual(code, 2, out)
        self.assertIn("  added api/main.py", out)
        self.assertIn("disk full", out)
        self.assertIn("restore the working tree with git", out)

    def test_invalid_sources_in_the_sync_step_exit_1(self) -> None:
        with mock.patch.object(product.ProductSync, "apply", return_value=None):
            code, out = self.add("be")
        self.assertEqual(code, 1, out)
        self.assertIn("[FAIL] stack be: product sync found invalid sources", out)
        self.assertIn("restore the working tree with git", out)

    def test_conflicts_from_sync_exit_1(self) -> None:
        report = product.Report(product.Source(self.TAG, "c", REPOSITORY), conflicts=[(CI, "changed locally")])
        with mock.patch.object(product.ProductSync, "apply", return_value=report):
            code, out = self.add("be")
        self.assertEqual(code, 1, out)
        self.assertIn("[FAIL] stack be", out)


class Refuses(AddCase):
    """US2, FR-002: every refusal leaves the product byte-identical."""

    def assertRefused(self, name: str, reason: str, target: Path | None = None, **options) -> None:
        target = target or self.product
        before = snapshot(target)
        code, out = self.add(name, target, **options)
        self.assertEqual(code, 2, out)
        self.assertIn(reason, out)
        self.assertIn(f"[FAIL] stack {name} refused", out)
        self.assertEqual(snapshot(target), before)

    def test_listed_common_or_unknown_stack(self) -> None:
        self.assertRefused("ui", "stack 'ui' is already in stacks:")
        self.assertRefused("common", "stack 'common' is always applied")
        self.assertRefused("nope", "unknown stack 'nope'")

    def test_second_backend(self) -> None:
        self.assertRefused("be2", "two packages provide `api`: 'be' and 'be2'", self.init_at("be-only", "be"))

    def test_existing_stack_directory(self) -> None:
        self.pwrite("api/notes.md", "ours\n")
        self.assertRefused("be", "api: exists in the product")

    def test_existing_glue_file(self) -> None:
        for rel in GLUE:
            with self.subTest(rel=rel):
                self.pwrite(rel, "hand-made\n")
                self.assertRefused("be", f"{rel}: exists in the product")
                (self.product / rel).unlink()

    def test_missing_docs_file(self) -> None:
        (self.product / "docs/tech.md").unlink()
        self.assertRefused("be", "docs/tech.md: missing in the product")

    def test_locally_edited_managed_file(self) -> None:
        self.pwrite(CI, "name: ci\n# local edit\n")
        self.assertRefused("be", f"{CI}: conflict")

    def test_block_style_stacks(self) -> None:
        profile = self.product / ".factory/factory.yaml"
        profile.write_text(profile.read_text(encoding="utf-8").replace("stacks: [ui]\n", "stacks:\n  - ui\n"), encoding="utf-8")
        self.assertRefused("be", "one-line flow list")

    def test_not_a_product(self) -> None:
        profile = self.product / ".factory/factory.yaml"
        profile.write_text(profile.read_text(encoding="utf-8").replace("kind: product", "kind: core"), encoding="utf-8")
        self.assertRefused("be", "kind is not product")

    def test_lock_names_another_tag(self) -> None:
        self.release("v0.3.0")
        self.assertRefused("be", f"the product is at {self.TAG}; sync it to v0.3.0 first")

    def test_lock_without_tag(self) -> None:
        lock = self.product / product.CORE_LOCK
        lock.write_text(lock.read_text(encoding="utf-8").replace(f'"{self.TAG}"', "null"), encoding="utf-8")
        self.assertRefused("be", f"the product is at no tag; sync it to {self.TAG} first")

    def test_release_guard(self) -> None:
        self.release("v0.3.0", draft=True)
        self.assertRefused("be", "is a draft")
        git(self.root, "commit", "--quiet", "--allow-empty", "-m", "next")
        self.assertRefused("be", "is not at a release tag")


class Cli(AddCase):
    """Plan "Interface": the command line and its exit codes."""

    def cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, str(CLI), *args], capture_output=True, text=True)

    def test_usage_errors(self) -> None:
        product_dir = str(self.product)
        for args in ([], ["add"], ["add", "be", "--root", str(self.root)], ["add", "be", "--product", product_dir, "--bogus"],
                     ["remove", "be", "--product", product_dir]):
            run = self.cli(*args)
            self.assertEqual(run.returncode, 64, (args, run.stdout, run.stderr))
        self.assertEqual(self.status(), "")

    def test_add_and_refusal(self) -> None:
        run = self.cli("add", "be", "--root", str(self.root), "--product", str(self.product), "--skip-speckit")
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertIn(f"[ok] stack be added from ai-factory-core {self.TAG}", run.stdout)
        run = self.cli("add", "be", "--root", str(self.root), "--product", str(self.product), "--skip-speckit")
        self.assertEqual(run.returncode, 2, run.stdout + run.stderr)


class RealCore(unittest.TestCase):
    """FR-006 with this core's own packages: init [react] + add fastapi == init [react, fastapi], both ways."""

    def test_equivalence_both_ways(self) -> None:
        if not all((CORE / "stacks" / name / "stack.yaml").is_file() for name in ("react", "fastapi")):
            self.skipTest("core has no react and fastapi packages")
        for first, second in (("react", "fastapi"), ("fastapi", "react")):
            with self.subTest(first=first), tempfile.TemporaryDirectory() as tmp:
                grown, made = Path(tmp) / "grown", Path(tmp) / "made"
                self.assertEqual(init(CORE, Request("demo", (first,), grown, skip_speckit=True)), [])
                lines: list[str] = []
                code = stack.run(CORE, grown, second, unreleased=True, skip_speckit=True, out=lines.append)
                self.assertEqual(code, 0, "\n".join(lines))
                self.assertEqual(init(CORE, Request("demo", (first, second), made, skip_speckit=True)), [])
                assert_same_files(self, grown, made)
                lines.clear()
                self.assertEqual(product.run(CORE, grown, check=True, unreleased=True, skip_speckit=True, out=lines.append), 0,
                                 "\n".join(lines))


if __name__ == "__main__":
    unittest.main()
