"""CI check `Review record` (spec 057 FR-014, SC-007; FR-19, ADR-0030).

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CHECK = Path(__file__).resolve().parents[1] / "ci" / "check_review_record.py"
ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}
TABLE = "| ID | Severity | Axis | Location | Cites | Finding | Status |\n|---|---|---|---|---|---|---|\n"


class ReviewRecord(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.git("init", "-q", "-b", "develop")
        self.write("docs/a.md", "a\n")
        self.write("specs/001-old/spec.md", "old\n")
        self.commit("seed")
        self.git("switch", "-q", "-c", "feat/2-x")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def git(self, *args: str) -> str:
        return subprocess.run(["git", *args], cwd=self.root, env=ENV, check=True, capture_output=True, text=True).stdout.strip()

    def write(self, rel: str, text: str) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def commit(self, message: str = "change") -> str:
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)
        return self.git("rev-parse", "--short", "HEAD")

    def feature(self) -> str:
        self.write("specs/002-x/spec.md", "spec\n")
        self.write("scripts/x.py", "print(1)\n")
        return self.commit("feat: #2 x")

    def record(self, sha: str, findings: str = "No findings.\n", rounds: str = "") -> None:
        self.write("specs/002-x/review.md",
                   f"# Review record: 002-x\n\n{rounds}## Round 1 – 2026-11-30 – `{sha}`\n\nAxes: spec, standards\n\n{findings}\nVerdict: x\n")
        self.commit("chore: #2 record review round 1")

    def run_check(self, *extra: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, str(CHECK), "--base", "develop", *extra], cwd=self.root,
                              capture_output=True, text=True)

    def assertPasses(self, *extra: str) -> str:
        result = self.run_check(*extra)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result.stdout

    def assertFails(self, text: str) -> None:
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn(text, result.stderr)

    def test_lean_path_passes(self) -> None:
        self.write("docs/a.md", "b\n")
        self.commit()
        self.assertIn("lean path", self.assertPasses())

    def test_missing_record(self) -> None:
        self.feature()
        self.assertFails("specs/002-x/review.md: missing")

    def test_clean_round_passes(self) -> None:
        self.record(self.feature())
        self.assertIn("ok (specs/002-x/review.md)", self.assertPasses())

    def test_open_p1_fails(self) -> None:
        self.record(self.feature(), TABLE + "| R1-1 | P1 | spec | docs/a.md | II | stale | open |\n")
        self.assertFails("R1-1: open P1 finding")

    def test_open_p2_and_resolved_findings_pass(self) -> None:
        sha = self.feature()
        self.record(sha, TABLE + "| R1-1 | P2 | standards | x.py:1 | – | name | open |\n"
                    f"| R1-2 | P0 | spec | x.py | FR-01 | wrong | fixed in `{sha}` |\n"
                    "| R1-3 | P1 | spec | x.py | II | docs | overridden: covered by #9 |\n")
        self.assertPasses()

    def test_override_without_reason_fails(self) -> None:
        self.record(self.feature(), TABLE + "| R1-1 | P1 | spec | x.py | II | docs | overridden: |\n")
        self.assertFails("R1-1: override without a reason")

    def test_unknown_status_and_severity_fail(self) -> None:
        self.record(self.feature(), TABLE + "| R1-1 | P5 | spec | x.py | II | docs | wontfix |\n")
        result = self.run_check()
        self.assertEqual(result.returncode, 1)
        self.assertIn("severity 'P5'", result.stderr)
        self.assertIn("status 'wontfix'", result.stderr)

    def test_code_commit_after_round_fails(self) -> None:
        self.record(self.feature())
        self.write("scripts/x.py", "print(2)\n")
        self.commit("fix: #2 later change")
        self.assertFails("changes scripts/x.py; review the new HEAD")

    def test_record_and_merge_commits_after_round_pass(self) -> None:
        self.record(self.feature())
        self.git("switch", "-q", "develop")
        self.write("docs/b.md", "from develop\n")
        self.commit("docs: #3 other change")
        self.git("switch", "-q", "feat/2-x")
        self.git("merge", "-q", "--no-edit", "develop")
        self.write("specs/002-x/review.md", self.root.joinpath("specs/002-x/review.md").read_text() + "\n")
        self.commit("chore: #2 record override")
        self.assertPasses()

    def test_last_round_counts(self) -> None:
        sha = self.feature()
        earlier = f"## Round 0 – 2026-11-29 – `{sha}`\n\n{TABLE}| R0-1 | P0 | spec | x | II | y | open |\n\n"
        self.record(sha, rounds=earlier)
        self.assertPasses()

    def test_unknown_sha_fails(self) -> None:
        self.feature()
        self.record("abcdef1")
        self.assertFails("commit abcdef1 not found")

    def test_record_without_round_fails(self) -> None:
        self.feature()
        self.write("specs/002-x/review.md", "# Review record: 002-x\n")
        self.commit()
        self.assertFails("no round")

    def test_path_with_a_space_is_reported_whole(self) -> None:
        self.record(self.feature())
        self.write("docs/my notes.md", "x\n")
        self.commit("docs: #2 notes")
        self.assertFails("changes docs/my notes.md;")

    def test_round_not_on_the_branch_fails(self) -> None:
        self.feature()
        self.git("switch", "-q", "develop")
        self.write("docs/c.md", "elsewhere\n")
        other = self.commit("docs: #4 elsewhere")
        self.git("switch", "-q", "feat/2-x")
        self.record(other)
        self.assertFails(f"commit {other} is not on the branch")

    def test_row_with_wrong_cell_count_fails(self) -> None:
        self.record(self.feature(), TABLE + "| R1-1 | P2 | spec | x |\n")
        self.assertFails("has 4 cells, the header 7")

    def test_table_without_severity_and_status_fails(self) -> None:
        self.record(self.feature(), "| ID | Finding |\n|---|---|\n| R1-1 | x |\n")
        self.assertFails("needs the columns Severity and Status")

    def test_escaped_pipe_stays_in_its_cell(self) -> None:
        self.record(self.feature(), TABLE + "| R1-1 | P2 | spec | x.py | – | uses `a \\| b` | open |\n")
        self.assertPasses()

    def test_each_new_spec_directory_is_checked(self) -> None:
        self.record(self.feature())
        self.write("specs/003-y/spec.md", "spec\n")
        self.commit("feat: #2 second spec")
        result = self.run_check()
        self.assertEqual(result.returncode, 1)
        self.assertIn("specs/003-y/review.md: missing", result.stderr)

    def test_skipped_target_and_sync_branch(self) -> None:
        self.feature()
        self.assertIn("skipped (target main)", self.assertPasses("--target-branch", "main"))
        self.assertIn("skipped (head sync/1-x)", self.assertPasses("--head-branch", "sync/1-x"))


class CommitsAfterWithoutBase(ReviewRecord):
    def test_without_a_base_every_later_commit_counts(self) -> None:
        sha = self.feature()
        self.write("scripts/y.py", "print(2)\n")
        self.commit("feat: #2 more")
        sys.path.insert(0, str(CHECK.parent))
        self.addCleanup(sys.path.remove, str(CHECK.parent))
        import check_review_record
        cwd = os.getcwd()
        os.chdir(self.root)
        self.addCleanup(os.chdir, cwd)
        found = check_review_record.commits_after(sha, "HEAD", None, "specs/002-x/review.md")
        self.assertEqual([files for _, files in found], [["scripts/y.py"]])


class OpenBlocking(unittest.TestCase):
    def setUp(self) -> None:
        sys.path.insert(0, str(CHECK.parent))
        self.addCleanup(sys.path.remove, str(CHECK.parent))
        import check_review_record
        self.rules = check_review_record

    def test_with_ids(self) -> None:
        body = (TABLE + "| R1-1 | P1 | spec | a | FR-01 | x | open |\n| R1-2 | P3 | spec | b | – | y | open |\n").splitlines()
        self.assertEqual(self.rules.open_blocking(body), ["R1-1"])

    def test_without_an_id_column(self) -> None:
        body = ["| Severity | Location | Status |", "|---|---|---|", "| P0 | a.py:1 | open |", "| P1 | b.py:2 | fixed in abc1234 |"]
        self.assertEqual(self.rules.open_blocking(body), ["P0 | a.py:1 | open"])

    def test_no_table(self) -> None:
        self.assertEqual(self.rules.open_blocking(["No findings."]), [])


if __name__ == "__main__":
    unittest.main()
