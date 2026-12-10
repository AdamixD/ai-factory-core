"""The `sync/` exemption helper (spec 199 FR-009, US5; plan B.1, I3; ADR-0064).

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HELPER = Path(__file__).resolve().parents[1] / "ci" / "sync_exemption.py"
sys.path.insert(0, str(HELPER.parent))
import sync_exemption  # noqa: E402

ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}
BRANCH = "sync/57-core-v0.2.0"


def manifest(*paths: str, tag: str | None = "v0.2.0") -> str:
    return json.dumps({"schema": 1, "core": {"tag": tag, "commit": "0" * 40},
                       "files": {path: "a" * 64 for path in sorted(paths)}}, indent=2) + "\n"


def lock(tag: str | None = "v0.2.0") -> str:
    return json.dumps({"schema": 1, "core": {"repository": "AdamixD/ai-factory-core", "tag": tag,
                                             "commit": "0" * 40}}, indent=2) + "\n"


class Repo(unittest.TestCase):
    """A product on develop with a manifest of v0.1.0, then a sync branch."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.git("init", "-q", "-b", "develop")
        self.write("scripts/ci/check_commits.py", "v1\n")
        self.write("scripts/ci/old.py", "v1\n")
        self.write("docs/a.md", "a\n")
        self.write("src/app.py", "a\n")
        self.write(".specify/memory/constitution.md", "c\n")
        self.write(".factory/manifest.json", manifest("scripts/ci/check_commits.py", "scripts/ci/old.py", tag="v0.1.0"))
        self.write(".factory/factory.lock", lock("v0.1.0"))
        self.commit("seed")
        self.git("switch", "-q", "-c", BRANCH)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def git(self, *args: str) -> str:
        return subprocess.run(["git", *args], cwd=self.root, env=ENV, check=True, capture_output=True,
                              text=True).stdout.strip()

    def write(self, rel: str, text: str) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def commit(self, message: str = "chore: #57 sync ai-factory-core v0.2.0") -> None:
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", message)

    def sync(self, *extra: str, tag: str | None = "v0.2.0", files: tuple[str, ...] = ("scripts/ci/check_commits.py",)) -> None:
        """The sync commit: a managed file changed, the manifest and the lock at `tag`, plus `extra` paths."""
        for rel in (*files, *extra):
            self.write(rel, "v2\n")
        self.write(".factory/manifest.json", manifest(*files, tag=tag))
        self.write(".factory/factory.lock", lock(tag))
        self.commit()

    def run_helper(self, branch: str = BRANCH, *extra: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, str(HELPER), "--base", "develop", "--head-branch", branch, *extra],
                              cwd=self.root, capture_output=True, text=True)

    def decide(self, branch: str = BRANCH) -> tuple[bool, str]:
        cwd = os.getcwd()
        os.chdir(self.root)
        try:
            return sync_exemption.exemption("develop", "HEAD", branch)
        finally:
            os.chdir(cwd)


