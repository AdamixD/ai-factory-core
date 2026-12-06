"""CI check `Through a pull request` (GR-GIT-004; spec 167 US2): scripts/ci/check_pushed_via_pr.py.

A throwaway repository stands for the pushed branch; a fake `gh` on PATH answers the pull
request listing from a JSON file, so no network is used.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "scripts/ci/check_pushed_via_pr.py"
ZEROS = "0" * 40
FAKE_GH = """#!/usr/bin/env python3
import json, os, sys
path = sys.argv[-1]
with open(os.environ["FAKE_GH_LOG"], "a") as log:
    log.write(path + "\\n")
if os.environ.get("FAKE_GH_FAIL"):
    sys.stderr.write("HTTP 502\\n"); sys.exit(1)
pulls = json.load(open(os.environ["FAKE_GH_PULLS"]))
base = [p for p in pulls if "base=" + p["base"] + "&" in path]
print(json.dumps(base if "page=1" in path else []))
"""


class PushedViaPullRequest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.repo = self.tmp / "repo"
        self.git("init", "-q", "-b", "develop", str(self.repo), cwd=self.tmp)
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "user.name", "test")
        self.before = self.commit("chore: #1 seed")
        bin_dir = self.tmp / "bin"
        bin_dir.mkdir()
        (bin_dir / "gh").write_text(FAKE_GH)
        (bin_dir / "gh").chmod(0o755)
        self.pulls = self.tmp / "pulls.json"
        self.log = self.tmp / "gh.log"
        self.env = {
            **os.environ,
            "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}",
            "FAKE_GH_PULLS": str(self.pulls),
            "FAKE_GH_LOG": str(self.log),
            "CHECK_PUSHED_VIA_PR_RETRY_DELAY": "0",
        }
        self.merged: list[dict] = []

    def tearDown(self) -> None:
        subprocess.run(["rm", "-rf", str(self.tmp)], check=False)

    def git(self, *args: str, cwd: Path | None = None) -> str:
        return subprocess.run(["git", *args], cwd=cwd or self.repo, check=True, capture_output=True, text=True).stdout.strip()

    def commit(self, subject: str) -> str:
        self.git("commit", "-q", "--allow-empty", "-m", subject)
        return self.git("rev-parse", "HEAD")

    def pull(self, sha: str, base: str = "develop", merged: bool = True) -> None:
        self.merged.append({"base": base, "merge_commit_sha": sha, "merged_at": "2026-12-06T10:00:00Z" if merged else None})

    def run_check(self, branch: str = "develop", before: str | None = None, after: str = "HEAD") -> subprocess.CompletedProcess:
        self.pulls.write_text(json.dumps(self.merged))
        sha = self.git("rev-parse", after)
        args = ["--repo", "o/r", "--branch", branch, "--before", before or self.before, "--after", sha]
        return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=self.repo, env=self.env, capture_output=True, text=True)

    def test_squash_commits_of_merged_pull_requests_pass(self) -> None:
        self.pull(self.commit("feat: #2 a (#10)"))
        self.pull(self.commit("fix: #3 b (#11)"))
        run = self.run_check()
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)

    def test_gr_git_004_direct_push_fails_naming_the_commit(self) -> None:
        self.pull(self.commit("feat: #2 a (#10)"))
        self.commit("hotfix straight to develop")
        run = self.run_check()
        self.assertEqual(run.returncode, 1, run.stdout)
        self.assertIn("GR-GIT-004", run.stdout)
        self.assertIn("hotfix straight to develop", run.stdout)
        self.assertNotIn("feat: #2 a", run.stdout)

    def test_gr_git_004_pull_request_into_another_branch_does_not_count(self) -> None:
        self.pull(self.commit("feat: #2 a (#10)"), base="main")
        self.assertEqual(self.run_check().returncode, 1)

    def test_gr_git_004_closed_unmerged_pull_request_does_not_count(self) -> None:
        self.pull(self.commit("feat: #2 a (#10)"), merged=False)
        self.assertEqual(self.run_check().returncode, 1)

    def test_release_merge_commit_into_main_passes(self) -> None:
        self.git("switch", "-q", "-c", "main")
        self.git("switch", "-q", "develop")
        self.pull(self.commit("feat: #2 a (#10)"))
        self.git("switch", "-q", "main")
        self.git("merge", "-q", "--no-ff", "-m", "Release v0.2.0 (#12)", "develop")
        self.pull(self.git("rev-parse", "HEAD"), base="main")
        run = self.run_check(branch="main")
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)

    def test_gr_git_004_rewritten_branch_fails(self) -> None:
        first = self.commit("feat: #2 a (#10)")
        self.git("reset", "-q", "--hard", self.before)
        self.pull(self.commit("feat: #2 a again (#10)"))
        run = self.run_check(before=first)
        self.assertEqual(run.returncode, 1, run.stdout)
        self.assertIn("rewrote develop", run.stdout)

    def test_first_push_of_a_repository_passes_with_a_notice(self) -> None:
        run = self.run_check(before=ZEROS)
        self.assertEqual(run.returncode, 0)
        self.assertIn("first push", run.stdout)
        self.assertFalse(self.log.exists(), "no API call for the bootstrap push")

    def test_other_branches_are_not_checked(self) -> None:
        self.commit("anything")
        self.assertEqual(self.run_check(branch="feat/2-a").returncode, 0)

    def test_retries_once_before_failing(self) -> None:
        self.commit("hotfix straight to develop")
        self.run_check()
        self.assertEqual(len(self.log.read_text().splitlines()), 2)

    def test_api_error_is_a_usage_error(self) -> None:
        self.commit("feat: #2 a (#10)")
        self.env["FAKE_GH_FAIL"] = "1"
        run = self.run_check()
        self.assertEqual(run.returncode, 2, run.stdout + run.stderr)
        self.assertIn("HTTP 502", run.stderr)


if __name__ == "__main__":
    unittest.main()
