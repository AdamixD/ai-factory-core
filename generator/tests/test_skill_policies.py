"""Skill-loaded policies: `applies-to: [skill:<name>]` (spec 510 US4, FR-012, FR-013; ADR-0100)."""

from __future__ import annotations

import tempfile
from pathlib import Path

from factory import compare, index, sync
from factory.policies import load_policies
from factory.profile import load_profile
from factory.targets import rules_body

from .helpers import SKILL, RepoCase, policy

RULES = [("GR-CRD-001", "SHOULD", "Only the lead asks the human."), ("GR-CRD-002", "SHOULD", "Reports are short.")]
CLAUDE_COPY = ".claude/skills/af-demo/references/policy-coordination.md"
COPILOT_COPY = ".github/skills/af-demo/references/policy-coordination.md"


class SkillPolicies(RepoCase):
    def setUp(self) -> None:
        super().setUp()
        self.write("policies/coordination/POLICY.md", policy("coordination", "[skill:af-demo]", RULES))

    def coordination(self):
        policies, errors = load_policies(self.root)
        self.assertEqual(errors, [])
        return next(p for p in policies if p.domain == "coordination")

    def assertSyncError(self, fragment: str) -> None:
        result = sync(self.root)
        self.assertTrue(any(fragment in e for e in result.errors), f"{fragment!r} not in {result.errors}")
        self.assertFalse((self.root / CLAUDE_COPY).exists())

    def test_parsed_as_skill_loaded(self) -> None:
        coordination = self.coordination()
        self.assertEqual((coordination.skill, coordination.applies_to, coordination.always), ("af-demo", (), False))

    def test_rendered_into_both_copies_of_the_skill(self) -> None:
        result = sync(self.root)
        self.assertEqual(result.errors, [])
        body = rules_body(self.coordination())
        self.assertEqual(self.read(CLAUDE_COPY), body)
        self.assertEqual(self.read(COPILOT_COPY), body)
        self.assertIn("- GR-CRD-001 SHOULD: Only the lead asks the human.", body)
        self.assertEqual(self.read(".claude/skills/af-demo/references/notes.md"), "notes\n")  # the source's files stay

    def test_no_rules_or_instructions_file(self) -> None:
        sync(self.root)
        self.assertFalse((self.root / ".claude/rules/af-coordination.md").exists())
        self.assertFalse((self.root / ".github/instructions/af-coordination.instructions.md").exists())
        self.assertTrue((self.root / ".claude/rules/af-secrets.md").exists())  # other policies unchanged

    def test_check_reports_a_changed_or_missing_copy(self) -> None:
        sync(self.root)
        self.write(CLAUDE_COPY, "edited\n")
        (self.root / COPILOT_COPY).unlink()
        result, _ = compare(self.root)
        self.assertIn(CLAUDE_COPY, result.differs)
        self.assertIn(COPILOT_COPY, result.missing)

    def test_unselected_skill_renders_nowhere(self) -> None:
        skill = SKILL.format(name="af-demo").replace("---\n# af-demo", "metadata:\n  scope: kind:core\n---\n# af-demo")
        self.write("skills/af-demo/SKILL.md", skill)
        self.write(".factory/factory.yaml", "schema: 1\nproduct: demo\nkind: product\nstacks: [py]\n")
        self.write("stacks/common/stack.yaml", "schema: 1\n")
        result = sync(self.root)
        self.assertEqual(result.errors, [])
        self.assertFalse((self.root / CLAUDE_COPY).exists())
        self.assertFalse((self.root / COPILOT_COPY).exists())

    def test_mix_with_a_file_class_fails(self) -> None:
        self.write("policies/coordination/POLICY.md", policy("coordination", "[skill:af-demo, source]", RULES))
        self.assertSyncError("applies-to must be")

    def test_mix_with_always_fails(self) -> None:
        self.write("policies/coordination/POLICY.md", policy("coordination", "[skill:af-demo, always]", RULES))
        self.assertSyncError("applies-to must be")

    def test_two_skills_fail(self) -> None:
        self.write("policies/coordination/POLICY.md", policy("coordination", "[skill:af-demo, skill:af-other]", RULES))
        self.assertSyncError("applies-to must be")

    def test_bad_skill_name_fails(self) -> None:
        self.write("policies/coordination/POLICY.md", policy("coordination", "[skill:Demo]", RULES))
        self.assertSyncError("is not a skill name")

    def test_unknown_skill_fails(self) -> None:
        self.write("policies/coordination/POLICY.md", policy("coordination", "[skill:af-missing]", RULES))
        self.assertSyncError("policies/coordination/POLICY.md: applies-to names skill 'af-missing', which is not in skills/")

    def test_clash_with_a_file_of_the_skill_fails(self) -> None:
        self.write("skills/af-demo/references/policy-coordination.md", "hand-written\n")
        self.assertSyncError("skills/af-demo/references/policy-coordination.md is generated from policies/coordination/POLICY.md")


class SkillPolicyIndex(RepoCase):
    """A product's policies index lists a skill-loaded policy's rules like any other (FR-013)."""

    def setUp(self) -> None:
        super().setUp()
        self.write("policies/coordination/POLICY.md", policy("coordination", "[skill:af-demo]", RULES))
        self.write("stacks/common/stack.yaml", "schema: 1\n")
        self._product = tempfile.TemporaryDirectory()
        self.product = Path(self._product.name)
        (self.product / ".factory").mkdir()
        (self.product / ".factory/factory.yaml").write_text("kind: product\nstacks: [py]\n", encoding="utf-8")

    def tearDown(self) -> None:
        self._product.cleanup()
        super().tearDown()

    def test_index_lists_the_rules(self) -> None:
        policies, errors = load_policies(self.root)
        profile, found = load_profile(self.root, self.product)
        self.assertEqual(errors + found, [])
        out, errors = index.render(self.root, profile.policies(policies), profile)
        self.assertEqual(errors, [])
        text = out[index.INDEX].decode()
        self.assertIn("## coordination\n\nSource: `policies/coordination/POLICY.md` version 0.1.0. Applies: loaded by skill `af-demo`.", text)
        self.assertIn("### GR-CRD-001\n\n**SHOULD** – Only the lead asks the human.", text)