class SyncExemption(Repo):
    def test_sync_pull_request_is_exempt(self) -> None:
        self.sync()
        result = self.run_helper()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines()[0], "exempt=true")
        self.assertTrue(result.stdout.splitlines()[1].startswith("reason="))

    def test_extra_file_is_not_exempt(self) -> None:
        self.sync("src/app.py")
        exempt, reason = self.decide()
        self.assertFalse(exempt)
        self.assertIn("src/app.py", reason)
        self.assertIn("exempt=false", self.run_helper().stdout)

    def test_docs_change_is_not_exempt(self) -> None:
        self.sync("docs/a.md")
        self.assertFalse(self.decide()[0])

    def test_wrong_branch_forms_are_not_exempt(self) -> None:
        self.sync()
        for branch in ("sync/core-v0.2.0", "sync/57-x", "sync/57-core-abc123", "sync/057-core-v0.2.0",
                       "sync/57-core-v0.2", "feat/57-core-v0.2.0", "sync/57-core-v0.2.0-x", ""):
            with self.subTest(branch=branch):
                exempt, reason = self.decide(branch)
                self.assertFalse(exempt)
                self.assertIn("sync/<issue>-core-vX.Y.Z", reason)

    def test_branch_pattern(self) -> None:
        match = sync_exemption.SYNC_BRANCH.match("sync/57-core-v0.2.0")
        self.assertEqual(match.groups(), ("57", "0.2.0"))

    def test_lock_tag_mismatch_is_not_exempt(self) -> None:
        self.sync(tag="v0.3.0")
        exempt, reason = self.decide()
        self.assertFalse(exempt)
        self.assertIn("v0.3.0", reason)
        self.assertIn("v0.2.0", reason)

    def test_unreleased_lock_is_not_exempt(self) -> None:
        self.sync(tag=None)
        self.assertFalse(self.decide()[0])

    def test_no_manifest_is_not_exempt(self) -> None:
        self.sync()
        self.git("rm", "-q", ".factory/manifest.json")
        self.commit()
        exempt, reason = self.decide()
        self.assertFalse(exempt)
        self.assertIn(".factory/manifest.json", reason)

    def test_no_lock_is_not_exempt(self) -> None:
        self.sync()
        self.git("rm", "-q", ".factory/factory.lock")
        self.commit()
        exempt, reason = self.decide()
        self.assertFalse(exempt)
        self.assertIn(".factory/factory.lock", reason)

    def test_invalid_lock_is_not_exempt(self) -> None:
        self.sync()
        self.write(".factory/factory.lock", "{not json\n")
        self.commit()
        self.assertFalse(self.decide()[0])

    def test_file_removed_by_the_sync_is_listed_in_the_base_manifest(self) -> None:
        self.git("rm", "-q", "scripts/ci/old.py")
        self.sync()  # the new manifest no longer lists scripts/ci/old.py
        exempt, reason = self.decide()
        self.assertTrue(exempt, reason)

    def test_file_in_neither_manifest_is_not_exempt(self) -> None:
        self.git("rm", "-q", "src/app.py")
        self.sync()
        self.assertFalse(self.decide()[0])

    def test_speckit_paths_are_exempt(self) -> None:
        self.sync(".specify/templates/spec-template.md", ".claude/skills/speckit-specify/SKILL.md")
        exempt, reason = self.decide()
        self.assertTrue(exempt, reason)

    def test_data_model_package_is_exempt_and_schema_sql_is_not(self) -> None:
        """ADR-0068 point 6: the sync step regenerates the package; a DDL change takes the full path."""
        self.sync("docs/generated/data-model/Model_Tables.csv", "docs/generated/data-model/model.json")
        exempt, reason = self.decide()
        self.assertTrue(exempt, reason)
        self.write("docs/generated/schema.sql", "-- changed\n")
        self.commit()
        exempt, reason = self.decide()
        self.assertFalse(exempt)
        self.assertIn("docs/generated/schema.sql", reason)

    def test_constitution_change_is_not_exempt(self) -> None:
        self.sync(".specify/memory/constitution.md")
        exempt, reason = self.decide()
        self.assertFalse(exempt)
        self.assertIn(".specify/memory/constitution.md", reason)

    def test_template_override_is_not_exempt(self) -> None:
        self.sync(".specify/templates/overrides/spec-template.md")
        self.assertFalse(self.decide()[0])

    def test_speckit_path_rule(self) -> None:
        cases = {".specify/scripts/bash/x.sh": True, ".claude/skills/speckit-plan/SKILL.md": True,
                 ".claude/skills/speckit-plan/references/a.md": True, ".claude/skills/af-pr/SKILL.md": False,
                 ".specify/memory/constitution.md": False, ".specify/templates/overrides/a.md": False,
                 "x/.specify/a": False, ".specifyx/a": False,
                 # the copilot integration (spec 463)
                 ".github/skills/speckit-plan/SKILL.md": True, ".github/skills/speckit-ai-factory-feature/SKILL.md": True,
                 ".specify/integrations/copilot.manifest.json": True, ".github/skills/af-pr/SKILL.md": False,
                 ".github/workflows/ci.yml": False, ".github/hooks/speckit.json": False, ".vscode/settings.json": False}
        for path, expected in cases.items():
            with self.subTest(path=path):
                self.assertEqual(sync_exemption.speckit_path(path), expected)

    def test_change_on_the_base_after_branching_is_not_counted(self) -> None:
        self.sync()
        self.git("switch", "-q", "develop")
        self.write("src/app.py", "base\n")
        self.commit("feat: #3 base change")
        self.git("switch", "-q", BRANCH)
        self.assertTrue(self.decide()[0])

    # --- review round 1 (R1-1, R1-2, R1-11) ---

    BLOCK = "<!-- AI-FACTORY:BEGIN -->\ngenerated {}\n<!-- AI-FACTORY:END -->\n"

    def agents_base(self, text: str) -> None:
        self.git("switch", "-q", "develop")
        self.write("AGENTS.md", text)
        self.commit("docs: #3 agents")
        self.git("switch", "-q", BRANCH)
        self.git("reset", "-q", "--hard", "develop")

    def test_agents_block_change_is_exempt(self) -> None:
        self.agents_base("# AGENTS\n\nlocal\n\n" + self.BLOCK.format(1) + "\ntail\n")
        self.write("AGENTS.md", "# AGENTS\n\nlocal\n\n" + self.BLOCK.format(2) + "\ntail\n")
        self.sync(files=("scripts/ci/check_commits.py", "AGENTS.md"))
        self.write("AGENTS.md", "# AGENTS\n\nlocal\n\n" + self.BLOCK.format(2) + "\ntail\n")
        self.commit()
        exempt, reason = self.decide()
        self.assertTrue(exempt, reason)

    def test_agents_block_appended_on_first_sync_is_exempt(self) -> None:
        self.agents_base("# AGENTS\n\nlocal\n")
        self.sync(files=("scripts/ci/check_commits.py", "AGENTS.md"))
        self.write("AGENTS.md", "# AGENTS\n\nlocal\n\n" + self.BLOCK.format(1))
        self.commit()
        exempt, reason = self.decide()
        self.assertTrue(exempt, reason)

    def test_agents_text_outside_the_block_is_not_exempt(self) -> None:
        self.agents_base("# AGENTS\n\nlocal\n\n" + self.BLOCK.format(1))
        self.sync(files=("scripts/ci/check_commits.py", "AGENTS.md"))
        self.write("AGENTS.md", "# AGENTS\n\nlocal, edited\n\n" + self.BLOCK.format(2))
        self.commit()
        exempt, reason = self.decide()
        self.assertFalse(exempt)
        self.assertIn("AGENTS.md", reason)

    ATTRS = ("# AI-FACTORY:BEGIN (generated by product sync – edit only outside this block)\n"
             "docs/roadmap.md merge=register{}\n# AI-FACTORY:END\n")
    OLD_ATTRS = "docs/requirements/requirements.md merge=union\nweb/** text eol=lf\n"

    def attributes_base(self, text: str) -> None:
        self.git("switch", "-q", "develop")
        self.write(".gitattributes", text)
        self.commit("chore: #3 attributes")
        self.git("switch", "-q", BRANCH)
        self.git("reset", "-q", "--hard", "develop")

    def test_gitattributes_block_appended_after_old_union_lines_is_exempt(self) -> None:  # core #360
        self.attributes_base(self.OLD_ATTRS)
        self.sync(files=("scripts/ci/check_commits.py", ".gitattributes"))
        self.write(".gitattributes", self.OLD_ATTRS + "\n" + self.ATTRS.format(""))
        self.commit()
        exempt, reason = self.decide()
        self.assertTrue(exempt, reason)

    def test_gitattributes_lines_outside_the_block_removed_is_not_exempt(self) -> None:
        self.attributes_base(self.OLD_ATTRS + "\n" + self.ATTRS.format(""))
        self.sync(files=("scripts/ci/check_commits.py", ".gitattributes"))
        self.write(".gitattributes", "web/** text eol=lf\n\n" + self.ATTRS.format(" # new"))
        self.commit()
        exempt, reason = self.decide()
        self.assertFalse(exempt)
        self.assertIn(".gitattributes changes outside the block", reason)

    def test_block_markers_match_product_sync(self) -> None:
        source = (Path(__file__).resolve().parents[2] / "generator" / "factory" / "product.py").read_text(encoding="utf-8")
        for name in ("BEGIN", "END", "ATTR_BEGIN", "ATTR_END"):
            value = getattr(sync_exemption, name)
            self.assertIn(f'{name} = "{value}"', source, name)

    def test_agents_with_broken_markers_is_not_exempt(self) -> None:
        self.agents_base("# AGENTS\n\n" + self.BLOCK.format(1))
        self.sync(files=("scripts/ci/check_commits.py", "AGENTS.md"))
        self.write("AGENTS.md", "# AGENTS\n\n" + self.BLOCK.format(1) + self.BLOCK.format(2))
        self.commit()
        self.assertFalse(self.decide()[0])

    def test_base_only_key_kept_and_edited_is_not_exempt(self) -> None:
        self.write("scripts/ci/old.py", "edited\n")  # dropped by core, still present at the head
        self.sync()
        exempt, reason = self.decide()
        self.assertFalse(exempt)
        self.assertIn("scripts/ci/old.py", reason)

    def test_machine_local_speckit_files_are_not_exempt(self) -> None:
        for rel in (".specify/init-options.json", ".specify/feature.json"):
            with self.subTest(rel=rel):
                self.git("reset", "-q", "--hard", "develop")
                self.sync(rel)
                exempt, reason = self.decide()
                self.assertFalse(exempt)
                self.assertIn(rel, reason)

    # --- review round 2 (R2-3, R2-10, R2-13) ---

    def test_cache_paths_are_not_exempt(self) -> None:
        # --check ignores .cache components (generator/factory/speckit.py IGNORED_PARTS)
        for rel in (".specify/.cache/x.py", ".claude/skills/speckit-plan/.cache/x", ".specify/a/.cache/b"):
            with self.subTest(rel=rel):
                self.git("reset", "-q", "--hard", "develop")
                self.sync(rel)
                exempt, reason = self.decide()
                self.assertFalse(exempt)
                self.assertIn(rel, reason)

    def test_older_tag_than_the_base_is_not_exempt(self) -> None:
        self.git("switch", "-q", "develop")
        self.write(".factory/factory.lock", lock("v0.10.0"))
        self.commit("chore: #50 sync ai-factory-core v0.10.0")
        self.git("switch", "-q", BRANCH)
        self.git("reset", "-q", "--hard", "develop")
        self.sync()  # v0.2.0 < v0.10.0
        exempt, reason = self.decide()
        self.assertFalse(exempt)
        self.assertIn("v0.10.0", reason)

    def test_same_or_newer_tag_than_the_base_is_exempt(self) -> None:
        for base in ("v0.2.0", "v0.1.9", "v0.0.10"):
            with self.subTest(base=base):
                self.git("switch", "-q", "develop")
                self.write(".factory/factory.lock", lock(base))
                self.commit("chore: #50 base lock")
                self.git("switch", "-q", BRANCH)
                self.git("reset", "-q", "--hard", "develop")
                self.sync()
                exempt, reason = self.decide()
                self.assertTrue(exempt, reason)

    def test_files_the_pin_excludes_from_drift_are_not_exempt(self) -> None:
        self.git("switch", "-q", "develop")
        self.write(".factory/speckit.lock.json", json.dumps({"owned_files_excluded_from_drift": [".specify/local.md"]}))
        self.commit("chore: #50 pin")
        self.git("switch", "-q", BRANCH)
        self.git("reset", "-q", "--hard", "develop")
        self.sync(".specify/local.md")
        exempt, reason = self.decide()
        self.assertFalse(exempt)
        self.assertIn(".specify/local.md", reason)

    def on_base(self, rel: str, text: str) -> None:
        """Commit `text` at `rel` on develop and restart the sync branch from it."""
        self.git("switch", "-q", "develop")
        self.write(rel, text)
        self.commit("chore: #50 base file")
        self.git("switch", "-q", BRANCH)
        self.git("reset", "-q", "--hard", "develop")

    def test_unreadable_pin_fails_closed(self) -> None:
        # R4-2 of #268: an unreadable pin at the head and the base used to exempt its drift-excluded files.
        for text in ("{not json\n", "[]\n", json.dumps({"owned_files_excluded_from_drift": ".specify/local.md"}),
                     json.dumps({"owned_files_excluded_from_drift": [1]})):
            with self.subTest(text=text):
                self.on_base(".factory/speckit.lock.json", text)
                self.sync()
                exempt, reason = self.decide()
                self.assertFalse(exempt)
                self.assertIn(".factory/speckit.lock.json at the", reason)

    def test_unreadable_pin_at_the_head_only_fails_closed(self) -> None:
        self.sync()
        self.write(".factory/speckit.lock.json", "{not json\n")
        self.commit()
        exempt, reason = self.decide()
        self.assertFalse(exempt)
        self.assertIn(".factory/speckit.lock.json at the head", reason)

    def test_unreadable_base_lock_fails_closed(self) -> None:
        # R4-2 of #268: an unreadable base lock used to skip the downgrade check.
        for text in ("{not json\n", json.dumps({"schema": 1, "core": {}}), json.dumps({"schema": 1, "core": {"tag": 1}})):
            with self.subTest(text=text):
                self.on_base(".factory/factory.lock", text)
                self.sync()
                exempt, reason = self.decide()
                self.assertFalse(exempt)
                self.assertIn(".factory/factory.lock at the merge base is not valid", reason)

    def test_base_lock_with_a_null_tag_allows_the_first_sync(self) -> None:
        # R1-1 of the #268 review: `tag: null` (a product made from an unreleased core) is a valid lock.
        self.on_base(".factory/factory.lock", lock(None))
        self.sync()
        exempt, reason = self.decide()
        self.assertTrue(exempt, reason)

    def test_unreadable_lock_or_pin_prints_exempt_false(self) -> None:
        self.on_base(".factory/factory.lock", "{not json\n")
        self.sync()
        result = self.run_helper()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines()[0], "exempt=false")

    def test_speckit_base_replaced_by_a_link_is_not_exempt(self) -> None:
        # R5-2 of #268: a sync pull request cannot swap a Spec Kit base directory (`.specify`,
        # `.claude/skills/speckit-*`) for a link to a product-owned copy.
        for base, target in ((".claude/skills/speckit-plan", "../../tools/speckit-plan"), (".specify", "tools/specify")):
            with self.subTest(base=base):
                self.on_base(f"{base}/templates/a.md", "a\n")
                self.on_base(f"tools/{Path(base).name.lstrip('.')}/templates/a.md", "a\n")
                self.git("rm", "-rq", base)
                (self.root / base).parent.mkdir(parents=True, exist_ok=True)
                (self.root / base).symlink_to(target)
                self.sync()
                exempt, reason = self.decide()
                self.assertFalse(exempt)
                self.assertIn(base, reason)

    def test_not_exempt_covers_what_check_skips(self) -> None:
        import ast
        root = HELPER.parents[2]
        pin = json.loads((root / ".factory/speckit.lock.json").read_text(encoding="utf-8"))
        tree = ast.parse((root / "generator/factory/speckit.py").read_text(encoding="utf-8"))
        constants = {node.targets[0].id: ast.literal_eval(node.value) for node in tree.body
                     if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name)
                     and node.targets[0].id in ("MACHINE_LOCAL", "IGNORED_PARTS", "SPECKIT_PATHS")}
        self.assertEqual(constants["SPECKIT_PATHS"], sync_exemption.SPECKIT_PATHS)
        self.assertEqual(constants["IGNORED_PARTS"], set(sync_exemption.IGNORED_PARTS))
        for rel in constants["MACHINE_LOCAL"] | set(pin["owned_files_excluded_from_drift"]):
            with self.subTest(rel=rel):
                self.assertFalse(sync_exemption.speckit_path(rel) and rel not in sync_exemption.NOT_EXEMPT)

    def test_git_error_exits_2(self) -> None:
        result = self.run_helper(BRANCH, "--head", "no-such-revision")
        self.assertEqual(result.returncode, 2)


if __name__ == "__main__":
    unittest.main()
