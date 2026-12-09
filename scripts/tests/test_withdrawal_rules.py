"""The rule of withdrawn work shared by the router, the merge train and withdraw.py (core spec 418 T001–T002; FR-51, ADR-0082).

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

CI = Path(__file__).resolve().parents[1] / "ci"
ROOT = CI.parents[1]
STUB = ROOT / "skills" / "af-roadmap" / "evals" / "fixture" / "gh_stub.py"
sys.path.insert(0, str(CI))
import withdrawal_rules as rules  # noqa: E402

ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}
TABLE = "| ID | Item | FR | After | State | Issue | Notes |\n|---|---|---|---|---|---|---|\n"
ROADMAP = ("# Roadmap\n\n## Stage\n- Current: KM4\n\n## Now\n" + TABLE
           + "| E8 | Overlay | – | – | in-progress | #414 | – |\n"
           + "| US-40 | Withdrawal | FR-51 | – | {state} | #418 | {notes} |\n\n## Next\n" + TABLE + "\n## Later\n" + TABLE)
RECORD = rules.record("maintainer", "the customer cancelled", "the product owner")


def issue(number: int, state: str = "OPEN", reason: str | None = None, body: str = "", comments: list[str] = ()) -> dict:
    return {"number": number, "title": f"Issue {number}", "state": state, "stateReason": reason, "body": body,
            "comments": [{"body": text} for text in comments], "labels": [], "issueType": None, "parent": None,
            "url": f"https://github.com/o/p/issues/{number}"}


class Record(unittest.TestCase):
    def test_line_and_marker(self) -> None:
        self.assertEqual(rules.notes("@maintainer", "the  customer\ncancelled", "the product owner"),
                         "Withdrawn by @maintainer (on behalf of the product owner): the customer cancelled")
        self.assertEqual(rules.notes("m", "no longer needed"), "Withdrawn by @m: no longer needed")
        self.assertTrue(RECORD.startswith("Withdrawn by @maintainer (on behalf of the product owner): "))
        self.assertIn(rules.MARKER, RECORD)

    def test_only_the_marker_counts(self) -> None:
        self.assertIsNone(rules.record_line([{"body": "> Withdrawn by @x: quoted, no marker"}]))
        self.assertEqual(rules.record_line([{"body": "other"}, {"body": RECORD}]),
                         "Withdrawn by @maintainer (on behalf of the product owner): the customer cancelled")
        self.assertIsNone(rules.record_line(None))


class Facts(unittest.TestCase):
    def test_not_planned(self) -> None:
        self.assertTrue(rules.not_planned(issue(1, "CLOSED", "NOT_PLANNED")))
        self.assertTrue(rules.not_planned(issue(1, "closed", "not_planned")))
        self.assertFalse(rules.not_planned(issue(1, "CLOSED", "COMPLETED")))
        self.assertFalse(rules.not_planned(issue(1, "OPEN", "REOPENED")))

    def test_intake_of(self) -> None:
        self.assertEqual(rules.intake_of("From #7\n\nSteps"), (None, 7))
        self.assertEqual(rules.intake_of("\nFrom o/product#12\n"), ("o/product", 12))
        self.assertIsNone(rules.intake_of("Text\nFrom #7"))
        self.assertIsNone(rules.intake_of("From #7 and more"))
        self.assertIsNone(rules.intake_of(None))

    def test_pulls_of(self) -> None:
        pulls = [{"number": 1, "headRefName": "feat/418-x", "body": ""},
                 {"number": 2, "headRefName": "docs/9-y", "body": "Refs #418"},
                 {"number": 3, "headRefName": "fix/5-z", "body": "Fixes: #418"},
                 {"number": 4, "headRefName": "feat/4180-x", "body": "Closes #4180, see #418"},
                 {"number": 5, "headRefName": "develop", "body": None}]
        self.assertEqual([p["number"] for p in rules.pulls_of(418, pulls)], [1, 2, 3])

    def test_dropped_rows(self) -> None:
        self.assertEqual(rules.dropped_rows(418, ROADMAP.format(state="dropped", notes="Withdrawn by @m: x")), ["US-40"])
        self.assertEqual(rules.dropped_rows(418, ROADMAP.format(state="in-progress", notes="–")), [])
        self.assertEqual(rules.dropped_rows(418, None), [])


class Signals(unittest.TestCase):
    def view(self, issues: dict[int, dict]):
        def view(number: int, repo: str | None = None) -> dict:
            if number not in issues:
                raise RuntimeError(f"no issue {number}")
            return issues[number]
        return view

    def test_each_signal(self) -> None:
        dropped = ROADMAP.format(state="dropped", notes="Withdrawn by @m: x")
        found = rules.signals(issue(418, "OPEN", "REOPENED", comments=[RECORD]), self.view({}), dropped)
        self.assertEqual([s.kind for s in found], ["dropped", "record"])
        self.assertIn("US-40", found[0].describe())
        self.assertIn("the customer cancelled", found[1].describe())
        found = rules.signals(issue(418, "CLOSED", "NOT_PLANNED"), self.view({}), None)
        self.assertEqual([s.describe() for s in found], ["#418 is closed as not planned"])

    def test_no_signal(self) -> None:
        self.assertEqual(rules.signals(issue(418), self.view({}), ROADMAP.format(state="in-progress", notes="–")), [])

    def test_intake_issue(self) -> None:
        intake = issue(7, "CLOSED", "COMPLETED", comments=[RECORD])
        found = rules.signals(issue(418, body="From #7\n\nSteps"), self.view({7: intake}), None)
        self.assertEqual([(s.kind, s.issue) for s in found], [("intake-record", 7)])
        self.assertTrue(found[0].describe().startswith("its intake issue: #7 carries the withdrawal record"))
        handed_over = issue(7, "CLOSED", "COMPLETED")
        self.assertEqual(rules.signals(issue(418, body="From #7"), self.view({7: handed_over}), None), [])

    def test_unreadable_intake_raises(self) -> None:
        with self.assertRaises(RuntimeError):
            rules.signals(issue(418, body="From #7"), self.view({}), None)


class Cli(unittest.TestCase):
    """`withdrawal_rules.py check` against the eval `gh` stub and a git repository with origin/develop."""

    def setUp(self) -> None:
        self.dir = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.dir)
        self.bin = self.dir / "bin"
        self.bin.mkdir()
        shutil.copy(STUB, self.bin / "gh")
        (self.bin / "gh").chmod(0o755)
        self.repo = self.dir / "repo"
        self.repo.mkdir()
        self.git("init", "-q", "-b", "develop")
        self.state([issue(418)])

    def git(self, *args: str) -> str:
        return subprocess.run(["git", *args], cwd=self.repo, env=ENV, check=True, capture_output=True, text=True).stdout

    def state(self, issues: list[dict], **extra) -> None:
        state = {"repo": "o/p", "next": 500, "issues": issues, "pulls": [], "labels": [], **extra}
        (self.bin / "state.json").write_text(json.dumps(state), encoding="utf-8")

    def develop_roadmap(self, state: str) -> None:
        (self.repo / "docs").mkdir(exist_ok=True)
        (self.repo / "docs" / "roadmap.md").write_text(ROADMAP.format(state=state, notes="Withdrawn by @m: x"), encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "roadmap")
        self.git("update-ref", "refs/remotes/origin/develop", "HEAD")

    def check(self, *extra: str) -> subprocess.CompletedProcess[str]:
        env = {**ENV, "PATH": f"{self.bin}{os.pathsep}{os.environ['PATH']}"}
        return subprocess.run([sys.executable, str(CI / "withdrawal_rules.py"), "check", "--issue", "418", *extra],
                              cwd=self.repo, env=env, capture_output=True, text=True)

    def test_not_withdrawn(self) -> None:
        done = self.check()
        self.assertEqual((done.returncode, done.stdout), (0, ""), done.stderr)

    def test_closed_not_planned(self) -> None:
        self.state([issue(418, "CLOSED", "NOT_PLANNED", comments=[RECORD])])
        done = self.check()
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertEqual(done.stdout.strip(), "#418 is withdrawn: #418 is closed as not planned (and 1 more signal(s))")

    def test_row_dropped_on_develop_only(self) -> None:
        self.develop_roadmap("dropped")
        (self.repo / "docs" / "roadmap.md").write_text(ROADMAP.format(state="in-progress", notes="–"), encoding="utf-8")
        done = self.check()
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertIn("the roadmap row US-40 of #418 is dropped on develop", done.stdout)
        self.assertEqual(self.check("--roadmap-ref", "refs/heads/missing").returncode, 0)

    def test_unreadable(self) -> None:
        self.state([])
        done = self.check()
        self.assertEqual(done.returncode, 2)
        self.assertIn("withdrawal_rules: gh issue view 418", done.stderr)

    def test_reopened(self) -> None:
        self.state([issue(418, "OPEN", "REOPENED", comments=[RECORD]),
                    issue(419, comments=["> Withdrawn by @x: quoted"]), issue(420)])
        env_path = f"{self.bin}{os.pathsep}{os.environ['PATH']}"
        old = os.environ["PATH"]
        os.environ["PATH"] = env_path
        try:
            self.assertEqual(rules.reopened(), [{"number": 418, "title": "Issue 418"}])
        finally:
            os.environ["PATH"] = old


if __name__ == "__main__":
    unittest.main()
