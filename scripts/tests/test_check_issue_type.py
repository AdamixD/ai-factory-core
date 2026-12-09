"""CI check `Issue type`: the issue's type against the branch type (spec 203 US2, FR-005; plan D3).

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CHECK = Path(__file__).resolve().parents[1] / "ci" / "check_issue_type.py"


class IssueType(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.bin = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def gh(self, out: str = "", code: int = 0, err: str = "", sleep: float = 0,
           types: str = "Task,Bug,User Story,Epic\n", types_code: int = 0) -> None:
        """A fake `gh` that records the arguments of the issue call and answers with `out`; the
        GraphQL call for the repository's issue types answers with `types`."""
        stub = self.bin / "gh"
        stub.write_text(
            f"#!{sys.executable}\n"
            "import json, sys, time\n"
            "if sys.argv[1:3] == ['api', 'graphql']:\n"
            f"    open({str(self.bin / 'graphql.json')!r}, 'w').write(json.dumps(sys.argv[1:]))\n"
            f"    sys.stdout.write({types!r}); sys.exit({types_code})\n"
            f"open({str(self.bin / 'args.json')!r}, 'w').write(json.dumps(sys.argv[1:]))\n"
            f"time.sleep({sleep})\n"
            f"sys.stdout.write({out!r})\n"
            f"sys.stderr.write({err!r})\n"
            f"sys.exit({code})\n",
            encoding="utf-8")
        stub.chmod(0o755)

    def run_check(self, *args: str, timeout: str | None = None) -> subprocess.CompletedProcess[str]:
        env = {k: v for k, v in os.environ.items() if k != "GITHUB_REPOSITORY"}
        env["PATH"] = f"{self.bin}{os.pathsep}{os.environ['PATH']}"
        if timeout:
            env["ISSUE_TYPE_TIMEOUT"] = timeout
        return subprocess.run([sys.executable, str(CHECK), *args], env=env, capture_output=True, text=True)

    def args(self) -> list[str]:
        return json.loads((self.bin / "args.json").read_text(encoding="utf-8"))

    def test_bug_on_fix_passes(self) -> None:
        self.gh("Bug\n")
        done = self.run_check("--head-branch", "fix/42-crash", "--repo", "o/r")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("ok", done.stdout)
        self.assertEqual(self.args()[:2], ["api", "repos/o/r/issues/42"])

    def test_user_story_on_fix_fails(self) -> None:
        self.gh("User Story\n")
        done = self.run_check("--head-branch", "fix/42-crash", "--repo", "o/r")
        self.assertEqual(done.returncode, 1)
        for part in ("#42", "User Story", "fix/", "Bug", "gh issue edit 42 --type"):
            self.assertIn(part, done.stdout + done.stderr)

    def test_feat_takes_user_story_or_task(self) -> None:
        for name in ("User Story", "Task"):
            with self.subTest(name=name):
                self.gh(f"{name}\n")
                self.assertEqual(self.run_check("--head-branch", "feat/4-x", "--repo", "o/r").returncode, 0)

    def test_untyped_issue_fails_where_the_repository_offers_types(self) -> None:
        """ADR-0072: the kind is the type, never a label."""
        self.gh("\n")
        done = self.run_check("--head-branch", "fix/42-crash", "--repo", "o/r")
        self.assertEqual(done.returncode, 1)
        self.assertIn('issue #42 has no type; a fix/ branch takes Bug: gh issue edit 42 --type "Bug"', done.stdout)
        graphql = json.loads((self.bin / "graphql.json").read_text(encoding="utf-8"))
        self.assertIn("owner=o", graphql)
        self.assertIn("name=r", graphql)

    def test_untyped_issue_passes_without_types(self) -> None:
        """ADR-0043: an owner without issue types keeps working."""
        self.gh("\n", types="\n")
        done = self.run_check("--head-branch", "fix/42-crash", "--repo", "o/r")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("issue #42 has no type, and o/r offers no issue types", done.stdout)

    def test_disabled_types_count_as_none(self) -> None:
        """The `--jq` filter keeps only enabled types; gh's own jq (`gh api --jq`) evaluates it."""
        jq = shutil.which("jq")
        if jq is None:
            self.skipTest("jq is not installed")
        self.gh("\n")
        done = self.run_check("--head-branch", "fix/42-crash", "--repo", "o/r")
        graphql = json.loads((self.bin / "graphql.json").read_text(encoding="utf-8"))
        expression = graphql[graphql.index("--jq") + 1]
        answer = {"data": {"repository": {"issueTypes": {"nodes": [
            {"name": "Bug", "isEnabled": False}, {"name": "Task", "isEnabled": False}]}}}}
        out = subprocess.run([jq, "-r", expression], input=json.dumps(answer), capture_output=True, text=True, check=True)
        self.assertEqual(out.stdout.strip(), "")
        answer["data"]["repository"]["issueTypes"]["nodes"][0]["isEnabled"] = True
        out = subprocess.run([jq, "-r", expression], input=json.dumps(answer), capture_output=True, text=True, check=True)
        self.assertEqual(out.stdout.strip(), "Bug")
        self.assertEqual(done.returncode, 1)

    def test_untyped_issue_fails_when_the_types_cannot_be_read(self) -> None:
        self.gh("\n", types="", types_code=1)
        done = self.run_check("--head-branch", "fix/42-crash", "--repo", "o/r")
        self.assertEqual(done.returncode, 1)
        self.assertIn("could not be read", done.stdout)

    def test_typed_issue_asks_nothing_about_types(self) -> None:
        self.gh("Bug\n")
        self.assertEqual(self.run_check("--head-branch", "fix/42-crash", "--repo", "o/r").returncode, 0)
        self.assertFalse((self.bin / "graphql.json").exists())

    def test_gh_error_fails(self) -> None:
        self.gh(code=1, err="gh: Not Found (HTTP 404)\n")
        done = self.run_check("--head-branch", "fix/42-crash", "--repo", "o/r")
        self.assertEqual(done.returncode, 1)
        self.assertIn("Not Found", done.stdout + done.stderr)

    def test_missing_gh_fails(self) -> None:
        env = {**os.environ, "PATH": str(self.bin)}
        done = subprocess.run([sys.executable, str(CHECK), "--head-branch", "fix/42-crash", "--repo", "o/r"],
                              env=env, capture_output=True, text=True)
        self.assertEqual(done.returncode, 1)

    def test_timeout_fails(self) -> None:
        self.gh("Bug\n", sleep=5)
        done = self.run_check("--head-branch", "fix/42-crash", "--repo", "o/r", timeout="1")
        self.assertEqual(done.returncode, 1)
        self.assertIn("did not answer", done.stdout + done.stderr)

    def test_warn_unavailable_passes_on_a_github_error_only(self) -> None:
        """The pre-push hook (core ADR-0076, spec 373 US5): a GitHub problem warns, a wrong type still fails."""
        self.gh(code=1, err="gh: Bad gateway (HTTP 502)\n")
        done = self.run_check("--head-branch", "fix/42-crash", "--repo", "o/r", "--warn-unavailable")
        self.assertEqual(done.returncode, 0, done.stdout)
        self.assertIn("warning: Issue type: issue #42: gh api repos/o/r/issues/42 failed: gh: Bad gateway", done.stdout)
        self.assertIn("CI Issue type checks it", done.stdout)
        self.gh("", types_code=1)
        done = self.run_check("--head-branch", "fix/42-crash", "--repo", "o/r", "--warn-unavailable")
        self.assertEqual(done.returncode, 0, done.stdout)
        self.gh("Task\n")
        done = self.run_check("--head-branch", "fix/42-crash", "--repo", "o/r", "--warn-unavailable")
        self.assertEqual(done.returncode, 1)
        self.assertIn("has type Task; a fix/ branch takes Bug", done.stdout)
        env = {**os.environ, "PATH": str(self.bin / "none")}
        done = subprocess.run([sys.executable, str(CHECK), "--head-branch", "fix/42-crash", "--repo", "o/r",
                               "--warn-unavailable"], env=env, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stdout)
        self.assertIn("gh (GitHub CLI) is not installed", done.stdout)

    def test_bad_output_fails(self) -> None:
        self.gh("Bug\nTask\n")
        done = self.run_check("--head-branch", "fix/42-crash", "--repo", "o/r")
        self.assertEqual(done.returncode, 1)
        self.assertIn("unexpected", done.stdout + done.stderr)

    def test_release_head_is_not_applicable(self) -> None:
        self.gh(code=1)
        done = self.run_check("--head-branch", "develop", "--repo", "o/r")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("not applicable", done.stdout)
        self.assertFalse((self.bin / "args.json").exists())

    def test_invalid_name_is_not_applicable(self) -> None:
        self.gh(code=1)
        done = self.run_check("--head-branch", "feature/x", "--repo", "o/r")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("not applicable", done.stdout)

    def test_usage_error(self) -> None:
        self.assertEqual(self.run_check().returncode, 2)
        self.assertEqual(self.run_check("--head-branch", "fix/42-crash").returncode, 2)  # no --repo, no GITHUB_REPOSITORY


if __name__ == "__main__":
    unittest.main()
