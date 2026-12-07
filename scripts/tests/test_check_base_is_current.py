"""Tests of scripts/ci/check_base_is_current.py (CI `Base is current`, GR-GIT-005, core ADR-0066)."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ci"))
import check_base_is_current as cbc  # noqa: E402

ENV = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}


class BaseIsCurrentTest(unittest.TestCase):
    """main after a release (its merge commit), develop ahead, a hotfix on main and a work branch."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.old = os.getcwd()
        os.chdir(self.tmp.name)
        self.addCleanup(os.chdir, self.old)
        patcher = mock.patch.dict(os.environ, ENV)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.git("init", "-q", "-b", "main")
        self.commit("a.txt", "a", "seed")
        self.git("switch", "-q", "-c", "develop")
        self.commit("b.txt", "b", "first")
        self.git("switch", "-q", "main")
        self.git("merge", "-q", "--no-ff", "--no-edit", "develop")
        self.released = self.sha("main")
        self.git("switch", "-q", "develop")
        self.commit("c.txt", "c", "second")
        self.git("switch", "-q", "-c", "fix/1-x", "develop~1")
        self.git("switch", "-q", "-c", "hotfixed", "main")
        self.commit("a.txt", "fix", "hotfix")

    def git(self, *args: str) -> str:
        return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout.strip()

    def commit(self, name: str, text: str, message: str) -> None:
        Path(name).write_text(text)
        self.git("add", name)
        self.git("commit", "-q", "-m", message)

    def sha(self, ref: str) -> str:
        return self.git("rev-parse", ref)

    def run_check(self, base_ref: str, head_ref: str, base: str, head: str) -> tuple[int, str]:
        out = StringIO()
        with redirect_stdout(out):
            code = cbc.main(["--base-ref", base_ref, "--head-ref", head_ref, "--base", base, "--head", head, "--pr", "7"])
        return code, out.getvalue()

    def test_head_contains_base(self) -> None:
        code, out = self.run_check("develop", "fix/1-x", self.sha("fix/1-x"), self.sha("develop"))
        self.assertEqual(code, 0, out)

    def test_work_branch_behind_fails(self) -> None:
        code, out = self.run_check("develop", "fix/1-x", self.sha("develop"), self.sha("fix/1-x"))
        self.assertEqual(code, 1)
        self.assertIn("scripts/merge-pr.sh 7", out)

    def test_release_with_main_ahead_by_its_merge_commit_passes(self) -> None:
        code, out = self.run_check("main", "develop", self.released, self.sha("develop"))
        self.assertEqual(code, 0, out)
        self.assertIn("ADR-0066", out)

    def test_release_with_content_main_lacks_on_develop_fails(self) -> None:
        code, out = self.run_check("main", "develop", self.sha("hotfixed"), self.sha("develop"))
        self.assertEqual(code, 1)
        self.assertIn("never 'Update branch'", out)

    def test_exception_is_only_for_develop_into_main(self) -> None:
        code, out = self.run_check("main", "feat/2-y", self.released, self.sha("develop"))
        self.assertEqual(code, 1)
        self.assertIn("behind main", out)

    def test_git_error_is_exit_2(self) -> None:
        code, _ = self.run_check("main", "develop", "0" * 40, self.sha("develop"))
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
