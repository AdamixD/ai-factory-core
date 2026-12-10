"""Claude target, sync and --check (spec US1, US2; ADR-0017 "Confirmation")."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from factory import build, compare, index, sync
from factory.policies import load_policies
from factory.profile import load_profile

from .helpers import SKILL, RepoCase, policy

GENERATOR = Path(__file__).resolve().parents[1] / "factory_sync.py"
CORE = Path(__file__).resolve().parents[2]


class ClaudeTarget(RepoCase):
    def test_path_scoped_policy_gets_paths(self) -> None:
        sync(self.root)
        text = self.read(".claude/rules/af-logging.md")
        self.assertTrue(text.startswith('---\npaths:\n  - "py/src/**/*.py"\n---\n'))
        self.assertIn("- GR-LOG-001 MUST: Log JSON.", text)
        self.assertIn("- GR-LOG-002 SHOULD: Name events.", text)
        self.assertIn("  # Incorrect", text)
        self.assertNotIn("Rationale", text)

    def test_always_policy_has_no_frontmatter(self) -> None:
        sync(self.root)
        text = self.read(".claude/rules/af-secrets.md")
        self.assertTrue(text.startswith("# Secrets (generated from policies/secrets/POLICY.md – do not edit)\n"))
        self.assertNotIn("paths", text)
        self.assertNotIn("Always on", text)

    def test_one_file_per_policy(self) -> None:
        sync(self.root)
        rules = sorted(p.name for p in (self.root / ".claude/rules").iterdir())
        self.assertEqual(rules, ["af-logging.md", "af-secrets.md"])

    def test_several_classes_and_stacks_merge_globs(self) -> None:
        self.write(".factory/factory.yaml", "stacks: [py, ts]\n")
        self.write("stacks/ts/stack.yaml", 'schema: 1\ndirectory: web\nfile-classes:\n  source: ["src/**/*.{ts,tsx}", "src/**/*.js"]\n')
        self.write("policies/errors/POLICY.md", policy("errors", "[source, contract]", [("GR-ERR-001", "MUST", "A.")]))
        sync(self.root)
        text = self.read(".claude/rules/af-errors.md")
        self.assertTrue(
            text.startswith(
                '---\npaths:\n  - "py/src/**/*.py"\n  - "web/src/**/*.{ts,tsx}"\n  - "web/src/**/*.js"\n'
                '  - "py/contracts/**/*.yaml"\n---\n'
            ),
            text,
        )

    def test_no_stack_no_scoped_rules(self) -> None:
        self.write(".factory/factory.yaml", "stacks: []\n")
        sync(self.root)
        self.assertFalse((self.root / ".claude/rules/af-logging.md").exists())
        self.assertTrue((self.root / ".claude/rules/af-secrets.md").exists())

    def test_scope_selects_policies(self) -> None:
        self.write("stacks/ts/stack.yaml", "schema: 1\ndirectory: web\n")
        self.write("policies/react/POLICY.md", policy("react", "[source]", [("GR-RCT-001", "MUST", "A.")], scope="stack:ts"))
        self.write("policies/api/POLICY.md", policy("api", "[source]", [("GR-API-001", "MUST", "A.")], scope="type:service"))
        sync(self.root)
        self.assertFalse((self.root / ".claude/rules/af-react.md").exists())
        self.assertFalse((self.root / ".claude/rules/af-api.md").exists())
        self.write(".factory/factory.yaml", "type: service\nstacks: [py]\n")
        sync(self.root)
        self.assertTrue((self.root / ".claude/rules/af-api.md").exists())

    def scoped_logging(self) -> None:
        text = policy("logging", "[source]", [("GR-LOG-001", "MUST", "Log JSON."), ("GR-LOG-002", "SHOULD", "Name events.")])
        self.write("policies/logging/POLICY.md", text.replace("**MUST** – Log JSON.", "**MUST** (scope: type:service) – Log JSON."))

    def test_scope_note_filters_rules(self) -> None:
        """ADR-0058, per-rule scope: a rule reaches a repository only when its note selects it."""
        self.scoped_logging()
        sync(self.root)
        text = self.read(".claude/rules/af-logging.md")
        self.assertNotIn("GR-LOG-001", text)
        self.assertIn("- GR-LOG-002 SHOULD: Name events.", text)
        self.write(".factory/factory.yaml", "type: service\nstacks: [py]\n")
        sync(self.root)
        text = self.read(".claude/rules/af-logging.md")
        self.assertIn("- GR-LOG-001 MUST: Log JSON.", text)
        self.assertNotIn("scope:", text)

    def test_policy_without_applicable_rules_is_not_written(self) -> None:
        text = policy("api", "[source]", [("GR-API-001", "MUST", "A.")]).replace("**MUST** – A.", "**MUST** (scope: type:service) – A.")
        self.write("policies/api/POLICY.md", text)
        sync(self.root)
        self.assertFalse((self.root / ".claude/rules/af-api.md").exists())
        self.assertEqual(compare(self.root)[0].changes, [])

    def test_unknown_stack_is_an_error(self) -> None:
        self.write(".factory/factory.yaml", "stacks: [go]\n")
        result = sync(self.root)
        self.assertTrue(any("unknown stack 'go'" in e for e in result.errors))
        self.assertFalse((self.root / ".claude/rules").exists())

    def test_skills_are_copied_and_speckit_untouched(self) -> None:
        sync(self.root)
        for rel in ("SKILL.md", "references/notes.md"):
            self.assertEqual(
                (self.root / ".claude/skills/af-demo" / rel).read_bytes(), (self.root / "skills/af-demo" / rel).read_bytes()
            )
        self.assertEqual(self.read(".claude/skills/speckit-plan/SKILL.md"), "installed by Spec Kit\n")

    def test_claude_md_is_exactly_the_import(self) -> None:
        self.write("CLAUDE.md", "# hand-written\n")
        sync(self.root)
        self.assertEqual(self.read("CLAUDE.md"), "@AGENTS.md\n")

    def test_invalid_skill_fails(self) -> None:
        self.write("skills/af-bad/SKILL.md", SKILL.format(name="af-bad").replace("---\n#", "user-invocable: true\n---\n#"))
        result = sync(self.root)
        self.assertTrue(any("skills/af-bad" in e and "user-invocable" in e for e in result.errors), result.errors)

    def test_skill_without_prefix_fails(self) -> None:
        self.write("skills/merge/SKILL.md", SKILL.format(name="merge"))
        self.assertTrue(any("start with 'af-'" in e for e in sync(self.root).errors))


def scoped_skill(name: str, scope: str) -> str:
    return SKILL.format(name=name).replace("\n---\n#", f"\nmetadata:\n  scope: \"{scope}\"\n---\n#", 1)


class SkillSelection(RepoCase):
    """Skills selected by `metadata.scope` (spec 041 US1, ADR-0026)."""

    def setUp(self) -> None:
        super().setUp()
        self.write("stacks/react/stack.yaml", "schema: 1\ndirectory: web\nprovides: [ui]\n")
        self.write("skills/af-product/SKILL.md", scoped_skill("af-product", "kind:product"))
        self.write("skills/af-ui/SKILL.md", scoped_skill("af-ui", "stack:react"))

    def generated(self) -> list[str]:
        base = self.root / ".claude/skills"
        return sorted(p.name for p in base.iterdir() if p.name.startswith("af-"))

    def test_core_gets_only_org_skills_and_loses_product_skills(self) -> None:
        self.write(".factory/factory.yaml", "kind: product\nstacks: [react]\n")
        self.write("stacks/common/stack.yaml", "schema: 1\n")
        self.assertEqual(sync(self.root).errors, [])
        self.assertEqual(self.generated(), ["af-demo", "af-product", "af-ui"])
        self.write(".factory/factory.yaml", "kind: core\nstacks: []\n")
        result = sync(self.root)
        self.assertEqual(result.errors, [])
        self.assertEqual(self.generated(), ["af-demo"])
        self.assertIn(".claude/skills/af-product/SKILL.md", result.orphaned)

    def test_product_without_the_stack_skips_stack_skills(self) -> None:
        self.write(".factory/factory.yaml", "kind: product\nstacks: []\n")
        self.write("stacks/common/stack.yaml", "schema: 1\n")
        self.assertEqual(sync(self.root).errors, [])
        self.assertEqual(self.generated(), ["af-demo", "af-product"])

    def test_selectors_are_or(self) -> None:
        self.write("skills/af-ui/SKILL.md", scoped_skill("af-ui", "kind:core stack:react"))
        self.write(".factory/factory.yaml", "kind: core\nstacks: []\n")
        sync(self.root)
        self.assertEqual(self.generated(), ["af-demo", "af-ui"])

    def test_unknown_stack_or_kind_fails_and_writes_nothing(self) -> None:
        for scope, fragment in (("stack:vue", "unknown stack"), ("kind:service", "unknown kind"), ("team", "scope selector 'team'")):
            with self.subTest(scope=scope):
                self.write("skills/af-ui/SKILL.md", scoped_skill("af-ui", scope))
                result = sync(self.root)
                self.assertTrue(any("skills/af-ui/SKILL.md" in e and fragment in e for e in result.errors), result.errors)
                self.assertFalse((self.root / ".claude/skills/af-demo").exists())

    def test_skill_without_scope_goes_everywhere(self) -> None:
        for profile in ("kind: core\nstacks: []\n", "stacks: [py]\n"):
            with self.subTest(profile=profile):
                self.write(".factory/factory.yaml", profile)
                sync(self.root)
                self.assertIn("af-demo", self.generated())


class CheckAndOrphans(RepoCase):
    def setUp(self) -> None:
        super().setUp()
        sync(self.root)

    def test_idempotent(self) -> None:
        self.assertEqual(sync(self.root).changes, [])
        self.assertEqual(compare(self.root)[0].changes, [])

    def test_edited_missing_and_orphaned_files_are_reported(self) -> None:
        self.write(".claude/rules/af-secrets.md", "edited\n")
        (self.root / ".claude/skills/af-demo/references/notes.md").unlink()
        self.write(".claude/rules/af-old.md", "old\n")
        self.write(".claude/skills/af-old/SKILL.md", "old\n")
        result = compare(self.root)[0]
        self.assertEqual(result.differs, [".claude/rules/af-secrets.md"])
        self.assertEqual(result.missing, [".claude/skills/af-demo/references/notes.md"])
        self.assertEqual(result.orphaned, [".claude/rules/af-old.md", ".claude/skills/af-old/SKILL.md"])

    def test_sync_removes_orphans_only_in_owned_paths(self) -> None:
        self.write(".claude/skills/af-old/references/x.md", "old\n")
        self.write(".claude/rules/team.md", "local rule\n")
        self.write(".claude/settings.json", "{}\n")
        sync(self.root)
        self.assertFalse((self.root / ".claude/skills/af-old").exists())
        self.assertTrue((self.root / ".claude/skills").is_dir())
        self.assertEqual(self.read(".claude/rules/team.md"), "local rule\n")
        self.assertEqual(self.read(".claude/settings.json"), "{}\n")

    def test_cli_check(self) -> None:
        ok = subprocess.run([sys.executable, str(GENERATOR), "--check", "--root", str(self.root)], capture_output=True, text=True)
        self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
        self.write(".claude/rules/af-secrets.md", "edited\n")
        bad = subprocess.run([sys.executable, str(GENERATOR), "--check", "--root", str(self.root)], capture_output=True, text=True)
        self.assertEqual(bad.returncode, 1)
        self.assertIn(".claude/rules/af-secrets.md: differs", bad.stdout)
        self.assertIn("run: uv run generator/factory_sync.py", bad.stdout)


class Layers(RepoCase):
    """Stack directories and the common layer (F1.6 PR 1, ADR-0022)."""

    def setUp(self) -> None:
        super().setUp()
        self.write("stacks/common/stack.yaml", 'schema: 1\nfile-classes:\n  contract: ["contracts/**"]\n')
        self.write("policies/errors/POLICY.md", policy("errors", "[contract]", [("GR-ERR-001", "MUST", "A.")]))

    def test_product_gets_common_globs_first(self) -> None:
        self.write(".factory/factory.yaml", "kind: product\nstacks: [py]\n")
        sync(self.root)
        text = self.read(".claude/rules/af-errors.md")
        self.assertTrue(text.startswith('---\npaths:\n  - "contracts/**"\n  - "py/contracts/**/*.yaml"\n---\n'), text)

    def test_core_does_not_get_common(self) -> None:
        self.write(".factory/factory.yaml", "kind: core\nstacks: []\n")
        sync(self.root)
        self.assertFalse((self.root / ".claude/rules/af-errors.md").exists())

    def test_common_is_never_listed(self) -> None:
        self.write(".factory/factory.yaml", "kind: product\nstacks: [common]\n")
        self.assertTrue(any("never listed" in e for e in sync(self.root).errors))

    def test_stack_needs_a_directory(self) -> None:
        self.write("stacks/py/stack.yaml", "schema: 1\nfile-classes: {}\n")
        self.assertTrue(any("directory must be one path segment" in e for e in sync(self.root).errors))

    def test_common_has_no_directory(self) -> None:
        self.write("stacks/common/stack.yaml", "schema: 1\ndirectory: base\n")
        self.write(".factory/factory.yaml", "kind: product\nstacks: []\n")
        self.assertTrue(any("has no directory" in e for e in sync(self.root).errors))


class SeparateTarget(RepoCase):
    """Core sources, product profile and output (`--target`, F1.6 PR 1)."""

    def setUp(self) -> None:
        super().setUp()
        self._product = tempfile.TemporaryDirectory()
        self.product = Path(self._product.name)
        (self.product / ".factory").mkdir()
        (self.product / ".factory/factory.yaml").write_text("kind: product\nstacks: []\n", encoding="utf-8")
        self.write("stacks/common/stack.yaml", "schema: 1\n")
        self.write("skills/af-demo/evals/evals.json", "{}\n")

    def tearDown(self) -> None:
        self._product.cleanup()
        super().tearDown()

    def test_output_goes_to_the_target_only(self) -> None:
        result = sync(self.root, self.product)
        self.assertEqual(result.errors, [])
        self.assertTrue((self.product / ".claude/skills/af-demo/SKILL.md").is_file())
        self.assertTrue((self.product / ".claude/rules/af-secrets.md").is_file())
        self.assertEqual((self.product / "CLAUDE.md").read_text(), "@AGENTS.md\n")
        self.assertFalse((self.root / ".claude/rules").exists())
        self.assertEqual(compare(self.root, self.product)[0].changes, [])

    def test_evals_are_not_distributed(self) -> None:
        sync(self.root, self.product)
        self.assertFalse((self.product / ".claude/skills/af-demo/evals").exists())

    def test_cli_target(self) -> None:
        run = subprocess.run(
            [sys.executable, str(GENERATOR), "--root", str(self.root), "--target", str(self.product)], capture_output=True, text=True
        )
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertTrue((self.product / "CLAUDE.md").is_file())


class FileClasses(RepoCase):
    """Class `data` and the published `.factory/file-classes.json` (spec 057 FR-010, ADR-0030)."""

    def setUp(self) -> None:
        super().setUp()
        self.write(
            "stacks/common/stack.yaml",
            'schema: 1\nfile-classes:\n  contract: ["contracts/**"]\n  data: ["docs/data-model.md", "docs/domain-model.md"]\n',
        )
        self.write("stacks/web/stack.yaml", 'schema: 1\ndirectory: web\nfile-classes:\n  source: ["src/**"]\n')

    def classes(self) -> dict:
        return json.loads(self.read(".factory/file-classes.json"))

    def test_core_gets_empty_classes(self) -> None:
        self.write(".factory/factory.yaml", "kind: core\nstacks: []\n")
        sync(self.root)
        self.assertEqual(self.classes(), {"schema": 1, "classes": {"contract": [], "data": [], "source": [], "ui": []}})

    def test_product_gets_common_and_prefixed_stack_globs(self) -> None:
        self.write(".factory/factory.yaml", "kind: product\nstacks: [web]\n")
        sync(self.root)
        self.assertEqual(
            self.classes()["classes"],
            {"contract": ["contracts/**"], "data": ["docs/data-model.md", "docs/domain-model.md"], "source": ["web/src/**"], "ui": []},
        )
        self.assertTrue(self.read(".factory/file-classes.json").endswith("}\n"))

    def test_edited_file_classes_are_drift(self) -> None:
        sync(self.root)
        self.write(".factory/file-classes.json", "{}\n")
        self.assertEqual(compare(self.root)[0].differs, [".factory/file-classes.json"])
        sync(self.root)
        self.assertEqual(compare(self.root)[0].changes, [])

    def test_data_class_in_applies_to(self) -> None:
        self.write(".factory/factory.yaml", "kind: product\nstacks: []\n")
        self.write("policies/schema/POLICY.md", policy("schema", "[data]", [("GR-SCH-001", "MUST", "A.")]))
        result = sync(self.root)
        self.assertEqual(result.errors, [])
        self.assertTrue(
            self.read(".claude/rules/af-schema.md").startswith('---\npaths:\n  - "docs/data-model.md"\n  - "docs/domain-model.md"\n---\n')
        )

    def test_unknown_class_in_stack_still_fails(self) -> None:
        self.write("stacks/web/stack.yaml", 'schema: 1\ndirectory: web\nfile-classes:\n  schema: ["db/**"]\n')
        self.write(".factory/factory.yaml", "kind: product\nstacks: [web]\n")
        self.assertTrue(any("unknown file class 'schema'" in e and "data" in e for e in sync(self.root).errors))


class UiFileClass(RepoCase):
    """Class `ui` (spec 061 FR-001, ADR-0037)."""

    def setUp(self) -> None:
        super().setUp()
        self.write("stacks/common/stack.yaml", "schema: 1\n")
        self.write(
            "stacks/web/stack.yaml",
            'schema: 1\ndirectory: web\nprovides: [ui]\nfile-classes:\n  source: ["src/**"]\n  ui: ["src/**", "e2e/**", "index.html"]\n',
        )
        self.write("stacks/api/stack.yaml", 'schema: 1\ndirectory: api\nfile-classes:\n  source: ["src/**"]\n')

    def classes(self) -> dict:
        return json.loads(self.read(".factory/file-classes.json"))["classes"]

    def test_ui_stack_publishes_prefixed_ui_globs(self) -> None:
        self.write(".factory/factory.yaml", "kind: product\nstacks: [api, web]\n")
        self.assertEqual(sync(self.root).errors, [])
        self.assertEqual(self.classes()["ui"], ["web/src/**", "web/e2e/**", "web/index.html"])

    def test_product_without_ui_stack_has_empty_ui(self) -> None:
        self.write(".factory/factory.yaml", "kind: product\nstacks: [api]\n")
        self.assertEqual(sync(self.root).errors, [])
        self.assertEqual(self.classes()["ui"], [])

    def test_ui_class_refused_without_provides_ui(self) -> None:
        self.write("stacks/api/stack.yaml", 'schema: 1\ndirectory: api\nfile-classes:\n  ui: ["src/**"]\n')
        self.write(".factory/factory.yaml", "kind: product\nstacks: [api]\n")
        self.assertTrue(any("file class 'ui' needs provides: [ui]" in e for e in sync(self.root).errors))

    def test_core_publishes_its_own_globs(self) -> None:
        self.write(".factory/factory.yaml", 'kind: core\nstacks: []\nfile-classes:\n  ui: ["stacks/web/catalogue/**", "design/**"]\n')
        self.assertEqual(sync(self.root).errors, [])
        self.assertEqual(self.classes()["ui"], ["stacks/web/catalogue/**", "design/**"])

    def test_profile_file_classes_refused_for_products(self) -> None:
        self.write(".factory/factory.yaml", 'kind: product\nstacks: [web]\nfile-classes:\n  ui: ["other/**"]\n')
        self.assertTrue(any("file-classes is allowed only for kind: core" in e for e in sync(self.root).errors))

    def test_core_unknown_class_fails(self) -> None:
        self.write(".factory/factory.yaml", 'kind: core\nstacks: []\nfile-classes:\n  schema: ["db/**"]\n')
        self.assertTrue(any("unknown file class 'schema'" in e for e in sync(self.root).errors))


class CorePolicyScope(unittest.TestCase):
    """Core's policies for product profiles (ADR-0058 "Confirmation", US-08 #186)."""

    def rules(self, stacks: str) -> dict[str, str]:
        with tempfile.TemporaryDirectory() as tmp:
            product = Path(tmp)
            (product / ".factory").mkdir()
            (product / ".factory/factory.yaml").write_text(f"kind: product\nstacks: [{stacks}]\n", encoding="utf-8")
            expected, _, errors = build(CORE, product)
        self.assertEqual(errors, [])
        return {rel: content.decode() for rel, content in expected.items() if rel.startswith(".claude/rules/")}

    def test_react_product_gets_no_api_error_rules(self) -> None:
        rules = self.rules("react")
        errors = rules[".claude/rules/af-errors.md"]
        self.assertIn("- GR-ERR-001 MUST:", errors)
        self.assertIn("- GR-ERR-002 MUST:", errors)
        self.assertNotIn("GR-ERR-003", errors)
        self.assertNotIn("GR-ERR-004", errors)
        self.assertNotIn(".claude/rules/af-logging.md", rules)

    def test_api_product_gets_the_api_error_rules_without_the_note(self) -> None:
        errors = self.rules("fastapi")[".claude/rules/af-errors.md"]
        for rule in ("GR-ERR-001", "GR-ERR-002", "GR-ERR-003", "GR-ERR-004"):
            self.assertIn(f"- {rule} MUST:", errors)
        self.assertNotIn("scope:", errors)


