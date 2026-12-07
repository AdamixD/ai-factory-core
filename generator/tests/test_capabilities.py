"""Capabilities of stack packages in `factory sync` (spec 193, ADR-0047)."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from factory import compare, sync

from .helpers import SKILL, RepoCase

GENERATOR = Path(__file__).resolve().parents[1] / "factory_sync.py"


def scoped_skill(name: str, scope: str) -> str:
    return SKILL.format(name=name).replace("\n---\n#", f"\nmetadata:\n  scope: \"{scope}\"\n---\n#", 1)


class CapabilitiesCase(RepoCase):
    def setUp(self) -> None:
        super().setUp()
        self.write("stacks/common/stack.yaml", "schema: 1\n")
        self.write("stacks/web/stack.yaml", "schema: 1\ndirectory: web\nprovides: [ui]\n")
        self.write("stacks/be/stack.yaml", "schema: 1\ndirectory: api\nprovides: [api]\n")

    def profile(self, stacks: str, kind: str = "product", extra: str = "") -> None:
        self.write(".factory/factory.yaml", f"schema: 1\nproduct: demo\nkind: {kind}\n{extra}stacks: {stacks}\n")

    def capabilities(self) -> dict:
        return json.loads(self.read(".factory/capabilities.json"))


class CapabilitiesFile(CapabilitiesCase):
    """`.factory/capabilities.json` (spec 193 FR-005)."""

    def test_union_in_capability_order_and_per_stack_in_profile_order(self) -> None:
        self.profile("[be, web]")
        self.assertEqual(sync(self.root).errors, [])
        self.assertEqual(self.capabilities(), {"schema": 1, "provides": ["ui", "api"], "stacks": {"be": ["api"], "web": ["ui"]}})
        self.assertTrue(self.read(".factory/capabilities.json").endswith("}\n"))

    def test_core_provides_nothing(self) -> None:
        self.profile("[]", kind="core")
        sync(self.root)
        self.assertEqual(self.capabilities(), {"schema": 1, "provides": [], "stacks": {}})

    def test_stale_file_is_drift(self) -> None:
        self.profile("[web]")
        sync(self.root)
        self.write(".factory/capabilities.json", "{}\n")
        self.assertEqual(compare(self.root)[0].differs, [".factory/capabilities.json"])
        self.profile("[web, be]")
        sync(self.root)
        self.assertEqual(self.capabilities()["provides"], ["ui", "api"])

    def test_two_backends_refused(self) -> None:
        self.write("stacks/be2/stack.yaml", "schema: 1\ndirectory: api\nprovides: [api]\n")
        self.profile("[be, be2]")
        errors = sync(self.root).errors
        self.assertTrue(any("two packages provide `api`: 'be' and 'be2'" in e for e in errors), errors)

    def test_old_ui_key_refused(self) -> None:
        self.write("stacks/web/stack.yaml", "schema: 1\ndirectory: web\nui: true\n")
        self.profile("[web]")
        self.assertTrue(any("ui is replaced by provides: [ui]" in e for e in sync(self.root).errors))

    def test_common_layer_provides_nothing(self) -> None:
        self.write("stacks/common/stack.yaml", "schema: 1\nprovides: [api]\n")
        self.profile("[]")
        self.assertTrue(any("the common layer provides nothing" in e for e in sync(self.root).errors))


class ProvidesSelector(CapabilitiesCase):
    """Scope selector `provides:<capability>` (spec 193 FR-006)."""

    def setUp(self) -> None:
        super().setUp()
        self.write("skills/af-ui/SKILL.md", scoped_skill("af-ui", "provides:ui"))
        self.write("skills/af-api/SKILL.md", scoped_skill("af-api", "provides:api"))

    def generated(self) -> list[str]:
        return sorted(p.name for p in (self.root / ".claude/skills").iterdir() if p.name.startswith("af-"))

    def test_selected_by_what_the_stacks_provide(self) -> None:
        for stacks, expected in (("[web]", ["af-demo", "af-ui"]), ("[be]", ["af-api", "af-demo"]),
                                 ("[web, be]", ["af-api", "af-demo", "af-ui"]), ("[]", ["af-demo"])):
            with self.subTest(stacks=stacks):
                self.profile(stacks)
                self.assertEqual(sync(self.root).errors, [])
                self.assertEqual(self.generated(), expected)

    def test_unknown_capability_fails(self) -> None:
        self.write("skills/af-ui/SKILL.md", scoped_skill("af-ui", "provides:cli"))
        self.profile("[web]")
        errors = sync(self.root).errors
        self.assertTrue(any("skills/af-ui/SKILL.md" in e and "unknown capability" in e for e in errors), errors)


class ProfileMigration(CapabilitiesCase):
    """The profile loses its `ui:` line at the next sync (spec 193 FR-008, ADR-0047 rule 1)."""

    OLD = "# profile\nschema: 1\nproduct: demo\nkind: product\nui: web                  # none | web\nstacks: [web]   # comment\n"

    def test_check_reports_and_sync_removes_the_line(self) -> None:
        self.write(".factory/factory.yaml", self.OLD)
        sync_result = compare(self.root)[0]
        self.assertIn(".factory/factory.yaml", sync_result.differs)
        sync(self.root)
        self.assertEqual(self.read(".factory/factory.yaml"), "# profile\nschema: 1\nproduct: demo\nkind: product\nstacks: [web]   # comment\n")
        self.assertEqual(compare(self.root)[0].changes, [])

    def test_nested_ui_key_stays(self) -> None:
        text = 'schema: 1\nkind: core\nstacks: []\nfile-classes:\n  ui: ["design/**"]\n'
        self.write(".factory/factory.yaml", text)
        sync(self.root)
        self.assertEqual(self.read(".factory/factory.yaml"), text)

    def test_last_line_without_newline(self) -> None:
        self.write(".factory/factory.yaml", "schema: 1\nkind: product\nstacks: []\nui: none")
        sync(self.root)
        self.assertEqual(self.read(".factory/factory.yaml"), "schema: 1\nkind: product\nstacks: []\n")

    def test_product_target(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            product = Path(tmp)
            (product / ".factory").mkdir()
            (product / ".factory/factory.yaml").write_text(self.OLD, encoding="utf-8")
            run = subprocess.run([sys.executable, str(GENERATOR), "--root", str(self.root), "--target", str(product), "--check"],
                                 capture_output=True, text=True)
            self.assertEqual(run.returncode, 1)
            self.assertIn(".factory/factory.yaml: differs", run.stdout)
            self.assertEqual(sync(self.root, product).errors, [])
            self.assertNotIn("ui:", (product / ".factory/factory.yaml").read_text(encoding="utf-8"))


class Isolation(CapabilitiesCase):
    """No stack package names another one (spec 193 FR-009, ADR-0047 rule 2)."""

    def test_clean_packages_pass(self) -> None:
        self.write("stacks/web/sections/tech.md", "The web app reads the API address from API_URL.\n")
        self.profile("[web]")
        self.assertEqual(sync(self.root).errors, [])

    def test_a_package_naming_another_fails(self) -> None:
        self.write("stacks/web/sections/tech.md", "Talks to the BE service.\n")
        self.profile("[web]")
        errors = sync(self.root).errors
        self.assertIn("stacks/web/sections/tech.md: names stack package 'be'; packages meet only at shared canons and common glue (ADR-0047)", errors)

    def test_common_layer_naming_a_package_fails(self) -> None:
        self.write("stacks/common/template/README.md", "Run `npm start` in web/.\n")
        self.profile("[]")
        self.assertTrue(any(e.startswith("stacks/common/template/README.md: names stack package 'web'") for e in sync(self.root).errors))

    def test_own_name_substrings_and_binaries_pass(self) -> None:
        self.write("stacks/web/template/README.md", "web, webhook, bee, maybe\n")
        (self.root / "stacks/web/template/logo.png").write_bytes(b"\x89PNG\xff\xfe be web")
        self.write("stacks/web/template/node_modules/x/README.md", "be\n")
        for name in (".venv/lib/x.py", ".mypy_cache/x.json", ".ruff_cache/x", ".pytest_cache/x"):
            self.write(f"stacks/web/template/{name}", "be\n")  # local tool output (spec 195)
        self.profile("[web]")
        self.assertEqual(sync(self.root).errors, [])

    def test_only_core_checks_its_packages(self) -> None:
        self.write("stacks/web/sections/tech.md", "Talks to the be service.\n")
        with tempfile.TemporaryDirectory() as tmp:
            product = Path(tmp)
            (product / ".factory").mkdir()
            (product / ".factory/factory.yaml").write_text("schema: 1\nkind: product\nstacks: [web]\n", encoding="utf-8")
            self.assertEqual(sync(self.root, product).errors, [])


if __name__ == "__main__":
    unittest.main()
