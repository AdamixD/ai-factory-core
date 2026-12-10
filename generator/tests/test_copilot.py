"""The `copilot` target and the profile key `agents` (spec 462; FR-58, ADR-0087, ADR-0091)."""

from __future__ import annotations

import contextlib
import io
from pathlib import Path

import factory_sync
from factory import compare, sync
from factory.agents import TOOLS
from factory.profile import AGENT_TOOLS, load_profile, parse_agents
from factory.targets.copilot import TOOL_NAMES

from .helpers import RepoCase, agent, policy

COPILOT = (".github/instructions", ".github/skills/af-demo", ".github/agents")
REVIEWER = agent("af-reviewer", "tools: Read, Grep, Glob, Bash, Agent, Write, Edit\nmetadata:\n  author: core\n")


class CopilotCase(RepoCase):
    def setUp(self) -> None:
        super().setUp()
        self.write("agents/af-reviewer.md", REVIEWER)

    def profile(self, agents: str | None) -> None:
        line = "" if agents is None else f"agents: {agents}\n"
        self.write(".factory/factory.yaml", f"schema: 1\nproduct: demo\nstacks: [py]\n{line}")

    def files(self, prefix: str) -> list[str]:
        base = self.root / prefix
        return sorted(p.relative_to(self.root).as_posix() for p in base.rglob("*") if p.is_file()) if base.exists() else []


class ProfileKey(CopilotCase):
    """FR-001: `agents:` lists claude and copilot; a missing key means both."""

    def test_missing_key_means_both(self) -> None:
        profile, errors = load_profile(self.root)
        self.assertEqual(errors, [])
        self.assertEqual(profile.agents, ("claude", "copilot"))

    def test_values_in_canonical_order(self) -> None:
        self.assertEqual(parse_agents(["copilot", "claude"]), (("claude", "copilot"), []))
        self.assertEqual(parse_agents(["copilot"]), (("copilot",), []))

    def test_invalid_values_name_the_key(self) -> None:
        for value, fragment in (([], "non-empty list"), ("claude", "non-empty list"), ([1], "non-empty list"),
                                (None, "non-empty list"), (["cursor"], "unknown agent tool 'cursor'"),
                                (["claude", "claude"], "'claude' is listed twice"),
                                (["cursor", "cursor"], "unknown agent tool 'cursor'")):
            with self.subTest(value=value):
                agents, errors = parse_agents(value)
                self.assertEqual(agents, AGENT_TOOLS)
                self.assertIn("agents", errors[0])
                self.assertIn(fragment, errors[0])
                self.assertEqual(len(errors), 2 if value == ["cursor", "cursor"] else 1, errors)
        self.assertIn("'cursor' is listed twice", parse_agents(["cursor", "cursor"])[1][1])

    def test_invalid_profile_writes_nothing(self) -> None:
        self.profile("[claude, cursor]")
        result = sync(self.root)
        self.assertTrue(any(".factory/factory.yaml: agents: unknown agent tool 'cursor'" in e for e in result.errors), result.errors)
        self.assertFalse((self.root / ".claude/rules").exists())
        self.assertFalse((self.root / ".github/instructions").exists())


