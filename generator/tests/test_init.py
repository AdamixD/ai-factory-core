"""`factory init` v0 (spec 033 US1; FR-11, ADR-0022)."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from factory.init import Request, init

from .helpers import RepoCase, policy

INIT = Path(__file__).resolve().parents[1] / "factory_init.py"
PROFILE = """\
schema: 1
product: {{product}}
kind: product
ui: {{ui}}
stacks: {{stacks}}
core-commit: {{core-commit}}
"""
COMMON = """\
schema: 1
file-classes:
  contract: ["contracts/**"]
managed:
  - {from: stacks/common/managed/ci.yml, to: .github/workflows/ci.yml}
  - {from: scripts/hooks/pre-push, to: scripts/hooks/pre-push}
"""


class InitCase(RepoCase):
    def setUp(self) -> None:
        super().setUp()
        self.write("stacks/common/stack.yaml", COMMON)
        self.write("stacks/common/template/.factory/factory.yaml", PROFILE)
        self.write("stacks/common/template/AGENTS.md", "# product\n")
        self.write("stacks/common/template/docs/adr/README.md", "| ADR | Title | Status |\n|---|---|---|\n")
        self.write("stacks/common/template/.gitignore", "docs/sources/incoming/\n")
        self.write("stacks/common/managed/ci.yml", "name: ci\n")
        hook = self.write("scripts/hooks/pre-push", "#!/usr/bin/env bash\n")
        hook.chmod(0o755)
        self.write(".factory/speckit.lock.json", "{}\n")
        self.write("stacks/py/template/pyproject.toml", "[project]\n")
        self.write("stacks/common/template/docs/tech.md", "# Tech\n\nCommon part.\n")
        self.write("stacks/common/template/docs/structure.md", "# Structure\n\nRoot layout.\n")
        self.write("stacks/py/sections/tech.md", "Python tools.\n")
        self.write("stacks/py/sections/structure.md", "Python layout.\n")
        self.write("stacks/ui/stack.yaml", "schema: 1\ndirectory: web\nui: true\nmanaged:\n  - {from: stacks/ui/managed/ci.yml, to: .github/workflows/ui.yml}\n")
        self.write("stacks/ui/template/package.json", "{}\n")
        self.write("stacks/ui/sections/tech.md", "\nUI tools.\n\n")
        self.write("stacks/ui/sections/structure.md", "UI layout.\n")
        self.write("stacks/ui/managed/ci.yml", "name: ui\n")
        self.write("policies/errors/POLICY.md", policy("errors", "[source, contract]", [("GR-ERR-001", "MUST", "A.")]))
        self._out = tempfile.TemporaryDirectory()
        self.target = Path(self._out.name) / "ai-factory-demo"

    def tearDown(self) -> None:
        self._out.cleanup()
        super().tearDown()

    def run_init(self, *stacks: str, product: str = "demo", ui: str = "none", target: Path | None = None) -> list[str]:
        return init(self.root, Request(product, ui, stacks, target or self.target, skip_speckit=True))

    def out(self, rel: str) -> str:
        return (self.target / rel).read_text(encoding="utf-8")


class CreatesProduct(InitCase):
    def test_no_stack(self) -> None:
        self.assertEqual(self.run_init(), [])
        profile = self.out(".factory/factory.yaml")
        self.assertIn("product: demo\nkind: product\nui: none\nstacks: []\ncore-commit: unknown\n", profile)
        self.assertEqual(self.out("AGENTS.md"), "# product\n")
        self.assertEqual(self.out(".github/workflows/ci.yml"), "name: ci\n")
        self.assertTrue(os.access(self.target / "scripts/hooks/pre-push", os.X_OK))
        self.assertEqual(self.out(".factory/speckit.lock.json"), "{}\n")
        self.assertEqual(self.out("CLAUDE.md"), "@AGENTS.md\n")
        self.assertTrue((self.target / ".claude/skills/af-demo/SKILL.md").is_file())
        self.assertIn('  - "contracts/**"', self.out(".claude/rules/af-errors.md"))

    def test_git_on_develop_without_commit(self) -> None:
        self.run_init()
        git = lambda *a: subprocess.run(["git", "-C", str(self.target), *a], capture_output=True, text=True)  # noqa: E731
        self.assertEqual(git("symbolic-ref", "--short", "HEAD").stdout.strip(), "develop")
        self.assertNotEqual(git("rev-parse", "--verify", "HEAD").returncode, 0)
        self.assertEqual(git("config", "core.hooksPath").stdout.strip(), "scripts/hooks")

    def test_stack_goes_to_its_directory(self) -> None:
        self.assertEqual(self.run_init("py"), [])
        self.assertTrue((self.target / "py/pyproject.toml").is_file())
        self.assertIn("stacks: [py]", self.out(".factory/factory.yaml"))
        rules = self.out(".claude/rules/af-errors.md")
        self.assertIn('  - "contracts/**"', rules)
        self.assertIn('  - "py/src/**/*.py"', rules)

    def test_no_stack_keeps_common_docs(self) -> None:
        self.assertEqual(self.run_init(), [])
        self.assertEqual(self.out("docs/tech.md"), "# Tech\n\nCommon part.\n")
        self.assertEqual(self.out("docs/structure.md"), "# Structure\n\nRoot layout.\n")

    def test_sections_appended_in_profile_order(self) -> None:
        self.assertEqual(self.run_init("py", "ui", ui="web"), [])
        self.assertEqual(
            self.out("docs/tech.md"),
            "# Tech\n\nCommon part.\n\n## Stack py (`py/`)\n\nPython tools.\n\n## Stack ui (`web/`)\n\nUI tools.\n",
        )
        self.assertTrue(self.out("docs/structure.md").endswith("## Stack ui (`web/`)\n\nUI layout.\n"))

    def test_ui_stack_managed_files(self) -> None:
        self.assertEqual(self.run_init("ui", ui="web"), [])
        self.assertEqual(self.out(".github/workflows/ui.yml"), "name: ui\n")
        self.assertEqual(self.out("web/package.json"), "{}\n")
        self.assertIn("ui: web", self.out(".factory/factory.yaml"))

    def test_existing_empty_directory_is_accepted(self) -> None:
        self.target.mkdir()
        self.assertEqual(self.run_init(), [])


class Refuses(InitCase):
    def assertRefused(self, errors: list[str], text: str) -> None:
        self.assertTrue(any(text in e for e in errors), errors)
        self.assertFalse(self.target.exists() and any(self.target.iterdir()), "nothing may be written")

    def test_non_empty_target(self) -> None:
        self.target.mkdir()
        (self.target / "x").write_text("x")
        errors = self.run_init()
        self.assertTrue(any("new or empty directory" in e for e in errors), errors)
        self.assertEqual(sorted(p.name for p in self.target.iterdir()), ["x"])

    def test_unknown_stack(self) -> None:
        self.assertRefused(self.run_init("go"), "unknown stack 'go'")

    def test_common_listed(self) -> None:
        self.assertRefused(self.run_init("common"), "always applied")

    def test_two_stacks_one_directory(self) -> None:
        self.write("stacks/py2/stack.yaml", "schema: 1\ndirectory: py\n")
        self.assertRefused(self.run_init("py", "py2"), "both use directory 'py'")

    def test_stack_directory_used_by_common(self) -> None:
        self.write("stacks/py/stack.yaml", "schema: 1\ndirectory: docs\n")
        self.assertRefused(self.run_init("py"), "used by the common layer")

    def test_same_path_from_two_layers(self) -> None:
        self.write("stacks/common/template/.github/workflows/ci.yml", "template\n")
        self.assertRefused(self.run_init(), "produced by both layer common and managed")

    def test_web_without_ui_stack(self) -> None:
        self.assertRefused(self.run_init("py", ui="web"), "needs a stack with a user interface")

    def test_ui_stack_with_ui_none(self) -> None:
        self.assertRefused(self.run_init("ui"), "stack 'ui' is a user interface")

    def test_ui_flag_must_be_boolean(self) -> None:
        self.write("stacks/ui/stack.yaml", "schema: 1\ndirectory: web\nui: yes please\n")
        self.assertRefused(self.run_init("ui", ui="web"), "ui must be true or false")

    def test_missing_section(self) -> None:
        (self.root / "stacks/py/sections/structure.md").unlink()
        self.assertRefused(self.run_init("py"), "stacks/py/sections/structure.md is missing")

    def test_missing_common_doc(self) -> None:
        (self.root / "stacks/common/template/docs/tech.md").unlink()
        self.assertRefused(self.run_init("py"), "docs/tech.md is missing")

    def test_stack_managed_path_collides_with_common(self) -> None:
        self.write("stacks/ui/stack.yaml", "schema: 1\ndirectory: web\nui: true\nmanaged:\n  - {from: stacks/ui/managed/ci.yml, to: .github/workflows/ci.yml}\n")
        self.assertRefused(self.run_init("ui", ui="web"), ".github/workflows/ci.yml: produced by both managed stacks/common/managed/ci.yml and managed stacks/ui/managed/ci.yml")

    def test_bad_product_name(self) -> None:
        self.assertRefused(self.run_init(product="Demo App"), "product name")


class Cli(InitCase):
    def test_missing_product_without_terminal(self) -> None:
        run = subprocess.run(
            [sys.executable, str(INIT), "--ui", "none", str(self.target)], capture_output=True, text=True, stdin=subprocess.DEVNULL
        )
        self.assertEqual(run.returncode, 64, run.stdout + run.stderr)
        self.assertIn("missing --product", run.stdout)
        self.assertFalse(self.target.exists())


if __name__ == "__main__":
    unittest.main()
