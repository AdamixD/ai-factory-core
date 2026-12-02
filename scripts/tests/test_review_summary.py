"""Review summary comment (spec 091 US4, ADR-0041).

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import os
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_check_review_record import TABLE, Repo, round_text, row  # noqa: E402

SCRIPT = Path(__file__).resolve().parents[1] / "ci" / "review_summary.py"


class ReviewSummary(Repo):
    def summary(self, gate: str = "success", body: str | None = None) -> str:
        env = {k: v for k, v in os.environ.items() if k != "PR_BODY"}
        if body is not None:
            env["PR_BODY"] = body
        result = subprocess.run([sys.executable, str(SCRIPT), "--base", "develop", "--gate", gate, "--repo", "o/r"],
                                cwd=self.root, capture_output=True, text=True, env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def full(self) -> str:
        self.write("specs/002-x/spec.md", "spec\n")
        self.write("scripts/x.py", "print(1)\n")
        sha1 = self.commit("feat: #2 x")
        self.write("scripts/x.py", "print(2)\n")
        sha2 = self.commit("fix: #2 x")
        self.write("specs/002-x/review.md", "# Review record: 002-x\n\n"
                   + round_text(1, sha1, TABLE + row("R1-1", "P1", f"fixed in {sha2}"))
                   + round_text(2, sha2, TABLE + row("R2-1", "P2", "deferred: #12") + row("R2-2", "P3", "open")))
        self.commit("chore: #2 record review round 2")
        return sha2

    def test_full_path_comment(self) -> None:
        sha2 = self.full()
        text = self.summary()
        self.assertTrue(text.startswith("<!-- af-review -->\n### AI review (advisory)\n"))
        self.assertIn("CI `Review record`: **gate passed**", text)
        self.assertIn(f"round 2 at `{sha2}` · verdict **pass with remarks**", text)
        self.assertIn("| spec | subagent | claude-opus-5-5 | pass with remarks | P2 1, P3 1 |", text)
        self.assertIn("| standards | subagent | claude-opus-5-5 | pass | no findings |", text)
        self.assertIn("deferred: #12", text)
        self.assertIn("- Round 1 at", text)
        self.assertIn("https://github.com/o/r/blob/", text)

    def test_deterministic_and_never_approved(self) -> None:
        self.full()
        first, second = self.summary(), self.summary()
        self.assertEqual(first, second)
        self.assertNotIn("approved", first.lower())
        self.assertIn("**gate failed**", self.summary(gate="failure"))

    def test_lean_path(self) -> None:
        self.write("docs/a.md", "b\n")
        sha = self.commit("docs: #2 x")
        text = self.summary(body=f"Review: round 1 at {sha}, verdict pass\n")
        self.assertIn(f"lean path, ADR-0019) · round 1 at `{sha}` · verdict **pass**", text)
        self.assertIn("has no review line yet", self.summary(body="Closes #2\n"))
        self.assertNotIn("approved", text.lower())


if __name__ == "__main__":
    unittest.main()
