"""`factory init` v0 (spec 033 US1; FR-35, ADR-0022; presets and bundles: spec 045, ADR-0027; capabilities and glue: spec 193, ADR-0047)."""

from __future__ import annotations

import contextlib
import datetime
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import yaml
import factory_init
from factory.init import Request, core_commit, dirty_warning, init

from .helpers import RepoCase, policy

CORE = Path(__file__).resolve().parents[2]

INIT = Path(__file__).resolve().parents[1] / "factory_init.py"
PROFILE = """\
schema: 1
product: {{product}}
kind: product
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
        self.write("stacks/common/agents-block.md", "## From ai-factory-core\n\nGenerated rules.\n")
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
        self.write("stacks/ui/stack.yaml", "schema: 1\ndirectory: web\nprovides: [ui]\ndev-port: 5173\nmanaged:\n  - {from: stacks/ui/managed/ci.yml, to: .github/workflows/ui.yml}\n")
        self.write("stacks/ui/template/package.json", "{}\n")
        self.write("stacks/ui/sections/tech.md", "\nUI tools.\n\n")
        self.write("stacks/ui/sections/structure.md", "UI layout.\n")
        self.write("stacks/ui/managed/ci.yml", "name: ui\n")
        self.write("stacks/be/stack.yaml", "schema: 1\ndirectory: api\nprovides: [api]\ndev-port: 8000\n")
        self.write("stacks/be/template/main.py", "app = 1\n")
        self.write("stacks/be/sections/tech.md", "Backend tools.\n")
        self.write("stacks/be/sections/structure.md", "Backend layout.\n")
        self.write("policies/errors/POLICY.md", policy("errors", "[source, contract]", [("GR-ERR-001", "MUST", "A.")]))
        self._out = tempfile.TemporaryDirectory()
        self.target = Path(self._out.name) / "ai-factory-demo"

    def tearDown(self) -> None:
        self._out.cleanup()
        super().tearDown()

    def run_init(self, *stacks: str, product: str = "demo", target: Path | None = None) -> list[str]:
        return init(self.root, Request(product, stacks, target or self.target, skip_speckit=True))

    def capabilities(self) -> dict:
        return json.loads(self.out(".factory/capabilities.json"))

    def out(self, rel: str) -> str:
        return (self.target / rel).read_text(encoding="utf-8")


class CreatesProduct(InitCase):
    def test_no_stack(self) -> None:
        self.assertEqual(self.run_init(), [])
        profile = self.out(".factory/factory.yaml")
        self.assertIn("product: demo\nkind: product\nstacks: []\ncore-commit: unknown\n", profile)
        self.assertEqual(self.capabilities(), {"schema": 1, "provides": [], "stacks": {}})
        self.assertEqual(
            self.out("AGENTS.md"),
            "# product\n\n<!-- AI-FACTORY:BEGIN -->\n## From ai-factory-core\n\nGenerated rules.\n<!-- AI-FACTORY:END -->\n",
        )
        lock = json.loads(self.out(".factory/factory.lock"))
        self.assertEqual(lock, {"schema": 1, "core": {"repository": "unknown", "tag": None, "commit": "unknown"}})
        manifest = json.loads(self.out(".factory/manifest.json"))
        self.assertEqual(manifest["core"], {"tag": None, "commit": "unknown"})
        self.assertIn(".github/workflows/ci.yml", manifest["files"])
        self.assertIn("AGENTS.md", manifest["files"])
        self.assertEqual(self.out(".github/workflows/ci.yml"), "name: ci\n")
        self.assertTrue(os.access(self.target / "scripts/hooks/pre-push", os.X_OK))
        self.assertEqual(self.out(".factory/speckit.lock.json"), "{}\n")
        self.assertEqual(self.out("CLAUDE.md"), "@AGENTS.md\n")
        self.assertTrue((self.target / ".claude/skills/af-demo/SKILL.md").is_file())
        self.assertIn('  - "contracts/**"', self.out(".claude/rules/af-errors.md"))

    def test_python_tool_output_of_a_template_is_not_copied(self) -> None:
        for name in (".venv/bin/python", ".mypy_cache/x.json", ".ruff_cache/x", ".pytest_cache/x", "__pycache__/m.pyc"):
            self.write(f"stacks/be/template/{name}", "local output\n")
        self.assertEqual(self.run_init("be"), [])
        self.assertEqual(self.out("api/main.py"), "app = 1\n")
        for name in (".venv", ".mypy_cache", ".ruff_cache", ".pytest_cache", "__pycache__"):
            self.assertFalse((self.target / "api" / name).exists(), name)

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
        self.assertEqual(self.run_init("py", "ui"), [])
        self.assertEqual(
            self.out("docs/tech.md"),
            "# Tech\n\nCommon part.\n\n## Stack py (`py/`)\n\nPython tools.\n\n## Stack ui (`web/`)\n\nUI tools.\n",
        )
        self.assertTrue(self.out("docs/structure.md").endswith("## Stack ui (`web/`)\n\nUI layout.\n"))

    def test_ui_stack_managed_files(self) -> None:
        self.assertEqual(self.run_init("ui"), [])
        self.assertEqual(self.out(".github/workflows/ui.yml"), "name: ui\n")
        self.assertEqual(self.out("web/package.json"), "{}\n")
        self.assertNotIn("ui:", self.out(".factory/factory.yaml"))
        self.assertEqual(self.capabilities(), {"schema": 1, "provides": ["ui"], "stacks": {"ui": ["ui"]}})

    def test_backend_only(self) -> None:
        self.assertEqual(self.run_init("be"), [])
        self.assertEqual(self.out("api/main.py"), "app = 1\n")
        self.assertEqual(self.capabilities(), {"schema": 1, "provides": ["api"], "stacks": {"be": ["api"]}})

    def test_ui_and_backend(self) -> None:
        self.assertEqual(self.run_init("ui", "be"), [])
        self.assertEqual(self.capabilities(), {"schema": 1, "provides": ["ui", "api"], "stacks": {"ui": ["ui"], "be": ["api"]}})

    def test_existing_empty_directory_is_accepted(self) -> None:
        self.target.mkdir()
        self.assertEqual(self.run_init(), [])


class CoreRevision(InitCase):
    """The core revision a product records (spec 352 US3, FR-005; #203 E-4)."""

    def setUp(self) -> None:
        super().setUp()
        self.write(".gitignore", "local/\n")
        self.core_git("init", "--quiet", "-b", "develop")
        self.core_git("add", "-A")
        self.core_git("-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "--quiet", "-m", "core")
        self.sha = self.core_git("rev-parse", "HEAD").strip()

    def core_git(self, *args: str) -> str:
        return subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True, text=True).stdout

    def records(self) -> list[str]:
        self.assertEqual(self.run_init("ui"), [])
        profile = re.search(r"^core-commit: (\S+)$", self.out(".factory/factory.yaml"), re.M).group(1)
        return [profile, json.loads(self.out(".factory/factory.lock"))["core"]["commit"],
                json.loads(self.out(".factory/manifest.json"))["core"]["commit"]]

    def test_clean_core_records_the_sha(self) -> None:
        self.assertEqual(self.records(), [self.sha] * 3)
        self.assertIsNone(dirty_warning(self.root, core_commit(self.root)))

    def test_modified_tracked_file_records_dirty(self) -> None:
        self.write("stacks/ui/template/package.json", '{"uncommitted": true}\n')
        self.assertEqual(self.records(), [self.sha + "-dirty"] * 3)
        self.assertIn(f"{self.root} is dirty", dirty_warning(self.root, core_commit(self.root)))

    def test_untracked_file_records_dirty(self) -> None:
        self.write("stacks/ui/template/new.txt", "untracked\n")
        self.assertEqual(self.records(), [self.sha + "-dirty"] * 3)

    def test_ignored_file_alone_keeps_the_sha(self) -> None:
        self.write("local/notes.txt", "ignored\n")
        self.assertEqual(self.records(), [self.sha] * 3)

    def run_cli(self) -> tuple[int, str]:
        """`factory_init.py` in-process with this fixture as core; (exit code, stderr)."""
        errors = io.StringIO()
        with mock.patch.object(factory_init, "CORE", self.root), contextlib.redirect_stderr(errors), \
                contextlib.redirect_stdout(io.StringIO()):
            code = factory_init.main(["--product", "demo", "--stack", "ui", "--skip-speckit", str(self.target)])
        return code, errors.getvalue()

    def test_cli_agents(self) -> None:
        """Spec 462 FR-007: `--agents` is validated like the profile key and written into the profile."""
        self.write("stacks/common/template/.factory/factory.yaml", PROFILE + "agents: {{agents}}\n")
        with mock.patch.object(factory_init, "CORE", self.root), contextlib.redirect_stderr(io.StringIO()):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(factory_init.main(["--product", "demo", "--agents", "claude,cursor", "--skip-speckit", str(self.target)]), 64)
            self.assertIn("  - factory init --agents: unknown agent tool 'cursor'", out.getvalue())
            self.assertFalse(self.target.exists())
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(factory_init.main(["--product", "demo", "--agents", "claude", "--skip-speckit", str(self.target)]), 0)
        self.assertIn("agents: [claude]\n", self.out(".factory/factory.yaml"))
        self.assertTrue((self.target / "CLAUDE.md").is_file())
        self.assertFalse((self.target / ".github/instructions").exists())

    def test_cli_prints_no_warning_for_a_clean_core(self) -> None:
        self.assertEqual(self.run_cli(), (0, ""))

    def test_cli_prints_one_warning_line_for_a_dirty_core(self) -> None:
        self.write("stacks/ui/template/new.txt", "untracked\n")
        code, errors = self.run_cli()
        self.assertEqual(code, 0, errors)
        self.assertEqual(errors.count("\n"), 1, errors)
        self.assertRegex(errors, rf"^warning: the core working tree \S+ is dirty .* records {self.sha}-dirty\n$")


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

    def test_old_ui_key_in_stack(self) -> None:
        self.write("stacks/ui/stack.yaml", "schema: 1\ndirectory: web\nui: true\n")
        self.assertRefused(self.run_init("ui"), "stacks/ui/stack.yaml: ui is replaced by provides: [ui] (ADR-0047)")

    def test_unknown_capability(self) -> None:
        self.write("stacks/ui/stack.yaml", "schema: 1\ndirectory: web\nprovides: [ui, cli]\n")
        self.assertRefused(self.run_init("ui"), "unknown capability 'cli' in provides (known: ui, api)")

    def test_provides_must_be_a_list(self) -> None:
        self.write("stacks/ui/stack.yaml", "schema: 1\ndirectory: web\nprovides: ui\n")
        self.assertRefused(self.run_init("ui"), "provides must be a list of capabilities")

    def test_capability_listed_twice(self) -> None:
        self.write("stacks/ui/stack.yaml", "schema: 1\ndirectory: web\nprovides: [ui, ui]\n")
        self.assertRefused(self.run_init("ui"), "capability 'ui' is listed twice")

    def test_api_needs_directory_api(self) -> None:
        self.write("stacks/be/stack.yaml", "schema: 1\ndirectory: server\nprovides: [api]\n")
        self.assertRefused(self.run_init("be"), "a package that provides api uses directory: api (ADR-0047)")

    def test_two_backends(self) -> None:
        self.write("stacks/be2/stack.yaml", "schema: 1\ndirectory: api\nprovides: [api]\n")
        errors = self.run_init("be", "be2")
        self.assertRefused(errors, "two packages provide `api`: 'be' and 'be2' (one backend per product, ADR-0047")
        self.assertFalse(any("both use directory" in e for e in errors), errors)

    def test_bad_dev_port(self) -> None:
        self.write("stacks/be/stack.yaml", "schema: 1\ndirectory: api\nprovides: [api]\ndev-port: 80\n")
        self.assertRefused(self.run_init("be"), "dev-port must be a port number from 1024 to 65535")

    def test_missing_section(self) -> None:
        (self.root / "stacks/py/sections/structure.md").unlink()
        self.assertRefused(self.run_init("py"), "stacks/py/sections/structure.md is missing")

    def test_missing_common_doc(self) -> None:
        (self.root / "stacks/common/template/docs/tech.md").unlink()
        self.assertRefused(self.run_init("py"), "docs/tech.md is missing")

    def test_stack_managed_path_collides_with_common(self) -> None:
        self.write("stacks/ui/stack.yaml", "schema: 1\ndirectory: web\nprovides: [ui]\nmanaged:\n  - {from: stacks/ui/managed/ci.yml, to: .github/workflows/ci.yml}\n")
        self.assertRefused(self.run_init("ui"), ".github/workflows/ci.yml: produced by both managed stacks/common/managed/ci.yml and managed stacks/ui/managed/ci.yml")

    def test_bad_product_name(self) -> None:
        self.assertRefused(self.run_init(product="Demo App"), "product name")


class Glue(InitCase):
    """Glue of the common layer, switched on by capabilities (spec 193 US3, ADR-0047 rule 4)."""

    def setUp(self) -> None:
        super().setUp()
        self.write("stacks/common/stack.yaml", COMMON + "glue:\n  - {needs: [ui, api], template: glue/ui-api}\n")
        self.write("stacks/common/glue/ui-api/compose.yaml",
                   "api: {{api.directory}}:{{api.dev-port}}\nweb: {{ui.directory}}:{{ui.dev-port}}\n")

    def test_written_when_every_capability_is_provided(self) -> None:
        self.assertEqual(self.run_init("ui", "be"), [])
        self.assertEqual(self.out("compose.yaml"), "api: api:8000\nweb: web:5173\n")

    def test_not_written_when_one_is_missing(self) -> None:
        for stacks in (("ui",), ("be",), ()):
            with self.subTest(stacks=stacks):
                target = self.target.parent / ("p-" + "-".join(stacks or ("none",)))
                self.assertEqual(self.run_init(*stacks, target=target), [])
                self.assertFalse((target / "compose.yaml").exists())

    def test_values_come_from_one_package(self) -> None:
        # two packages provide ui: directory and dev-port both come from the first (spec 193 R1-3)
        self.write("stacks/ui2/stack.yaml", "schema: 1\ndirectory: app\nprovides: [ui]\ndev-port: 3000\n")
        self.write("stacks/ui2/sections/tech.md", "Second UI.\n")
        self.write("stacks/ui2/sections/structure.md", "Second UI layout.\n")
        self.write("stacks/ui/stack.yaml", "schema: 1\ndirectory: web\nprovides: [ui]\n")
        errors = self.run_init("ui", "ui2", "be")
        self.assertTrue(any("{{ui.dev-port}} is not declared" in e for e in errors), errors)

    def test_undeclared_value_is_refused(self) -> None:
        self.write("stacks/be/stack.yaml", "schema: 1\ndirectory: api\nprovides: [api]\n")
        errors = self.run_init("ui", "be")
        self.assertTrue(any("{{api.dev-port}} is not declared" in e for e in errors), errors)
        self.assertFalse(self.target.exists())

    def test_value_of_a_capability_not_needed_is_refused(self) -> None:
        self.write("stacks/common/stack.yaml", COMMON + "glue:\n  - {needs: [api], template: glue/ui-api}\n")
        errors = self.run_init("ui", "be")
        self.assertTrue(any("{{ui.directory}} is not declared" in e for e in errors), errors)

    def test_invalid_entry(self) -> None:
        self.write("stacks/common/stack.yaml", COMMON + "glue:\n  - {needs: [db], template: glue/ui-api}\n")
        errors = self.run_init("ui", "be")
        self.assertTrue(any("glue entry" in e and "non-empty list of capabilities" in e for e in errors), errors)


LOCK = {
    "source": "https://github.com/github/spec-kit",
    "commit": "abc123",
    "script": "sh",
    "integrations": ["claude"],
    "extensions": [{"id": "ai-factory", "source": "speckit/extensions/ai-factory"}],
    "presets": [{"id": "ai-factory-base", "source": "speckit/presets/ai-factory-base", "priority": 10}],
    "bundles": [{"id": "ai-factory", "source": "speckit/bundles/ai-factory"}],
}
CONSTITUTION = "# [PROJECT_NAME] Constitution\n\n**Ratified**: [RATIFICATION_DATE] | **Last Amended**: [LAST_AMENDED_DATE]\n"


class SpecKitLayers(InitCase):
    """Spec Kit install with presets, bundles and the constitution, through a fake runner."""

    def setUp(self) -> None:
        super().setUp()
        self.write(".factory/speckit.lock.json", json.dumps(LOCK, indent=2) + "\n")
        self.write("speckit/extensions/ai-factory/extension.yml", "x\n")
        self.write("speckit/presets/ai-factory-base/preset.yml", "x\n")
        self.write("speckit/presets/ai-factory-base/templates/constitution-template.md", CONSTITUTION)
        self.write("speckit/bundles/ai-factory/bundle.yml", "x\n")
        self.write("speckit/presets/ai-factory-ui/preset.yml", "x\n")
        self.write("speckit/bundles/ai-factory-ui/bundle.yml", "x\n")
        self.commands: list[list[str]] = []

    def runner(self, cmd: list[str], cwd: Path) -> None:
        if cmd[0] == "git":
            subprocess.run(cmd, cwd=cwd, check=True, capture_output=True)
            return
        self.commands.append(cmd[3:])  # drop `uvx --from <source>`

    def init_with_speckit(self, *stacks: str) -> list[str]:
        return init(self.root, Request("demo", stacks, self.target), run=self.runner)

    def test_install_order_without_stack(self) -> None:
        self.assertEqual(self.init_with_speckit(), [])
        root = str(self.root)
        self.assertEqual(self.commands[1:], [
            ["specify", "extension", "add", "--dev", f"{root}/speckit/extensions/ai-factory"],
            ["specify", "preset", "add", "--dev", f"{root}/speckit/presets/ai-factory-base", "--priority", "10"],
            ["specify", "bundle", "install", f"{root}/speckit/bundles/ai-factory", "--offline"],
        ])
        self.assertEqual(self.commands[0][:3], ["specify", "init", "--here"])
        self.assertEqual(json.loads(self.out(".factory/speckit.lock.json")), LOCK)

    def test_install_order_with_two_integrations(self) -> None:
        """The first integration by init, the others by `integration install --force`, the
        extension skills for each through `integration use`, ending on the first (spec 463)."""
        self.write(".factory/speckit.lock.json", json.dumps({**LOCK, "integrations": ["claude", "copilot"]}) + "\n")
        self.assertEqual(self.init_with_speckit(), [])
        root = str(self.root)
        self.assertEqual(self.commands[0][:5], ["specify", "init", "--here", "--integration", "claude"])
        self.assertEqual(self.commands[1:], [
            ["specify", "integration", "install", "copilot", "--script", "sh", "--force"],
            ["specify", "extension", "add", "--dev", f"{root}/speckit/extensions/ai-factory"],
            ["specify", "preset", "add", "--dev", f"{root}/speckit/presets/ai-factory-base", "--priority", "10"],
            ["specify", "bundle", "install", f"{root}/speckit/bundles/ai-factory", "--offline"],
            ["specify", "integration", "use", "copilot"],
            ["specify", "integration", "use", "claude"],
        ])

    def test_agents_select_the_integrations(self) -> None:
        """Spec 462 FR-007: only the integrations the profile's `agents` lists, in the lock's order;
        the template profile records the agents."""
        self.write(".factory/speckit.lock.json", json.dumps({**LOCK, "integrations": ["claude", "copilot"]}) + "\n")
        self.write("stacks/common/template/.factory/factory.yaml", PROFILE + "agents: {{agents}}\n")
        self.assertEqual(init(self.root, Request("demo", (), self.target, agents=("claude",)), run=self.runner), [])
        self.assertEqual(self.commands[0][:5], ["specify", "init", "--here", "--integration", "claude"])
        self.assertFalse(any("copilot" in cmd for cmd in self.commands), self.commands)
        self.assertFalse(any(cmd[1:3] == ["integration", "use"] for cmd in self.commands), self.commands)
        self.assertIn("agents: [claude]\n", self.out(".factory/factory.yaml"))
        self.assertFalse((self.target / ".github/agents").exists())

    def test_copilot_only_installs_copilot_as_the_default(self) -> None:
        self.write(".factory/speckit.lock.json", json.dumps({**LOCK, "integrations": ["claude", "copilot"]}) + "\n")
        self.assertEqual(init(self.root, Request("demo", (), self.target, agents=("copilot",)), run=self.runner), [])
        self.assertEqual(self.commands[0][:5], ["specify", "init", "--here", "--integration", "copilot"])
        self.assertFalse(any("claude" in cmd for cmd in self.commands), self.commands)

    def test_no_integration_for_the_agents_is_an_error(self) -> None:
        errors = init(self.root, Request("demo", (), self.target, agents=("copilot",)), run=self.runner)  # LOCK: claude only
        self.assertTrue(any("no integration of ['claude'] is in the profile's agents ['copilot']" in e for e in errors), errors)

    def test_drift_check_installs_in_the_same_order(self) -> None:
        """`check_speckit_drift.fresh_install` repeats `install_speckit` (a standard-library script
        cannot import the generator); this test keeps the two sequences and the skills directories
        equal (spec 463, review R1-3)."""
        import importlib.util

        from factory import speckit
        from factory.init import install_speckit

        loaded = importlib.util.spec_from_file_location("check_speckit_drift", CORE / "scripts/ci/check_speckit_drift.py")
        drift = importlib.util.module_from_spec(loaded)
        loaded.loader.exec_module(drift)
        self.assertEqual(tuple(drift.SKILLS_DIRS.values()), speckit.SKILLS_DIRS)
        lock = {**LOCK, "integrations": ["claude", "copilot"]}
        self.write(".factory/speckit.lock.json", json.dumps(lock) + "\n")
        install_speckit(self.root, self.target, self.runner, lock["presets"], lock["bundles"])
        ours = self.commands
        theirs: list[list[str]] = []
        with mock.patch.object(drift, "run", lambda cmd, what, cwd=None: theirs.append(cmd[3:])):
            drift.fresh_install(lock, self.target, self.root)
        self.assertEqual(theirs[0][:2], ["specify", "init"])
        self.assertEqual(theirs[0][3:], ours[0][3:])  # `init <dir>` there, `init --here` here
        self.assertEqual(theirs[1:], ours[1:])

    def test_stack_preset_and_bundle(self) -> None:
        self.assertEqual(self.init_with_speckit("ui"), [])
        root = str(self.root)
        self.assertIn(["specify", "preset", "add", "--dev", f"{root}/speckit/presets/ai-factory-ui", "--priority", "5"], self.commands)
        self.assertEqual(self.commands[-1], ["specify", "bundle", "install", f"{root}/speckit/bundles/ai-factory-ui", "--offline"])
        lock = json.loads(self.out(".factory/speckit.lock.json"))
        self.assertEqual([p["id"] for p in lock["presets"]], ["ai-factory-base", "ai-factory-ui"])
        self.assertEqual([b["id"] for b in lock["bundles"]], ["ai-factory", "ai-factory-ui"])

    def test_stack_without_speckit_layers(self) -> None:
        self.assertEqual(self.init_with_speckit("py"), [])
        self.assertFalse(any("ai-factory-py" in " ".join(c) for c in self.commands))

    def test_constitution_written(self) -> None:
        self.assertEqual(self.init_with_speckit(), [])
        today = datetime.date.today().isoformat()
        self.assertEqual(
            self.out(".specify/memory/constitution.md"),
            f"# demo Constitution\n\n**Ratified**: {today} | **Last Amended**: {today}\n",
        )

    def test_skip_speckit_writes_no_constitution(self) -> None:
        self.assertEqual(self.run_init("ui"), [])
        self.assertFalse((self.target / ".specify").exists())
        self.assertEqual(self.commands, [])

    def test_missing_constitution_template(self) -> None:
        (self.root / "speckit/presets/ai-factory-base/templates/constitution-template.md").unlink()
        errors = self.init_with_speckit()
        self.assertTrue(any("constitution-template.md is missing" in e for e in errors), errors)
        self.assertFalse(self.target.exists())

    def test_unfilled_placeholder(self) -> None:
        self.write("speckit/presets/ai-factory-base/templates/constitution-template.md", CONSTITUTION + "[PRINCIPLE_1_NAME]\n")
        errors = self.init_with_speckit()
        self.assertTrue(any("[PRINCIPLE_1_NAME]" in e for e in errors), errors)
        self.assertFalse(self.target.exists())

    def test_missing_layer_source(self) -> None:
        (self.root / "speckit/bundles/ai-factory/bundle.yml").unlink()
        (self.root / "speckit/bundles/ai-factory").rmdir()
        errors = self.init_with_speckit()
        self.assertTrue(any("bundles source speckit/bundles/ai-factory is missing" in e for e in errors), errors)


class CoreSpeckitLayers(unittest.TestCase):
    """Core's own presets and bundles stay consistent (spec 045, ADR-0027)."""

    @staticmethod
    def version(path: Path, key: str) -> str:
        return str(yaml.safe_load(path.read_text(encoding="utf-8"))[key]["version"])

    def test_bundle_pins_equal_component_sources(self) -> None:
        bundles = sorted((CORE / "speckit/bundles").glob("*/bundle.yml"))
        self.assertTrue(bundles)
        for path in bundles:
            provides = yaml.safe_load(path.read_text(encoding="utf-8"))["provides"]
            for ext in provides.get("extensions", []):
                source = CORE / "speckit/extensions" / ext["id"] / "extension.yml"
                self.assertEqual(ext["version"], self.version(source, "extension"), f"{path}: {ext['id']}")
            for preset in provides.get("presets", []):
                source = CORE / "speckit/presets" / preset["id"] / "preset.yml"
                self.assertEqual(preset["version"], self.version(source, "preset"), f"{path}: {preset['id']}")

    def test_stack_layers_name_existing_stacks(self) -> None:
        stacks = {p.parent.name for p in (CORE / "stacks").glob("*/stack.yaml")}
        for kind in ("presets", "bundles"):
            for path in (CORE / "speckit" / kind).glob("ai-factory-*"):
                name = path.name.removeprefix("ai-factory-")
                if name == "base":
                    continue
                self.assertIn(name, stacks, f"{path} names no stack in stacks/")

    def test_constitution_template_has_only_init_placeholders(self) -> None:
        text = (CORE / "speckit/presets/ai-factory-base/templates/constitution-template.md").read_text(encoding="utf-8")
        self.assertEqual(set(re.findall(r"\[[A-Z][A-Z0-9_]*\]", text)), {"[PROJECT_NAME]", "[RATIFICATION_DATE]", "[LAST_AMENDED_DATE]"})

    def test_constitution_template_names_both_tools_generated_files(self) -> None:
        # spec 466 FR-010 (T-66): principle VII names the Copilot files beside the Claude ones
        text = (CORE / "speckit/presets/ai-factory-base/templates/constitution-template.md").read_text(encoding="utf-8")
        principle = text[text.index("### VII."):text.index("### VIII.")]
        for name in (".claude/skills/af-*", ".github/skills/af-*", ".github/agents/af-*", ".github/hooks/af-*",
                     ".github/instructions/af-*", ".github/skills/speckit-*"):
            self.assertIn(f"`{name}`", principle)


class Cli(InitCase):
    def test_missing_product_without_terminal(self) -> None:
        run = subprocess.run(
            [sys.executable, str(INIT), str(self.target)], capture_output=True, text=True, stdin=subprocess.DEVNULL
        )
        # spec 512 US2: the real non-terminal path (stdin from /dev/null) lists the missing parameter
        self.assertEqual(run.returncode, 64, run.stdout + run.stderr)
        self.assertIn(factory_init.MISSING + "\n  - --product (answers: product)\n", run.stdout)
        self.assertNotIn("<target>", run.stdout)
        self.assertFalse(self.target.exists())

    def test_ui_flag_is_gone(self) -> None:
        run = subprocess.run(
            [sys.executable, str(INIT), "--product", "demo", "--ui", "web", "--skip-speckit", str(self.target)],
            capture_output=True, text=True, stdin=subprocess.DEVNULL,
        )
        self.assertEqual(run.returncode, 64, run.stdout + run.stderr)
        self.assertIn("--ui is gone (ADR-0047)", run.stdout)
        self.assertFalse(self.target.exists())

    def test_success_names_the_bootstrap_runbook(self) -> None:
        # spec 096 US2/3: the maintainer is sent to the runbook the product received (core ADR-0042)
        run = subprocess.run(
            [sys.executable, str(INIT), "--product", "demo", "--skip-speckit", str(self.target)],
            capture_output=True, text=True, stdin=subprocess.DEVNULL,
        )
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertIn("docs/runbooks/bootstrap.md", run.stdout)
        self.assertTrue((self.target / "docs/runbooks/bootstrap.md").is_file())

    def test_a_fresh_product_describes_both_tools(self) -> None:
        # spec 466 FR-008–FR-010, FR-012 (T-66): the template names the Copilot files beside the Claude ones and
        # the human's one-time VS Code step in core's runbook
        run = subprocess.run(
            [sys.executable, str(INIT), "--product", "demo", "--skip-speckit", str(self.target)],
            capture_output=True, text=True, stdin=subprocess.DEVNULL,
        )
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        read = lambda rel: (self.target / rel).read_text(encoding="utf-8")  # noqa: E731
        agents = read("AGENTS.md")
        copilot = (".github/skills/af-*", ".github/agents/af-*", ".github/hooks/af-*", ".github/instructions/af-*")
        for name in (*copilot, ".github/skills/speckit-*", ".claude/skills/af-*", "/af-factory",
                     "docs/runbooks/vscode-copilot.md"):
            self.assertIn(name, agents)
        rules = agents[agents.index("- Never edit generated or installed files"):]
        for name in (*copilot, ".github/skills/speckit-*"):
            self.assertIn(f"`{name}`", rules[:rules.index("\n- ", 1)])
        for rel in ("docs/tech.md", "docs/structure.md"):
            for name in (*copilot, ".claude/skills/af-*", ".claude/agents/af-*"):
                self.assertIn(f"`{name}`", read(rel), rel)
        bootstrap = read("docs/runbooks/bootstrap.md")
        step = bootstrap[bootstrap.index("\n9. **VS Code with Copilot**"):bootstrap.index("\n## Emergency")]
        self.assertIn("docs/runbooks/vscode-copilot.md", step)
        self.assertIn("\n8. **Check**", bootstrap)
        self.assertLess(bootstrap.index("\n5. **First push**"), bootstrap.index("\n9. **VS Code with Copilot**"))


class Stdin(io.StringIO):
    """A standard input that is (or is not) a terminal."""

    def __init__(self, terminal: bool) -> None:
        super().__init__()
        self.terminal = terminal

    def isatty(self) -> bool:
        return self.terminal


class NonInteractive(InitCase):
    """Spec 512 (US-47, ADR-0101 S3): every parameter by flag or `--answers`, prompts only at a terminal."""

    def setUp(self) -> None:
        super().setUp()
        self.write("stacks/common/template/.factory/factory.yaml", PROFILE + "agents: {{agents}}\n")
        self.prompts: list[str] = []

    def answers(self, text: str, name: str = "answers.yaml") -> Path:
        path = Path(self._out.name) / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def main(self, *argv: str, terminal: bool = False, replies: tuple[str, ...] = ()) -> tuple[int, str]:
        """`factory_init.main` in-process with this fixture as core; (exit code, stdout). `replies` answer the
        prompts in order; a prompt beyond them fails the test."""
        pending = list(replies)

        def reply(prompt: str) -> str:
            self.prompts.append(prompt)
            if not pending:
                raise AssertionError(f"unexpected prompt {prompt!r}")
            return pending.pop(0)

        out = io.StringIO()
        with mock.patch.object(factory_init, "CORE", self.root), mock.patch.object(sys, "stdin", Stdin(terminal)), \
                mock.patch("builtins.input", reply), contextlib.redirect_stdout(out), \
                contextlib.redirect_stderr(io.StringIO()):
            code = factory_init.main(list(argv))
        self.assertEqual(pending, [], "prompts not shown")
        return code, out.getvalue()

    def profile(self) -> dict:
        return yaml.safe_load(self.out(".factory/factory.yaml"))

    def assert_nothing_written(self) -> None:
        self.assertEqual(sorted(p.name for p in Path(self._out.name).iterdir() if p.suffix != ".yaml"), [])

    def test_help_names_the_answers_file_and_the_error_without_a_terminal(self) -> None:
        """FR-013: `--help` carries the answers keys with their types and the error without a terminal."""
        out = io.StringIO()
        with contextlib.redirect_stdout(out), self.assertRaises(SystemExit):
            factory_init.main(["--help"])
        text = " ".join(out.getvalue().split())
        for part in ("--answers", "`product` (string)", "`target` (string;", "`stacks` (list of strings)",
                     "`agents` (list of strings)", "`skip-speckit` (boolean)", "A flag beats the file",
                     "without one init lists the missing parameters, writes nothing and exits 64"):
            self.assertIn(part, text)

    # US1: an agent creates a product from an answers file

    def test_answers_file_creates_the_product_without_a_prompt(self) -> None:
        path = self.answers(f"product: demo\ntarget: {self.target}\nstacks: [ui]\nagents: [claude]\nskip-speckit: true\n")
        code, out = self.main("--answers", str(path))
        self.assertEqual(code, 0, out)
        self.assertIn(f"[ok] factory init: {self.target.resolve()}", out)
        profile = self.profile()
        self.assertEqual((profile["product"], profile["stacks"], profile["agents"]), ("demo", ["ui"], ["claude"]))
        self.assertTrue((self.target / "web/package.json").is_file())
        self.assertFalse((self.target / ".github/instructions").exists())
        self.assertEqual(self.prompts, [])

    def test_answers_file_with_the_required_keys_takes_the_defaults(self) -> None:
        path = self.answers(f"product: demo\ntarget: {self.target}\n")
        code, out = self.main("--answers", str(path), "--skip-speckit")
        self.assertEqual(code, 0, out)
        self.assertEqual((self.profile()["stacks"], self.profile()["agents"]), ([], ["claude", "copilot"]))

    def test_flags_beat_the_answers_file(self) -> None:
        path = self.answers(f"product: other\ntarget: {self.target.parent / 'elsewhere'}\nstacks: [ui]\nagents: [claude]\n"
                            "skip-speckit: true\n")
        code, out = self.main("--answers", str(path), "--product", "demo", "--stack", "be", "--agents", "copilot",
                              str(self.target))
        self.assertEqual(code, 0, out)
        profile = self.profile()
        self.assertEqual((profile["product"], profile["stacks"], profile["agents"]), ("demo", ["be"], ["copilot"]))
        self.assertTrue((self.target / "api/main.py").is_file())
        self.assertFalse((self.target / "web").exists())
        self.assertFalse((self.target.parent / "elsewhere").exists())

    def test_relative_target_resolves_against_the_current_directory(self) -> None:
        path = self.answers("product: demo\ntarget: rel/product\nskip-speckit: true\n", name="answers/a.yaml")
        with contextlib.chdir(self._out.name):
            code, out = self.main("--answers", str(path))
        self.assertEqual(code, 0, out)
        self.assertTrue((Path(self._out.name) / "rel/product/.factory/factory.yaml").is_file())
        self.assertFalse((path.parent / "rel").exists())

    # US2: without a terminal, a missing parameter is a clear error and nothing is written

    def test_missing_parameters_without_a_terminal(self) -> None:
        code, out = self.main("--skip-speckit")
        self.assertEqual(code, 64, out)
        self.assertEqual(out, f"{factory_init.MISSING}\n  - --product (answers: product)\n  - <target> (answers: target)\n")
        self.assert_nothing_written()
        self.assertEqual(self.prompts, [])

    def test_only_the_missing_parameter_is_listed(self) -> None:
        code, out = self.main("--skip-speckit", str(self.target))
        self.assertEqual(code, 64, out)
        self.assertEqual(out, f"{factory_init.MISSING}\n  - --product (answers: product)\n")
        self.assertFalse(self.target.exists())

    def test_missing_parameters_from_the_answers_file_are_listed_too(self) -> None:
        path = self.answers("stacks: [ui]\n")
        code, out = self.main("--answers", str(path))
        self.assertEqual(code, 64, out)
        self.assertIn("  - --product (answers: product)\n  - <target> (answers: target)\n", out)
        self.assert_nothing_written()

    def test_invalid_agents_and_a_missing_product_in_one_run(self) -> None:
        code, out = self.main("--agents", "claude,cursor", "--skip-speckit", str(self.target))
        self.assertEqual(code, 64, out)
        self.assertIn("[FAIL] factory init: invalid --agents\n  - factory init --agents: unknown agent tool 'cursor'", out)
        self.assertIn(f"{factory_init.MISSING}\n  - --product (answers: product)\n", out)
        self.assertFalse(self.target.exists())

    # US3: a wrong answers file is refused before anything is written

    def refused(self, text: str | None, *expected: str, terminal: bool = False) -> None:
        path = Path(self._out.name) / "missing.yaml" if text is None else self.answers(text)
        code, out = self.main("--answers", str(path), "--product", "demo", str(self.target), terminal=terminal)
        self.assertEqual(code, 64, out)
        self.assertIn(f"[FAIL] factory init: invalid --answers {path}\n", out)
        for line in expected:
            self.assertIn(f"  - {line}", out)
        self.assertFalse(self.target.exists())
        self.assertEqual(self.prompts, [])

    def test_unknown_key_is_named_with_the_known_keys(self) -> None:
        self.refused("stack: [ui]\nui: web\n", "unknown key 'stack' (known: product, target, stacks, agents, skip-speckit)",
                     "unknown key 'ui'")

    def test_wrong_types_are_all_named(self) -> None:
        self.refused("product: 12\nstacks: ui\nskip-speckit: 'yes'\ntarget: ''\n",
                     "product must be a non-empty string, not 12", "stacks must be a list of strings, not 'ui'",
                     "skip-speckit must be true or false, not 'yes'", "target must be a non-empty string, not ''")

    def test_unreadable_or_malformed_files_are_refused(self) -> None:
        for text, expected in ((None, "cannot read the file: "), ("product: [demo\n", "not valid YAML: "),
                               ("", "the answers must be a mapping of product, target, stacks, agents, skip-speckit, not NoneType"),
                               ("- demo\n", "the answers must be a mapping of product, target, stacks, agents, skip-speckit, not list")):
            with self.subTest(text=text):
                self.prompts.clear()
                self.refused(text, expected)

    def test_agents_follow_the_rules_of_the_flag(self) -> None:
        self.refused("agents: [cursor]\n", "agents: unknown agent tool 'cursor' (known: claude, copilot)")
        self.refused("agents: []\n", "agents must be a non-empty list of claude, copilot (ADR-0087), not []")

    def test_a_wrong_file_is_refused_at_a_terminal_without_a_prompt(self) -> None:
        self.refused("stack: [ui]\n", "unknown key 'stack'", terminal=True)

    # US4: a human at a terminal is still asked

    def test_terminal_asks_for_what_is_missing(self) -> None:
        code, out = self.main("--skip-speckit", str(self.target), terminal=True, replies=("demo", "ui", "claude"))
        self.assertEqual(code, 0, out)
        self.assertEqual([prompt.split(" ")[0] for prompt in self.prompts], ["Product", "Stacks,", "Agent"])
        self.assertEqual(self.prompts[2], "Agent tools, comma-separated [claude,copilot]: ")
        profile = self.profile()
        self.assertEqual((profile["product"], profile["stacks"], profile["agents"]), ("demo", ["ui"], ["claude"]))

    def test_terminal_empty_agents_answer_takes_both(self) -> None:
        code, out = self.main("--skip-speckit", str(self.target), terminal=True, replies=("demo", "", ""))
        self.assertEqual(code, 0, out)
        self.assertEqual((self.profile()["stacks"], self.profile()["agents"]), ([], ["claude", "copilot"]))

    def test_terminal_asks_nothing_when_the_required_values_are_given(self) -> None:
        path = self.answers(f"product: demo\ntarget: {self.target}\nskip-speckit: true\n")
        code, out = self.main("--answers", str(path), terminal=True)
        self.assertEqual(code, 0, out)
        self.assertEqual(self.prompts, [])

    def test_terminal_does_not_ask_for_given_values(self) -> None:
        path = self.answers("stacks: []\n")
        code, out = self.main("--answers", str(path), "--agents", "claude", "--skip-speckit", str(self.target),
                              terminal=True, replies=("demo",))
        self.assertEqual(code, 0, out)
        self.assertEqual(len(self.prompts), 1)
        self.assertEqual((self.profile()["stacks"], self.profile()["agents"]), ([], ["claude"]))

    def test_terminal_target_prompt_defaults_to_the_repository_name(self) -> None:
        with contextlib.chdir(self._out.name):
            code, out = self.main("--product", "demo", "--stack", "ui", "--agents", "claude", "--skip-speckit",
                                  terminal=True, replies=("",))
        self.assertEqual(code, 0, out)
        self.assertEqual(self.prompts, ["Target directory [ai-factory-demo]: "])
        self.assertTrue((Path(self._out.name) / "ai-factory-demo/.factory/factory.yaml").is_file())

    def test_terminal_invalid_agents_answer_is_refused(self) -> None:
        code, out = self.main("--skip-speckit", str(self.target), terminal=True, replies=("demo", "", "cursor"))
        self.assertEqual(code, 64, out)
        self.assertIn("[FAIL] factory init: invalid agent tools\n  - factory init --agents: unknown agent tool 'cursor'", out)
        self.assertFalse(self.target.exists())


if __name__ == "__main__":
    unittest.main()
