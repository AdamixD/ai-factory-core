"""Agent target: tool-neutral `agents/af-*.md` → `.claude/agents/af-*.md` (spec 052, ADR-0029)."""

from __future__ import annotations

import tempfile
from pathlib import Path

from factory import compare, sync

from .helpers import AGENT, SKILL, RepoCase, agent


def scoped_skill(name: str, scope: str) -> str:
    return SKILL.format(name=name).replace("\n---\n#", f"\nmetadata:\n  scope: \"{scope}\"\n---\n#", 1)


class AgentCase(RepoCase):
    def setUp(self) -> None:
        super().setUp()
        self.write("stacks/common/stack.yaml", "schema: 1\n")
        self.write("stacks/react/stack.yaml", "schema: 1\ndirectory: web\nprovides: [ui]\n")

    def generated(self, root: Path | None = None) -> list[str]:
        base = (root or self.root) / ".claude/agents"
        return sorted(p.name for p in base.iterdir()) if base.is_dir() else []

    def errors_for(self, source: str, *, name: str = "af-review") -> list[str]:
        self.write(f"agents/{name}.md", source)
        result = sync(self.root)
        self.assertFalse((self.root / ".claude").joinpath("rules").exists(), "nothing is written on errors")
        return result.errors

    def assertError(self, source: str, fragment: str, *, name: str = "af-review") -> None:
        errors = self.errors_for(source, name=name)
        self.assertTrue(any(f"agents/{name}.md" in e and fragment in e for e in errors), errors)


class Selection(AgentCase):
    """US1: byte copies of the agents the profile selects."""

    def test_org_agent_is_a_byte_copy(self) -> None:
        source = self.write("agents/af-review.md", agent("af-review", 'tools: Read, Grep, Glob\nskills: [af-demo]\nmetadata:\n  author: core\n'))
        self.write(".factory/factory.yaml", "kind: core\nstacks: []\n")
        self.assertEqual(sync(self.root).errors, [])
        self.assertEqual((self.root / ".claude/agents/af-review.md").read_bytes(), source.read_bytes())

    def test_kind_product_agent_only_in_products(self) -> None:
        self.write("agents/af-product.md", agent("af-product", 'metadata:\n  scope: "kind:product"\n'))
        self.write(".factory/factory.yaml", "kind: core\nstacks: []\n")
        self.assertEqual(sync(self.root).errors, [])
        self.assertEqual(self.generated(), [])
        with tempfile.TemporaryDirectory() as tmp:
            product = Path(tmp)
            (product / ".factory").mkdir()
            (product / ".factory/factory.yaml").write_text("kind: product\nstacks: []\n", encoding="utf-8")
            self.assertEqual(sync(self.root, product).errors, [])
            self.assertEqual(self.generated(product), ["af-product.md"])

    def test_stack_agent_follows_the_profile(self) -> None:
        self.write("agents/af-ui.md", agent("af-ui", 'metadata:\n  scope: "stack:react"\n'))
        self.write(".factory/factory.yaml", "kind: product\nstacks: [react]\n")
        sync(self.root)
        self.assertEqual(self.generated(), ["af-ui.md"])
        self.write(".factory/factory.yaml", "kind: product\nstacks: []\n")
        result = sync(self.root)
        self.assertEqual(self.generated(), [])
        self.assertIn(".claude/agents/af-ui.md", result.orphaned)

    def test_no_agents_directory_changes_nothing(self) -> None:
        sync(self.root)
        self.assertFalse((self.root / ".claude/agents").exists())
        self.assertEqual(compare(self.root)[0].changes, [])

    def test_litter_is_ignored(self) -> None:
        self.write("agents/.DS_Store", "x")
        self.write("agents/af-review.md", agent("af-review"))
        self.assertEqual(sync(self.root).errors, [])
        self.assertEqual(self.generated(), ["af-review.md"])