class CorePoliciesIndex(unittest.TestCase):
    """`.factory/policies.md` from core's policies (ADR-0058 "Confirmation", spec 187 SC-001)."""

    def setUp(self) -> None:
        self._product = tempfile.TemporaryDirectory()
        self.product = Path(self._product.name)
        (self.product / ".factory").mkdir()

    def tearDown(self) -> None:
        self._product.cleanup()

    def profile(self, stacks: str) -> None:
        (self.product / ".factory/factory.yaml").write_text(f"kind: product\nstacks: [{stacks}]\n", encoding="utf-8")

    def index(self, stacks: str) -> str:
        self.profile(stacks)
        expected, _, errors = build(CORE, self.product)
        self.assertEqual(errors, [])
        return expected[index.INDEX].decode()

    def test_every_rule_that_applies_is_listed_with_its_checks(self) -> None:
        policies, errors = load_policies(CORE)
        self.assertEqual(errors, [])
        for stacks in ("react", "fastapi", "react, fastapi"):
            with self.subTest(stacks=stacks):
                text = self.index(stacks)
                profile, found = load_profile(CORE, self.product)
                self.assertEqual(found, [])
                applicable = {rule.id: rule for p in profile.policies(policies) if profile.paths(p) != () or p.skill is not None for rule in p.rules}
                self.assertEqual(set(re.findall(r"^### (GR-[A-Z]+-\d{3})$", text, re.MULTILINE)), set(applicable))
                for rule_id, rule in applicable.items():
                    entry = text[text.index(f"### {rule_id}\n") :].split("\n### ", 1)[0].split("\n## ", 1)[0]
                    self.assertIn(f"**{rule.severity}** – {rule.sentence}", entry)
                    self.assertIn(f"Rationale: {rule.rationale}", entry)
                    if rule.severity == "MUST":  # CI `MUST coverage` guarantees a check in the layers a product receives
                        self.assertIn("Checks:\n- ", entry, rule_id)

    def test_us2_1_standards_axis_reads_the_index_in_a_product(self) -> None:
        """Spec 187 US2/1: without generated rules the axis reads the file the generator writes."""
        source = CORE / "skills/af-code-review/references/axis-standards.md"
        text = source.read_text(encoding="utf-8")
        step = text[text.index("In a tool\n   without generated rules") :].split("\n3. ", 1)[0]
        self.assertIn(f"in a product, read `{index.INDEX}`", step)
        self.assertIn("in core, read `policies/<domain>/POLICY.md`", step)
        copy = CORE / ".claude/skills/af-code-review/references/axis-standards.md"
        self.assertEqual(copy.read_bytes(), source.read_bytes())

    def test_react_product_has_no_api_error_rules(self) -> None:
        text = self.index("react")
        self.assertIn("### GR-ERR-001", text)
        self.assertNotIn("### GR-ERR-003", text)
        self.assertNotIn("### GR-ERR-004", text)
        self.assertNotIn("## logging", text)

    def test_api_product_lists_the_logging_checks_and_artefact(self) -> None:
        text = self.index("fastapi")
        entry = text[text.index("### GR-LOG-001\n") :].split("\n### ", 1)[0]
        self.assertIn("`api/tests/rules/test_logging_rules.py:", entry)
        self.assertIn("(policies/logging/log-entry.schema.json)", text)

    def test_core_sync_writes_no_index(self) -> None:
        expected, existing, errors = build(CORE)
        self.assertEqual(errors, [])
        self.assertFalse(any(rel.startswith(".factory/policies") for rel in set(expected) | existing))

    def test_orphaned_artefact_is_removed_and_check_reports_the_index(self) -> None:
        self.profile("fastapi")
        self.assertEqual(sync(CORE, self.product).errors, [])
        schema = self.product / ".factory/policies/logging/log-entry.schema.json"
        self.assertEqual(schema.read_bytes(), (CORE / "policies/logging/log-entry.schema.json").read_bytes())
        (self.product / index.INDEX).write_text("edited\n", encoding="utf-8")
        run = [sys.executable, str(GENERATOR), "--check", "--root", str(CORE), "--target", str(self.product)]
        bad = subprocess.run(run, capture_output=True, text=True)
        self.assertEqual(bad.returncode, 1)
        self.assertIn(".factory/policies.md: differs", bad.stdout)
        self.profile("react")
        self.assertIn(".factory/policies/logging/log-entry.schema.json", compare(CORE, self.product)[0].orphaned)
        sync(CORE, self.product)
        self.assertFalse((self.product / ".factory/policies").exists())
        self.assertEqual(subprocess.run(run, capture_output=True, text=True).returncode, 0)


if __name__ == "__main__":
    unittest.main()
