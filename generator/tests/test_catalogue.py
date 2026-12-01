"""UI catalogue of a stack, materialised by `factory init` (spec 062 FR-001, FR-002; FR-20, ADR-0031)."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import unittest
from pathlib import Path

from factory.catalogue import load_catalogue

from .test_init import CORE, InitCase

REGISTRY = {
    "name": "demo",
    "items": [
        {
            "name": "styles",
            "type": "registry:file",
            "description": "The stylesheet.",
            "dependencies": ["tailwindcss"],
            "files": [{"path": "styles/globals.css", "type": "registry:file", "target": "src/styles/globals.css"}],
        },
        {
            "name": "button",
            "type": "registry:ui",
            "title": "Button",
            "description": "Action button; use it for every clickable action.",
            "dependencies": ["cn"],
            "files": [{"path": "ui/button.tsx", "type": "registry:ui"}],
        },
        {
            "name": "dialog",
            "type": "registry:ui",
            "title": "Dialog",
            "description": "Modal dialog | with a pipe.",
            "registryDependencies": ["button"],
            "files": [{"path": "ui/dialog.tsx", "type": "registry:ui"}],
        },
    ],
}


class CatalogueCase(InitCase):
    def setUp(self) -> None:
        super().setUp()
        self.write(
            "stacks/ui/stack.yaml",
            "schema: 1\ndirectory: web\nui: true\ncatalogue: catalogue/registry.json\n"
            "managed:\n  - {from: stacks/ui/managed/ci.yml, to: .github/workflows/ui.yml}\n",
        )
        self.registry(REGISTRY)
        self.write("stacks/ui/catalogue/ui/button.tsx", "export const Button = 1\n")
        self.write("stacks/ui/catalogue/ui/dialog.tsx", "export const Dialog = 1\n").chmod(0o640)
        self.write("stacks/ui/catalogue/styles/globals.css", '@import "tailwindcss";\n')

    def registry(self, data: dict) -> None:
        self.write("stacks/ui/catalogue/registry.json", json.dumps(data))

    def init_ui(self) -> list[str]:
        return self.run_init("ui", ui="web")


class Materialises(CatalogueCase):
    def test_files_land_in_the_owned_directories_with_their_modes(self) -> None:
        self.assertEqual(self.init_ui(), [])
        self.assertEqual(self.out("web/src/components/ui/button.tsx"), "export const Button = 1\n")
        self.assertEqual(self.out("web/src/styles/globals.css"), '@import "tailwindcss";\n')
        self.assertEqual((self.target / "web/src/components/ui/dialog.tsx").stat().st_mode & 0o777, 0o640)

    def test_index_lists_the_components_for_agents(self) -> None:
        self.init_ui()
        index = self.out("web/src/components/ui/README.md")
        self.assertIn("never edit, add or remove them here", index)
        self.assertIn("| Button | `@/components/ui/button` | Action button; use it for every clickable action. |", index)
        self.assertIn("| Dialog | `@/components/ui/dialog` | Modal dialog \\| with a pipe. |", index)
        self.assertNotIn("stylesheet", index)  # registry:file items are not components

    def test_lock_has_the_hash_of_every_owned_file(self) -> None:
        self.init_ui()
        lock = json.loads(self.out(".factory/ui.lock.json"))
        self.assertEqual(lock["schema"], 1)
        self.assertEqual(lock["core-commit"], "unknown")  # the fixture core is not a git repository
        expected = [
            "web/src/components/ui/README.md",
            "web/src/components/ui/button.tsx",
            "web/src/components/ui/dialog.tsx",
            "web/src/styles/globals.css",
        ]
        self.assertEqual(list(lock["files"]), expected)
        for rel, digest in lock["files"].items():
            self.assertEqual(hashlib.sha256((self.target / rel).read_bytes()).hexdigest(), digest, rel)

    def test_no_catalogue_without_a_ui_stack(self) -> None:
        self.assertEqual(self.run_init("py"), [])
        self.assertFalse((self.target / ".factory/ui.lock.json").exists())


class Refuses(CatalogueCase):
    def assertRefused(self, text: str) -> None:
        errors = self.init_ui()
        self.assertTrue(any(text in e for e in errors), errors)
        self.assertFalse(self.target.exists() and any(self.target.iterdir()), "nothing may be written")

    def test_template_file_collides_with_a_catalogue_file(self) -> None:
        self.write("stacks/ui/template/src/components/ui/button.tsx", "local\n")
        self.assertRefused("web/src/components/ui/button.tsx: produced by both stack ui and catalogue ui")

    def test_template_file_in_an_owned_directory(self) -> None:
        self.write("stacks/ui/template/src/styles/brand.css", ":root {}\n")
        self.assertRefused("web/src/styles/brand.css: stack ui writes into")

    def test_managed_file_in_an_owned_directory(self) -> None:
        self.write(
            "stacks/ui/stack.yaml",
            "schema: 1\ndirectory: web\nui: true\ncatalogue: catalogue/registry.json\n"
            "managed:\n  - {from: stacks/ui/managed/ci.yml, to: web/src/styles/ci.css}\n",
        )
        self.assertRefused("web/src/styles/ci.css: managed stacks/ui/managed/ci.yml writes into")

    def test_missing_file(self) -> None:
        (self.root / "stacks/ui/catalogue/ui/button.tsx").unlink()
        self.assertRefused("file stacks/ui/catalogue/ui/button.tsx is missing")

    def test_invalid_manifest(self) -> None:
        self.write("stacks/ui/catalogue/registry.json", "{not json")
        self.assertRefused("registry.json: not valid JSON")

    def test_missing_manifest(self) -> None:
        (self.root / "stacks/ui/catalogue/registry.json").unlink()
        self.assertRefused("stacks/ui/catalogue/registry.json: missing")

    def test_duplicate_name(self) -> None:
        self.registry({"items": [REGISTRY["items"][1], REGISTRY["items"][1]]})
        self.assertRefused("item 'button' is listed twice")

    def test_unknown_registry_dependency(self) -> None:
        self.registry({"items": [REGISTRY["items"][2]]})
        self.assertRefused("item 'dialog' depends on 'button', which is not in the catalogue")

    def test_target_outside_the_owned_directories(self) -> None:
        item = {**REGISTRY["items"][0], "files": [{"path": "styles/globals.css", "target": "src/app/App.tsx"}]}
        self.registry({"items": [item]})
        self.assertRefused("target src/app/App.tsx must be inside src/components/ui/ or src/styles/")

    def test_path_escaping_the_catalogue(self) -> None:
        item = {**REGISTRY["items"][1], "files": [{"path": "../../../secrets.txt"}]}
        self.registry({"items": [item]})
        self.assertRefused("every file needs a relative path inside the catalogue")

    def test_description_must_be_one_line(self) -> None:
        self.registry({"items": [{**REGISTRY["items"][1], "description": "two\nlines"}]})
        self.assertRefused("description must be one non-empty line")

    def test_catalogue_needs_a_ui_stack(self) -> None:
        self.write("stacks/ui/stack.yaml", "schema: 1\ndirectory: web\nui: false\ncatalogue: catalogue/registry.json\n")
        errors = self.run_init("ui")
        self.assertTrue(any("catalogue needs ui: true" in e for e in errors), errors)


class CoreCatalogue(unittest.TestCase):
    """The react catalogue in core is valid, complete and token-only (spec 062 FR-001, FR-007)."""

    def setUp(self) -> None:
        self.errors: list[str] = []
        self.catalogue = load_catalogue(CORE, Path("stacks/react"), "catalogue/registry.json", self.errors)

    def test_manifest_is_valid(self) -> None:
        self.assertEqual(self.errors, [])
        self.assertIsNotNone(self.catalogue)

    def test_v0_components_are_present(self) -> None:
        names = {item.name for item in self.catalogue.items}
        v0 = {"button", "input", "label", "field", "select", "checkbox", "textarea", "table", "dialog", "toast",
              "badge", "card", "dropdown-menu", "tooltip", "skeleton", "separator", "theme-provider", "mode-toggle"}
        self.assertLessEqual(v0, names)

    def test_every_file_in_the_catalogue_is_listed(self) -> None:
        listed = {f.source.as_posix() for f in self.catalogue.files}
        base = CORE / "stacks/react/catalogue"
        on_disk = {p.relative_to(CORE).as_posix() for d in ("ui", "styles") for p in (base / d).iterdir() if p.is_file()}
        self.assertEqual(on_disk, listed)

    def test_dependencies_are_pinned_in_the_template(self) -> None:
        package = json.loads((CORE / "stacks/react/template/package.json").read_text(encoding="utf-8"))
        pinned = {**package["dependencies"], **package["devDependencies"]}
        manifest = json.loads((CORE / "stacks/react/catalogue/registry.json").read_text(encoding="utf-8"))
        for item in manifest["items"]:
            for dependency in item.get("dependencies", []):
                self.assertIn(dependency, pinned, f"{item['name']} needs {dependency}")
        self.assertNotIn("radix-ui", pinned)
        self.assertNotIn("shadcn", pinned)  # the CLI stays in core (authoring only)

    def test_no_literal_motion_values(self) -> None:
        done = subprocess.run([sys.executable, str(CORE / "stacks/react/catalogue/postprocess.py"), "--check"],
                              capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)

    def test_template_ships_no_catalogue_files(self) -> None:
        template = CORE / "stacks/react/template/src"
        self.assertFalse((template / "components/ui").exists())
        self.assertFalse((template / "styles").exists())


if __name__ == "__main__":
    unittest.main()