class Validation(AgentCase):
    """US2: every broken source fails sync, names the file and writes nothing."""

    def test_unknown_fields(self) -> None:
        for field in ("model: sonnet\n", "permissionMode: plan\n", "claude:\n  effort: high\n"):
            with self.subTest(field=field):
                key = field.split(":")[0]
                self.assertError(agent("af-review", field), f"field {key!r} is not allowed")

    def test_name(self) -> None:
        self.assertError(agent("af-other"), "name 'af-other' must equal the file name 'af-review'")
        self.assertError(AGENT.replace("name: {name}\n", "").format(name="x", extra=""), "name is required")
        self.assertError(agent("review"), "must start with 'af-'", name="review")
        self.assertError(agent("af-x--y"), "lowercase letters, digits and single hyphens", name="af-x--y")
        self.assertError(agent("af-review").replace("name: af-review", "name: Af-Review"), "lowercase letters")

    def test_frontmatter(self) -> None:
        self.assertError("You review.\n", "must start with YAML frontmatter")
        self.assertError("---\nname: af-review\n", "must start with YAML frontmatter")
        self.assertError("---\nname: [af-review\n---\nbody\n", "frontmatter is not valid YAML")
        self.assertError("---\n- a\n---\nbody\n", "frontmatter must be a mapping")

    def test_description_and_body(self) -> None:
        self.assertError(agent("af-review").replace("Test agent af-review. Use when testing the generator.", '""'), "description must be a non-empty string")
        self.assertError(AGENT.format(name="af-review", extra="").split("You review")[0], "body (the prompt) must not be empty")
        self.assertError(agent("af-review") + "x" * 30_000, "at most 30000 characters")

    def test_tools(self) -> None:
        self.assertError(agent("af-review", "tools: Read, Task\n"), "tool 'Task' is not allowed")
        self.assertError(agent("af-review", "tools: Read, Read\n"), "tool 'Read' is listed twice")
        self.assertError(agent("af-review", "tools: Read,\n"), "tools must be")
        self.assertError(agent("af-review", "tools: [Read, Grep]\n"), "tools must be")

    def test_reviewer_needs_no_preloaded_skill(self) -> None:
        """T-65 (ADR-0091): af-reviewer names its checklist and severities itself, without `skills:`."""
        text = (Path(__file__).resolve().parents[2] / "agents/af-reviewer.md").read_text(encoding="utf-8")
        frontmatter, body = text.split("---", 2)[1:]
        self.assertNotIn("skills:", frontmatter)
        self.assertIn("tools: Read, Grep, Glob, Bash", frontmatter)
        self.assertIn("references/axis-<axis>.md", body)
        for level in ("P0", "P1", "P2", "P3"):
            self.assertIn(level, body)

    def test_agent_tool_is_allowed(self) -> None:
        """ADR-0091: a worker may delegate, so `Agent` is an allowed tool."""
        source = self.write("agents/af-worker.md", agent("af-worker", "tools: Read, Agent\n"))
        self.write(".factory/factory.yaml", "kind: core\nstacks: []\n")
        self.assertEqual(sync(self.root).errors, [])
        self.assertEqual((self.root / ".claude/agents/af-worker.md").read_bytes(), source.read_bytes())

    def test_skills(self) -> None:
        self.assertError(agent("af-review", "skills: af-demo\n"), "skills must be a list")
        self.assertError(agent("af-review", "skills: [af-missing]\n"), "skill 'af-missing' is not a skill in skills/")
        self.assertError(agent("af-review", "skills: [af-demo, af-demo]\n"), "skill 'af-demo' is listed twice")
        many = ", ".join(f"af-s{i}" for i in range(33))
        self.assertError(agent("af-review", f"skills: [{many}]\n"), "at most 32")

    def test_skill_must_be_selected_with_the_agent(self) -> None:
        self.write("skills/af-ui/SKILL.md", scoped_skill("af-ui", "stack:react"))
        self.write(".factory/factory.yaml", "kind: core\nstacks: []\n")
        self.assertError(agent("af-review", "skills: [af-ui]\n"), "skill 'af-ui' is not selected for this repository")
        # an agent that is not selected is not checked against the profile
        self.write("agents/af-review.md", agent("af-review", 'skills: [af-ui]\nmetadata:\n  scope: "stack:react"\n'))
        self.assertEqual(sync(self.root).errors, [])

    def test_metadata(self) -> None:
        self.assertError(agent("af-review", "metadata: core\n"), "metadata must be a mapping of strings")
        self.assertError(agent("af-review", "metadata:\n  version: 1\n"), "metadata must be a mapping of strings")
        self.assertError(agent("af-review", 'metadata:\n  scope: "team"\n'), "scope selector 'team'")
        self.assertError(agent("af-review", 'metadata:\n  scope: "stack:vue"\n'), "unknown stack")

    def test_only_af_markdown_files(self) -> None:
        self.write("agents/README.md", "# agents\n")
        self.assertTrue(any("agents/README.md" in e and "af-<name>.md" in e for e in sync(self.root).errors))
        (self.root / "agents/README.md").unlink()
        self.write("agents/af-dir/x.md", "x\n")
        self.assertTrue(any("agents/af-dir" in e for e in sync(self.root).errors))


class CheckAndOrphans(AgentCase):
    """US3: `--check` and orphan removal cover `.claude/agents/af-*`."""

    def setUp(self) -> None:
        super().setUp()
        self.write("agents/af-review.md", agent("af-review"))
        self.write("agents/af-plan.md", agent("af-plan"))
        sync(self.root)

    def test_idempotent(self) -> None:
        self.assertEqual(sync(self.root).changes, [])

    def test_differs_missing_orphaned(self) -> None:
        self.write(".claude/agents/af-review.md", "edited\n")
        (self.root / ".claude/agents/af-plan.md").unlink()
        self.write(".claude/agents/af-old.md", "old\n")
        result = compare(self.root)[0]
        self.assertEqual(result.differs, [".claude/agents/af-review.md"])
        self.assertEqual(result.missing, [".claude/agents/af-plan.md"])
        self.assertEqual(result.orphaned, [".claude/agents/af-old.md"])

    def test_sync_removes_only_owned_orphans(self) -> None:
        self.write(".claude/agents/af-old.md", "old\n")
        self.write(".claude/agents/team.md", "local agent\n")
        sync(self.root)
        self.assertFalse((self.root / ".claude/agents/af-old.md").exists())
        self.assertEqual(self.read(".claude/agents/team.md"), "local agent\n")
        for rel in ("agents/af-review.md", "agents/af-plan.md"):
            (self.root / rel).unlink()
        sync(self.root)
        self.assertEqual(self.generated(), ["team.md"])
