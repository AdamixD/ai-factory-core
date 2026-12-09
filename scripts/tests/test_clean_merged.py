"""Clean-up after merged work (spec 373 US6, core ADR-0076): scripts/clean_merged.py.

A throwaway clone of a local bare remote, with worktrees, and a fake `gh` that lists the pull
requests.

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

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "clean_merged.py"
ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid",
       "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}


class CleanMerged(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name).resolve()
        self.origin = self.tmp / "origin.git"
        self.work = self.tmp / "work"
        self.git_at(self.tmp, "init", "-q", "--bare", "-b", "develop", str(self.origin))
        self.git_at(self.tmp, "init", "-q", "-b", "develop", str(self.work))
        self.git("remote", "add", "origin", str(self.origin))
        self.git("commit", "-q", "--allow-empty", "-m", "chore: seed")
        self.git("branch", "main")
        self.git("push", "-q", "origin", "develop", "main")
        self.pulls: list[dict] = []
        bin_dir = self.tmp / "bin"
        bin_dir.mkdir()
        (bin_dir / "gh").write_text(
            f"#!{sys.executable}\nimport os, sys\n"
            "if os.environ.get('FAKE_GH_FAIL'):\n    print('HTTP 502', file=sys.stderr); sys.exit(1)\n"
            "print(open(os.environ['FAKE_PULLS']).read())\n")
        (bin_dir / "gh").chmod(0o755)
        self.env = {**ENV, "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}", "FAKE_PULLS": str(self.tmp / "pulls.json")}

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def git_at(self, cwd: Path, *args: str) -> str:
        return subprocess.run(["git", *args], cwd=cwd, env=ENV, check=True, capture_output=True, text=True).stdout.strip()

    def git(self, *args: str) -> str:
        return self.git_at(self.work, *args)

    def branch(self, name: str, pushed: bool = True) -> str:
        """A branch with one commit of its own; returns its tip."""
        self.git("switch", "-q", "-c", name, "develop")
        self.git("commit", "-q", "--allow-empty", "-m", f"feat: {name}")
        if pushed:
            self.git("push", "-q", "-u", "origin", name)
        self.git("switch", "-q", "develop")
        return self.git("rev-parse", name)

    def pull(self, number: int, state: str, head: str, oid: str) -> None:
        self.pulls.append({"number": number, "state": state, "headRefName": head, "headRefOid": oid})

    def run_clean(self, *args: str, **env: str) -> subprocess.CompletedProcess:
        (self.tmp / "pulls.json").write_text(json.dumps(self.pulls))
        return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=self.work, env={**self.env, **env},
                              capture_output=True, text=True)

    def branches(self) -> set[str]:
        return set(self.git("branch", "--format=%(refname:short)").split())

    def remote(self) -> set[str]:
        return {line.split("refs/heads/")[1] for line in self.git("ls-remote", "--heads", "origin").splitlines()}

    def test_merged_branch_and_its_clean_worktree_go_on_a_yes(self) -> None:
        tip = self.branch("feat/12-done")
        self.pull(13, "MERGED", "feat/12-done", tip)
        tree = self.tmp / "wt-12"
        self.git("worktree", "add", "-q", str(tree), "feat/12-done")
        listed = self.run_clean()
        self.assertEqual(listed.returncode, 0, listed.stdout + listed.stderr)
        self.assertIn("delete remote branch  origin/feat/12-done  (#13 merged)", listed.stdout)
        self.assertIn(f"remove worktree       {tree}  (feat/12-done)", listed.stdout)
        self.assertIn("delete local branch   feat/12-done  (#13 merged)", listed.stdout)
        self.assertIn("dry run: nothing deleted", listed.stdout)
        self.assertIn("feat/12-done", self.branches())  # the dry run deleted nothing
        done = self.run_clean("--yes")
        self.assertEqual(done.returncode, 0, done.stdout)
        self.assertNotIn("feat/12-done", self.branches())
        self.assertNotIn("feat/12-done", self.remote())
        self.assertFalse(tree.exists())

    def test_closed_pull_request_branch_goes_too(self) -> None:
        tip = self.branch("fix/366-wrong-type")
        self.pull(366, "CLOSED", "fix/366-wrong-type", tip)
        self.assertEqual(self.run_clean("--yes").returncode, 0)
        self.assertNotIn("fix/366-wrong-type", self.remote() | self.branches())

    def test_worktree_with_changes_is_kept_with_its_branch(self) -> None:
        tip = self.branch("feat/14-busy", pushed=False)
        self.pull(15, "MERGED", "feat/14-busy", tip)
        tree = self.tmp / "wt-14"
        self.git("worktree", "add", "-q", str(tree), "feat/14-busy")
        (tree / "notes.txt").write_text("work in progress\n")
        result = self.run_clean("--yes")
        self.assertIn(f"keep                  {tree}  (#15 merged: the worktree has changes)", result.stdout)
        self.assertIn("feat/14-busy", self.branches())
        self.assertTrue(tree.exists())

    def test_local_commits_not_in_the_pull_request_are_kept(self) -> None:
        tip = self.branch("feat/16-more", pushed=False)
        self.pull(17, "MERGED", "feat/16-more", tip)
        self.git("switch", "-q", "feat/16-more")
        self.git("commit", "-q", "--allow-empty", "-m", "feat: after the merge")
        self.git("switch", "-q", "develop")
        result = self.run_clean("--yes")
        self.assertIn("keep                  feat/16-more  (#17 merged: local commits not in #17)", result.stdout)
        self.assertIn("feat/16-more", self.branches())

    def test_open_protected_current_and_unknown_branches_are_kept(self) -> None:
        self.branch("feat/18-open")
        self.pull(19, "OPEN", "feat/18-open", self.git("rev-parse", "feat/18-open"))
        self.pull(9, "CLOSED", "feat/18-open", "0" * 40)  # an older closed pull request of the same head
        tip = self.branch("feat/20-here")
        self.pull(21, "MERGED", "feat/20-here", tip)
        self.pull(1, "MERGED", "develop", self.git("rev-parse", "develop"))
        self.branch("feat/22-gone")
        self.git("push", "-q", "origin", "--delete", "feat/22-gone")
        self.git("switch", "-q", "feat/20-here")
        result = self.run_clean("--yes")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("keep                  feat/20-here  (#21 merged: the current branch)", result.stdout)
        self.assertIn("keep                  feat/22-gone  (upstream gone, no pull request", result.stdout)
        self.assertTrue({"develop", "main", "feat/18-open", "feat/20-here", "feat/22-gone"} <= self.branches())
        self.assertIn("feat/18-open", self.remote())
        self.assertNotIn("feat/20-here", self.remote())  # its remote branch is not checked out anywhere

    def test_github_failure_deletes_nothing(self) -> None:
        tip = self.branch("feat/12-done")
        self.pull(13, "MERGED", "feat/12-done", tip)
        result = self.run_clean("--yes", FAKE_GH_FAIL="1")
        self.assertEqual(result.returncode, 2)
        self.assertIn("gh pr list failed: HTTP 502; nothing deleted", result.stdout)
        self.assertIn("feat/12-done", self.branches() & self.remote())


if __name__ == "__main__":
    unittest.main()
