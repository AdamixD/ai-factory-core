"""The `gh` stub of the skill evals: issue comment and issue close (core spec 417, T001–T002).

The stub (`skills/af-roadmap/evals/fixture/gh_stub.py`) stands for GitHub in the evals of
`af-triage`: triage of an intake issue creates a new issue, comments on the intake issue and
closes it, and the graders read the stub's state.

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STUB = ROOT / "skills" / "af-roadmap" / "evals" / "fixture" / "gh_stub.py"


class StubCase(unittest.TestCase):
    def setUp(self) -> None:
        self.dir = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.dir)
        shutil.copy(STUB, self.dir / "gh")
        intake = {"number": 11, "title": "Shares take two decimals only", "body": "<!-- jira:start KEY-1 -->x<!-- jira:end -->",
                  "state": "OPEN", "labels": [{"name": "intake"}], "issueType": None, "parent": None,
                  "url": "https://github.com/o/p/issues/11"}
        (self.dir / "state.json").write_text(json.dumps({"repo": "o/p", "next": 12, "issues": [intake],
                                                         "pulls": [], "labels": []}), encoding="utf-8")
        (self.dir / "calls.log").write_text("", encoding="utf-8")

    def gh(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(self.dir / "gh"), *args], capture_output=True, text=True)

    def issue(self, number: int) -> dict:
        state = json.loads((self.dir / "state.json").read_text(encoding="utf-8"))
        return next(i for i in state["issues"] if i["number"] == number)


class GhStubIssueLifecycle(StubCase):
    def test_triage_of_an_intake_issue(self) -> None:
        created = self.gh("issue", "create", "--type", "Bug", "--title", "Shares take two decimals only",
                          "--body", "From #11\n\nSteps …")
        self.assertEqual(created.returncode, 0, created.stderr)
        self.assertEqual(self.gh("issue", "comment", "11", "--body", "Triaged as a defect: #12").returncode, 0)
        closed = self.gh("issue", "close", "11", "--reason", "completed")
        self.assertEqual(closed.returncode, 0, closed.stderr)
        intake, bug = self.issue(11), self.issue(12)
        self.assertEqual((intake["state"], intake["stateReason"], intake["issueType"]), ("CLOSED", "COMPLETED", None))
        self.assertEqual(intake["comments"], [{"body": "Triaged as a defect: #12"}])
        self.assertEqual((bug["issueType"], bug["labels"], bug["body"].splitlines()[0]), ({"name": "Bug"}, [], "From #11"))
        view = json.loads(self.gh("issue", "view", "11", "--json", "state,stateReason,comments,labels").stdout)
        self.assertEqual(view["stateReason"], "COMPLETED")
        logged = [json.loads(line)["argv"][:2] for line in (self.dir / "calls.log").read_text().splitlines()]
        self.assertEqual(logged[1:3], [["issue", "comment"], ["issue", "close"]])

    def test_claim_and_take_over_an_intake(self) -> None:  # core #449: af-intake claims before it fetches
        self.assertEqual(self.gh("issue", "edit", "11", "--add-assignee", "@me").returncode, 0)
        self.assertEqual(self.issue(11)["assignees"], [{"login": "eval"}])
        self.assertEqual(self.gh("issue", "edit", "11", "--remove-assignee", "eval", "--add-assignee", "ola").returncode, 0)
        view = json.loads(self.gh("issue", "view", "11", "--json", "assignees").stdout)
        self.assertEqual(view, {"assignees": [{"login": "ola"}]})

    def test_tracker_sync_runs_reports_and_dispatch(self) -> None:  # core #449
        self.assertIn("not found", self.gh("run", "list", "--workflow", "tracker-sync.yml", "--json", "databaseId").stderr)
        state = json.loads((self.dir / "state.json").read_text(encoding="utf-8"))
        state["tracker_runs"] = [{"databaseId": 7, "event": "schedule", "conclusion": "failure"}]
        state["tracker_reports"] = {"7": {"mode": "full", "alarms": ["FIN-3"], "warnings": []}}
        state["tracker_dispatch_run"] = {"databaseId": 8, "event": "workflow_dispatch", "createdAt": "2099-01-01T00:00:00Z"}
        (self.dir / "state.json").write_text(json.dumps(state), encoding="utf-8")
        listed = json.loads(self.gh("run", "list", "--workflow", "tracker-sync.yml", "--status", "completed", "--limit", "1",
                                    "--json", "databaseId,conclusion").stdout)
        self.assertEqual(listed, [{"databaseId": 7, "conclusion": "failure"}])
        self.assertEqual(self.gh("run", "download", "7", "--name", "tracker-sync-report", "--dir", str(self.dir / "r")).returncode, 0)
        self.assertEqual(json.loads((self.dir / "r/tracker-sync-report.json").read_text())["alarms"], ["FIN-3"])
        self.assertEqual(self.gh("run", "download", "8", "--name", "tracker-sync-report", "--dir", str(self.dir)).returncode, 1)
        self.assertEqual(self.gh("api", "repos/{owner}/{repo}", "--jq", ".permissions.push").stdout.strip(), "true")
        self.assertEqual(self.gh("workflow", "run", "tracker-sync.yml", "--ref", "develop", "-f", "mode=full").returncode, 0)
        newest = json.loads(self.gh("run", "list", "--workflow", "tracker-sync.yml", "--event", "workflow_dispatch",
                                    "--json", "databaseId").stdout)
        self.assertEqual(newest, [{"databaseId": 8}])

    def test_close_with_a_comment_and_not_planned(self) -> None:
        self.assertEqual(self.gh("issue", "close", "11", "-r", "not planned", "-c", "withdrawn").returncode, 0)
        intake = self.issue(11)
        self.assertEqual((intake["stateReason"], intake["comments"]), ("NOT_PLANNED", [{"body": "withdrawn"}]))

    def test_refusals(self) -> None:
        self.assertEqual(self.gh("issue", "close", "99").returncode, 1)
        self.assertEqual(self.gh("issue", "comment", "11").returncode, 1)
        self.assertEqual(self.issue(11)["state"], "OPEN")

    def test_an_issue_in_another_repository(self) -> None:
        created = self.gh("issue", "create", "--repo", "o/ai-factory-core", "--type", "Bug", "--title", "x",
                          "--body", "From o/p#11")
        self.assertEqual(created.stdout.strip(), "https://github.com/o/ai-factory-core/issues/501")
        state = json.loads((self.dir / "state.json").read_text(encoding="utf-8"))
        self.assertEqual([i["number"] for i in state["issues"]], [11])
        self.assertEqual(state["next"], 12)
        core = state["elsewhere"]["o/ai-factory-core"]
        self.assertEqual((core[0]["number"], core[0]["issueType"], core[0]["body"]), (501, {"name": "Bug"}, "From o/p#11"))

    def test_failing_commands(self) -> None:
        state = json.loads((self.dir / "state.json").read_text(encoding="utf-8"))
        state["fail"] = ["issue create", "issue comment", "issue close"]
        (self.dir / "state.json").write_text(json.dumps(state), encoding="utf-8")
        self.assertEqual(self.gh("issue", "create", "--title", "x", "--body", "From #11").returncode, 1)
        self.assertEqual(self.gh("issue", "comment", "11", "--body", "x").returncode, 1)
        self.assertEqual(self.gh("issue", "close", "11").returncode, 1)
        intake = self.issue(11)
        self.assertEqual((intake["state"], intake.get("comments")), ("OPEN", None))
        self.assertEqual([i["number"] for i in json.loads((self.dir / "state.json").read_text())["issues"]], [11])


class GhStubWithdrawal(StubCase):
    """The calls of `withdraw.py` and `withdrawal_rules.py` (core spec 418, T003)."""

    def setUp(self) -> None:
        super().setUp()
        state = json.loads((self.dir / "state.json").read_text(encoding="utf-8"))
        state["pulls"] = [
            {"number": 20, "title": "fix: #11 shares", "state": "OPEN", "headRefName": "fix/11-shares",
             "baseRefName": "develop", "body": "Closes #11"},
            {"number": 21, "title": "fix: #11 hotfix", "state": "OPEN", "headRefName": "hotfix/11-shares",
             "baseRefName": "main", "body": "Refs #11"},
            {"number": 19, "title": "feat: #8 x", "state": "MERGED", "headRefName": "feat/8-x",
             "baseRefName": "develop", "body": "Closes #8"}]
        state["issues"][0]["comments"] = [{"body": "Withdrawn by @eval: no longer needed\n\n<!-- af-withdrawn -->\n"}]
        (self.dir / "state.json").write_text(json.dumps(state), encoding="utf-8")

    def pull(self, number: int) -> dict:
        state = json.loads((self.dir / "state.json").read_text(encoding="utf-8"))
        return next(p for p in state["pulls"] if p["number"] == number)

    def test_pr_list_filters_the_base(self) -> None:
        listed = json.loads(self.gh("pr", "list", "--state", "all", "--base", "develop", "--json", "number").stdout)
        self.assertEqual([p["number"] for p in listed], [20, 19])

    def test_pr_close_with_a_comment(self) -> None:
        closed = self.gh("pr", "close", "20", "--comment", "Withdrawn by @eval: x")
        self.assertEqual(closed.returncode, 0, closed.stderr)
        self.assertEqual((self.pull(20)["state"], self.pull(20)["comments"]), ("CLOSED", [{"body": "Withdrawn by @eval: x"}]))
        self.assertEqual(self.gh("pr", "close", "19").returncode, 1)  # merged
        self.assertEqual(self.gh("pr", "close", "99").returncode, 1)
        self.assertEqual(self.pull(19)["state"], "MERGED")

    def test_user_and_permission(self) -> None:
        self.assertEqual(json.loads(self.gh("api", "user").stdout), {"login": "eval"})
        answer = json.loads(self.gh("api", "repos/o/p/collaborators/eval/permission").stdout)
        self.assertEqual(answer["permission"], "write")
        state = json.loads((self.dir / "state.json").read_text(encoding="utf-8"))
        state.update(login="reader", permission="read")
        (self.dir / "state.json").write_text(json.dumps(state), encoding="utf-8")
        self.assertEqual(json.loads(self.gh("api", "user").stdout), {"login": "reader"})
        self.assertEqual(json.loads(self.gh("api", "repos/o/p/collaborators/reader/permission").stdout)["permission"], "read")

    def test_search_in_comments(self) -> None:
        found = self.gh("issue", "list", "--state", "open", "--search", '"Withdrawn by" in:comments', "--json", "number")
        self.assertEqual(json.loads(found.stdout), [{"number": 11}])
        found = self.gh("issue", "list", "--state", "open", "--search", '"Withdrawn by"', "--json", "number")
        self.assertEqual(json.loads(found.stdout), [])


if __name__ == "__main__":
    unittest.main()