class Output(CopilotCase):
    """FR-002 to FR-004: instructions, skills and agents for Copilot from the same sources."""

    def setUp(self) -> None:
        super().setUp()
        self.write("policies/ui/POLICY.md", policy("ui", "[ui]", [("GR-UI-001", "MUST", "No stack has ui files.")]))
        self.assertEqual(sync(self.root).errors, [])

    def test_instructions_apply_to_the_domain_globs(self) -> None:
        text = self.read(".github/instructions/af-logging.instructions.md")
        self.assertTrue(text.startswith('---\napplyTo: "py/src/**/*.py"\n---\n# Logging (generated from policies/logging/POLICY.md – do not edit)\n'), text)
        claude = self.read(".claude/rules/af-logging.md")
        self.assertEqual(text.split("---\n", 2)[2], claude.split("---\n", 2)[2])  # the same body

    def test_several_globs_are_comma_separated(self) -> None:
        self.write("policies/errors/POLICY.md", policy("errors", "[source, contract]", [("GR-ERR-001", "MUST", "A.")]))
        sync(self.root)
        self.assertIn('applyTo: "py/src/**/*.py,py/contracts/**/*.yaml"\n', self.read(".github/instructions/af-errors.instructions.md"))

    def test_always_policy_applies_everywhere(self) -> None:
        text = self.read(".github/instructions/af-secrets.instructions.md")
        self.assertTrue(text.startswith('---\napplyTo: "**"\n---\n# Secrets'), text)
        self.assertEqual(text.split("---\n", 2)[2], self.read(".claude/rules/af-secrets.md"))

    def test_domain_without_globs_gets_no_file(self) -> None:
        self.assertFalse((self.root / ".github/instructions/af-ui.instructions.md").exists())
        self.assertFalse((self.root / ".claude/rules/af-ui.md").exists())

    def test_skills_are_the_same_byte_copies(self) -> None:
        for rel in ("SKILL.md", "references/notes.md"):
            self.assertEqual((self.root / ".github/skills/af-demo" / rel).read_bytes(), (self.root / "skills/af-demo" / rel).read_bytes())
        self.assertEqual(self.files(".github/skills"), [".github/skills/af-demo/SKILL.md", ".github/skills/af-demo/references/notes.md"])

    def test_agent_frontmatter_for_copilot_and_the_same_body(self) -> None:
        text = self.read(".github/agents/af-reviewer.agent.md")
        head, body = text.split("---\n", 2)[1:]
        self.assertEqual(head, "name: af-reviewer\n"
                               'description: "Test agent af-reviewer. Use when testing the generator."\n'
                               "tools: [read, search, execute, agent, edit]\n"
                               "include-custom-instructions: true\n")
        self.assertEqual(body, REVIEWER.split("---\n", 2)[2])
        for field in ("metadata", "model", "handoffs", "agents:", "argument-hint"):
            self.assertNotIn(field, head)

    def test_agent_without_tools_and_with_skills(self) -> None:
        self.write("agents/af-reviewer.md", agent("af-reviewer", "skills: [af-demo]\n"))
        sync(self.root)
        head = self.read(".github/agents/af-reviewer.agent.md").split("---\n", 2)[1]
        self.assertNotIn("tools", head)
        self.assertIn("skills: [af-demo]\ninclude-custom-instructions: true\n", head)

    def test_every_source_tool_has_a_copilot_name(self) -> None:
        self.assertEqual(set(TOOL_NAMES), set(TOOLS))
        self.assertEqual(TOOL_NAMES["Agent"], "agent")  # the delegation tool (ADR-0091)

    def test_check_reports_changes_and_orphans_of_the_target(self) -> None:
        self.assertEqual(compare(self.root)[0].changes, [])
        self.write(".github/agents/af-reviewer.agent.md", "edited\n")
        (self.root / ".github/instructions/af-secrets.instructions.md").unlink()
        self.write(".github/instructions/af-old.instructions.md", "old\n")
        self.write(".github/skills/af-gone/SKILL.md", "gone\n")
        result = compare(self.root)[0]
        self.assertEqual(result.differs, [".github/agents/af-reviewer.agent.md"])
        self.assertEqual(result.missing, [".github/instructions/af-secrets.instructions.md"])
        self.assertEqual(result.orphaned, [".github/instructions/af-old.instructions.md", ".github/skills/af-gone/SKILL.md"])
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(factory_sync.main(["--check", "--root", str(self.root)]), 1)
        self.assertIn("  - .github/skills/af-gone/SKILL.md: no source (orphaned)", out.getvalue())

    def test_sync_removes_orphans_and_keeps_foreign_files(self) -> None:
        self.write(".github/skills/af-gone/references/x.md", "gone\n")
        self.write(".github/skills/speckit-plan/SKILL.md", "installed by Spec Kit\n")
        self.write(".github/instructions/team.instructions.md", "ours\n")
        self.write(".github/agents/team.agent.md", "ours\n")
        sync(self.root)
        self.assertFalse((self.root / ".github/skills/af-gone").exists())
        self.assertTrue((self.root / ".github/skills").is_dir())
        for rel in (".github/skills/speckit-plan/SKILL.md", ".github/instructions/team.instructions.md", ".github/agents/team.agent.md"):
            self.assertTrue((self.root / rel).is_file(), rel)


class Selection(CopilotCase):
    """FR-005: the profile selects the targets; a target not selected leaves only orphans."""

    def test_claude_only_removes_the_copilot_files(self) -> None:
        self.assertEqual(sync(self.root).errors, [])
        self.write(".github/skills/speckit-plan/SKILL.md", "installed by Spec Kit\n")
        self.profile("[claude]")
        self.assertEqual(sorted(compare(self.root)[0].orphaned), sorted(
            [*self.files(".github/instructions"), *self.files(".github/skills/af-demo"), *self.files(".github/agents")]))
        self.assertEqual(sync(self.root).errors, [])
        for rel in COPILOT:
            self.assertEqual(self.files(rel), [], rel)
        self.assertTrue((self.root / ".github/skills/speckit-plan/SKILL.md").is_file())
        self.assertTrue((self.root / ".claude/agents/af-reviewer.md").is_file())
        self.assertEqual(compare(self.root)[0].changes, [])

    def test_copilot_only_removes_the_claude_files_and_keeps_the_shared_ones(self) -> None:
        self.profile("[copilot]")
        self.write("CLAUDE.md", "@AGENTS.md\n")
        self.write(".claude/rules/af-old.md", "old\n")
        self.assertEqual(sync(self.root).errors, [])
        self.assertFalse((self.root / "CLAUDE.md").exists())
        self.assertEqual(self.files(".claude/rules"), [])
        self.assertEqual(self.files(".claude/agents"), [])
        self.assertTrue((self.root / ".claude/skills/speckit-plan/SKILL.md").is_file())  # Spec Kit's
        self.assertTrue((self.root / ".factory/file-classes.json").is_file())  # tool-neutral
        self.assertTrue((self.root / ".github/agents/af-reviewer.agent.md").is_file())

    def test_core_profile_selects_both(self) -> None:
        core = Path(__file__).resolve().parents[2]
        profile, errors = load_profile(core)
        self.assertEqual(errors, [])
        self.assertEqual(profile.agents, ("claude", "copilot"))
