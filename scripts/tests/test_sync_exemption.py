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
                 "x/.specify/a": False, ".specifyx/a": False}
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

    def test_git_error_exits_2(self) -> None:
        result = self.run_helper(BRANCH, "--head", "no-such-revision")
        self.assertEqual(result.returncode, 2)


if __name__ == "__main__":
    unittest.main()
