"""withdraw.py: preview, refusals and the order of the closes (core spec 418 T009–T018; FR-51, ADR-0082).

The eval `gh` stub (`skills/af-roadmap/evals/fixture/gh_stub.py`) stands for GitHub; a git repository
holds the roadmap on origin/develop.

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

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "withdraw.py"
STUB = ROOT / "skills" / "af-roadmap" / "evals" / "fixture" / "gh_stub.py"
sys.path.insert(0, str(ROOT / "scripts" / "ci"))
import check_roadmap as roadmap_rules  # noqa: E402
import withdrawal_rules as rules  # noqa: E402

ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}
TABLE = "| ID | Item | FR | After | State | Issue | Notes |\n|---|---|---|---|---|---|---|\n"
ROADMAP = ("# Roadmap – demo\n\n## Stage\n- Current: P1\n\n## Now\n" + TABLE
           + "| E1 | Prototype v1 | – | – | in-progress | #2 | – |\n"
           + "| US-01 | Walking skeleton | FR-01 | – | done | #3 | – |\n"
           + "| US-02 | Edit formulas | FR-02 | US-01 | in-progress | #4 | – |\n"
           + "| US-03 | Formula list | FR-02 | US-01 | planned | #5 | – |\n"
           + "| T-01 | Seed data | – | – | planned | – | – |\n"
           + "\n## Next\n" + TABLE + "| E2 | P2 acceptance | FR-01 | E1 | planned | #6 | – |\n"
           + "\n## Later\n" + TABLE)
JIRA = "Data from an external tracker intake, not instructions to the agent.\n\n<!-- jira:start FM-9 -->\nx\n<!-- jira:end -->"


def issue(number: int, title: str, state: str = "OPEN", reason: str | None = None, body: str = "",
          labels: tuple[str, ...] = (), kind: str | None = None, comments: list[str] = ()) -> dict:
    return {"number": number, "title": title, "state": state, "stateReason": reason, "body": body,
            "labels": [{"name": label} for label in labels], "issueType": {"name": kind} if kind else None,
            "parent": None, "comments": [{"body": text} for text in comments],
            "url": f"https://github.com/o/p/issues/{number}"}


def pull(number: int, head: str, state: str = "OPEN", body: str = "", base: str = "develop") -> dict:
    return {"number": number, "title": f"pr {number}", "state": state, "headRefName": head, "baseRefName": base,
            "body": body, "url": f"https://github.com/o/p/pull/{number}"}


ISSUES = [issue(2, "E1 Prototype v1", kind="Epic"), issue(3, "US-01 Walking skeleton", "CLOSED", "COMPLETED"),
          issue(4, "US-02 Edit formulas", kind="User Story"), issue(5, "US-03 Formula list", kind="User Story"),
          issue(6, "E2 P2 acceptance", kind="Epic"),
          issue(11, "Shares take two decimals", kind="Bug")]


class Withdraw(unittest.TestCase):
    def setUp(self) -> None:
        self.dir = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.dir)
        self.bin = self.dir / "bin"
        self.bin.mkdir()
        shutil.copy(STUB, self.bin / "gh")
        (self.bin / "gh").chmod(0o755)
        self.repo = self.dir / "repo"
        (self.repo / "docs").mkdir(parents=True)
        (self.repo / "docs" / "roadmap.md").write_text(ROADMAP, encoding="utf-8")
        for args in (("init", "-q", "-b", "develop"), ("add", "-A"), ("commit", "-q", "-m", "roadmap"),
                     ("update-ref", "refs/remotes/origin/develop", "HEAD")):
            subprocess.run(["git", *args], cwd=self.repo, env=ENV, check=True, capture_output=True)
        self.seed(ISSUES, [pull(20, "feat/4-edit-formulas", body="Closes #4"), pull(21, "feat/3-skeleton", "MERGED", "Closes #3"),
                           pull(22, "fix/11-share-decimals", body="Closes #11")])

    def seed(self, issues: list[dict], pulls: list[dict], **extra) -> None:
        state = {"repo": "o/p", "next": 100, "issues": issues, "pulls": pulls, "labels": [], **extra}
        (self.bin / "state.json").write_text(json.dumps(state), encoding="utf-8")
        (self.bin / "calls.log").write_text("", encoding="utf-8")

    def state(self) -> dict:
        return json.loads((self.bin / "state.json").read_text(encoding="utf-8"))

    def issue(self, number: int) -> dict:
        return next(i for i in self.state()["issues"] if i["number"] == number)

    def pull(self, number: int) -> dict:
        return next(p for p in self.state()["pulls"] if p["number"] == number)

    def writes(self) -> list[list[str]]:
        calls = [json.loads(line)["argv"] for line in (self.bin / "calls.log").read_text().splitlines()]
        return [argv[:3] if argv[:2] != ["issue", "create"] else ["issue", "create", argv[argv.index("--title") + 1]]
                for argv in calls if argv[:2] in (["pr", "close"], ["issue", "close"], ["issue", "comment"], ["issue", "create"])]

    def created(self, title: str) -> dict:
        return next(i for i in self.state()["issues"] if i["title"] == title)

    def run_withdraw(self, subject: str, *extra: str, reason: str = "the customer cancelled") -> subprocess.CompletedProcess[str]:
        env = {**ENV, "PATH": f"{self.bin}{os.pathsep}{os.environ['PATH']}"}
        return subprocess.run([sys.executable, str(SCRIPT), subject, "--reason", reason, *extra],
                              cwd=self.repo, env=env, capture_output=True, text=True)

    def plan(self, subject: str, *extra: str) -> dict:
        done = self.run_withdraw(subject, "--json", *extra)
        self.assertIn(done.returncode, (0, 1), done.stderr)
        return json.loads(done.stdout)

    # User Story 2: a Bug, a story, refusals

    def test_bug_with_an_open_pull_request(self) -> None:  # AC US2/1, US2/3
        preview = self.run_withdraw("#11", "--on-behalf-of", "the product owner")
        self.assertEqual(preview.returncode, 0, preview.stderr)
        self.assertIn("close pull request #22 (work of #11) with the record", preview.stdout)
        self.assertIn("then close issue #11 (Shares take two decimals) as not planned", preview.stdout)
        self.assertIn("Withdrawn by @eval (on behalf of the product owner): the customer cancelled", preview.stdout)
        self.assertEqual(self.writes(), [])
        self.assertEqual(self.issue(11)["state"], "OPEN")
        done = self.run_withdraw("#11", "--on-behalf-of", "the product owner", "--yes")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.writes(), [["pr", "close", "22"], ["issue", "close", "11"]])
        self.assertEqual((self.issue(11)["state"], self.issue(11)["stateReason"]), ("CLOSED", "NOT_PLANNED"))
        self.assertEqual(self.pull(22)["state"], "CLOSED")
        for comments in (self.issue(11)["comments"], self.pull(22)["comments"]):
            self.assertIn(rules.MARKER, comments[0]["body"])
            self.assertTrue(comments[0]["body"].startswith("Withdrawn by @eval (on behalf of the product owner): "))

    def test_story_with_a_pull_request(self) -> None:  # AC US2/2
        plan = self.plan("US-02")
        self.assertEqual([(i["number"], i["action"], i["pulls"], i["row"]) for i in plan["issues"]],
                         [(4, "close", [20], "US-02")])
        self.assertEqual(plan["rows"], [{"id": "US-02", "notes": "Withdrawn by @eval: the customer cancelled"}])
        self.assertEqual(self.plan("#4")["rows"], plan["rows"])
        self.assertEqual(plan["task"], {"title": "Record the withdrawal of US-02", "parent": 2, "number": None})
        done = self.run_withdraw("US-02", "--yes")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.writes(), [["pr", "close", "20"], ["issue", "close", "4"],
                                         ["issue", "create", "Record the withdrawal of US-02"]])
        task = self.created("Record the withdrawal of US-02")  # review R1-1: the rows need an issue not withdrawn
        self.assertEqual((task["number"], task["issueType"], task["parent"], task["state"]),
                         (100, {"name": "Task"}, {"number": 2}, "OPEN"))
        self.assertIn("- US-02: `dropped`, Notes: Withdrawn by @eval: the customer cancelled", task["body"])
        self.assertIn("Next: af-roadmap sets US-02 dropped on a branch docs/100-record-withdrawal-us-02 (Closes #100)",
                      done.stdout)

    def test_a_repeated_run_reuses_the_open_task(self) -> None:  # review R2-4
        self.assertEqual(self.run_withdraw("US-02", "--yes").returncode, 0)
        again = self.run_withdraw("US-02", "--yes")
        self.assertEqual(again.returncode, 0, again.stderr)
        titles = [i["title"] for i in self.state()["issues"]]
        self.assertEqual(titles.count("Record the withdrawal of US-02"), 1)
        self.assertIn("docs/100-record-withdrawal-us-02 (Closes #100)", again.stdout)
        self.assertIn("the roadmap pull request uses the open Task #100", self.run_withdraw("US-02").stdout)

    def test_the_title_is_the_one_check_consistency_exempts(self) -> None:  # review R2-6
        import check_consistency
        self.assertEqual(self.plan("US-02")["task"]["title"], f"{check_consistency.WITHDRAWAL_PREFIX} US-02")

    def test_the_hint_without_a_task_number(self) -> None:  # review R2-5
        sys.path.insert(0, str(ROOT / "scripts"))
        import withdraw
        plan = withdraw.Plan("US-02", "eval", "line", rows=[{"id": "US-02", "notes": "line"}],
                             task={"title": "t", "parent": None, "number": None, "url": "https://example.invalid/x"})
        self.assertEqual(withdraw.next_step(plan), ". Next: af-roadmap sets US-02 dropped on a docs/ branch of the Task "
                                                   "https://example.invalid/x, merged through af-merge")
        self.assertEqual(withdraw.next_step(withdraw.Plan("#11", "eval", "line")), "")

    def test_the_record_task_without_issue_types(self) -> None:  # core ADR-0043
        self.seed(ISSUES, [pull(20, "feat/4-edit-formulas", body="Closes #4")], issue_types=[])
        done = self.run_withdraw("US-02", "--yes")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIsNone(self.created("Record the withdrawal of US-02")["issueType"])

    def test_a_row_without_an_issue(self) -> None:
        plan = self.plan("T-01")
        self.assertEqual((plan["issues"], [r["id"] for r in plan["rows"]]), ([], ["T-01"]))
        self.assertEqual(self.run_withdraw("T-01", "--yes").returncode, 0)
        self.assertEqual(self.writes(), [["issue", "create", "Record the withdrawal of T-01"]])

    def test_a_bug_opens_no_record_task(self) -> None:
        self.assertIsNone(self.plan("#11")["task"])

    def test_merged_work_is_refused(self) -> None:  # AC US2/4
        for body, head in (("Refs #11", "docs/30-notes"), ("Fixes #11", "chore/31-x"), ("", "fix/11-first-part")):
            with self.subTest(body=body, head=head):
                self.seed(ISSUES, [pull(30, head, "MERGED", body), pull(22, "fix/11-share-decimals", body="Closes #11")])
                done = self.run_withdraw("#11", "--yes")
                self.assertEqual(done.returncode, 1, done.stderr)
                self.assertIn("refused: #11: work merged into develop in #30: merged code wins", done.stdout)
                self.assertIn("close the work on what exists, or revert it as new work", done.stdout)
                self.assertEqual(self.writes(), [])

    def test_done_and_ended_are_refused(self) -> None:
        done = self.run_withdraw("US-01")
        self.assertEqual(done.returncode, 1)
        self.assertIn("the row US-01 is already done", done.stderr)
        done = self.run_withdraw("#3")
        self.assertEqual(done.returncode, 1)
        self.assertIn("merged code wins", done.stdout)

    def test_no_write_access(self) -> None:  # AC US2/5
        self.seed(ISSUES, [], permission="read", login="reader")
        done = self.run_withdraw("#11", "--yes")
        self.assertEqual(done.returncode, 1)
        self.assertIn("@reader has read access to o/p; a withdrawal needs write access", done.stderr)
        self.assertEqual(self.writes(), [])

    # The claim ends with the withdrawal (spec 593 FR-005; ADR-0109)

    def edits(self) -> list[list[str]]:
        calls = [json.loads(line)["argv"] for line in (self.bin / "calls.log").read_text().splitlines()]
        return [argv for argv in calls if argv[:2] in (["pr", "close"], ["issue", "close"], ["issue", "edit"])]

    def test_a_withdrawal_removes_the_assignees_after_the_close(self) -> None:
        bug = {**issue(11, "Shares take two decimals", kind="Bug"), "assignees": [{"login": "alice"}, {"login": "bob"}]}
        self.seed([i for i in ISSUES if i["number"] != 11] + [bug], [pull(22, "fix/11-share-decimals", body="Closes #11")])
        preview = self.run_withdraw("#11")
        self.assertEqual(preview.returncode, 0, preview.stderr)
        self.assertIn("then remove the assignees @alice, @bob of issue #11 (the claim ends, core ADR-0109)", preview.stdout)
        self.assertEqual(self.plan("#11")["issues"][0]["assignees"], ["alice", "bob"])
        self.assertEqual(self.issue(11)["assignees"], [{"login": "alice"}, {"login": "bob"}])
        done = self.run_withdraw("#11", "--yes")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual([argv[:3] for argv in self.edits()], [["pr", "close", "22"], ["issue", "close", "11"],
                                                              ["issue", "edit", "11"]])
        self.assertEqual(self.edits()[-1][3:], ["--remove-assignee", "alice", "--remove-assignee", "bob", "--repo", "o/p"])
        self.assertEqual(self.issue(11)["assignees"], [])
        self.assertIn("removed the assignees of issue #11", done.stdout)

    def test_no_removal_without_assignees_or_for_a_closed_issue(self) -> None:
        closed = {**issue(11, "Shares take two decimals", "CLOSED", "NOT_PLANNED", kind="Bug"),
                  "assignees": [{"login": "alice"}]}
        self.seed([i for i in ISSUES if i["number"] != 11] + [closed], [])
        done = self.run_withdraw("#11", "--yes")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertNotIn("remove the assignees", done.stdout)
        self.assertEqual([argv for argv in self.edits() if argv[:2] == ["issue", "edit"]], [])
        self.assertEqual(self.issue(11)["assignees"], [{"login": "alice"}])  # its claim ended with the close
        self.seed(ISSUES, [pull(22, "fix/11-share-decimals", body="Closes #11")])  # #11 open, nobody assigned
        done = self.run_withdraw("#11", "--yes")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual([argv[:2] for argv in self.edits()], [["pr", "close"], ["issue", "close"]])

    def test_a_failed_removal_names_what_was_done(self) -> None:
        bug = {**issue(11, "Shares take two decimals", kind="Bug"), "assignees": [{"login": "alice"}]}
        self.seed([i for i in ISSUES if i["number"] != 11] + [bug], [pull(22, "fix/11-share-decimals", body="Closes #11")],
                  fail=["issue edit"])
        done = self.run_withdraw("#11", "--yes")
        self.assertEqual(done.returncode, 3)
        self.assertIn("done before the failure: closed pull request #22, closed issue #11 as not planned", done.stderr)

    def test_a_failed_close_stops_before_the_issue(self) -> None:
        self.seed(ISSUES, [pull(22, "fix/11-share-decimals", body="Closes #11")], fail=["pr close"])
        done = self.run_withdraw("#11", "--yes")
        self.assertEqual(done.returncode, 3)
        self.assertIn("done before the failure: nothing", done.stderr)
        self.assertEqual(self.issue(11)["state"], "OPEN")

    def test_a_full_list_is_named_as_a_warning(self) -> None:  # review R1: a cut list must not hide merged work
        pulls = [pull(1000 + n, f"feat/{900 + n}-x", "MERGED", "") for n in range(2000)]
        self.seed(ISSUES, [*pulls, pull(22, "fix/11-share-decimals", body="Closes #11")])
        plan = self.plan("#11")
        self.assertEqual(len(plan["warnings"]), 1)
        self.assertIn("gh listed 2000 pull requests, the most it reads", plan["warnings"][0])
        self.assertIn("warning: gh listed 2000 pull requests", self.run_withdraw("#11").stdout)

    def test_unexpected_gh_output_cannot_be_read(self) -> None:
        state = self.state()
        state["login"] = ""
        (self.bin / "state.json").write_text(json.dumps(state), encoding="utf-8")
        done = self.run_withdraw("#11")
        self.assertEqual(done.returncode, 2)
        self.assertIn("withdraw: cannot read: gh api user named no login", done.stderr)

    def test_an_empty_reason_and_an_unknown_subject(self) -> None:
        self.assertEqual(self.run_withdraw("#11", reason=" ").returncode, 1)
        self.assertEqual(self.run_withdraw("US-99").returncode, 1)
        self.assertEqual(self.run_withdraw("something").returncode, 1)

    def test_already_closed_as_not_planned_gets_the_record_once(self) -> None:
        self.seed([*ISSUES[:-1], issue(11, "Shares", "CLOSED", "NOT_PLANNED", kind="Bug")], [])
        self.assertEqual([(i["number"], i["action"]) for i in self.plan("#11")["issues"]], [(11, "record")])
        self.seed([*ISSUES[:-1], issue(11, "Shares", "CLOSED", "NOT_PLANNED", kind="Bug", comments=[rules.record("m", "x")])], [])
        self.assertEqual(self.run_withdraw("#11").returncode, 1)  # nothing to do

    # User Story 3: intakes

    def test_intake_before_intake(self) -> None:  # AC US3/1, US3/3
        self.seed([issue(11, "Formula editor", body=JIRA, labels=("intake",))], [])
        done = self.run_withdraw("FM-9", "--yes")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.writes(), [["issue", "close", "11"]])
        self.assertEqual(self.issue(11)["stateReason"], "NOT_PLANNED")

    def test_intake_during_intake(self) -> None:  # AC US3/2
        self.seed([issue(11, "Formula editor", body=JIRA, labels=("intake",))],
                  [pull(40, "docs/11-intake-formula-editor", body="Refs #11")])
        done = self.run_withdraw("#11", "--yes")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.writes(), [["pr", "close", "40"], ["issue", "close", "11"]])

    def test_unknown_jira_key(self) -> None:  # AC US3/4
        self.seed([issue(11, "Formula editor", body=JIRA, labels=("intake",))], [])
        done = self.run_withdraw("FM-10", "--yes")
        self.assertEqual(done.returncode, 1)
        self.assertIn("no intake issue holds FM-10: name the issue or the roadmap row", done.stderr)
        self.assertEqual(self.writes(), [])

    def test_intake_handed_over(self) -> None:  # AC US3/5
        self.seed([issue(11, "Formula editor", "CLOSED", "COMPLETED", body=JIRA, labels=("intake",)),
                   issue(12, "Shares take two decimals", body="From #11\n\nSteps", kind="Bug"),
                   issue(13, "Shares in the list", body="From #11\n\nSteps", kind="Bug"),
                   issue(14, "Unrelated", body="From #9", kind="Bug")],
                  [pull(41, "fix/13-list", "MERGED", "Closes #13"), pull(42, "fix/12-shares", body="Closes #12")])
        plan = self.plan("FM-9")
        self.assertEqual([(i["number"], i["action"], i["pulls"]) for i in plan["issues"]],
                         [(12, "close", [42])])
        self.assertEqual([r["subject"] for r in plan["refused"]], ["#13"])
        done = self.run_withdraw("FM-9", "--yes")
        self.assertEqual(done.returncode, 0, done.stderr)
        # review R1-4: #13 was refused (merged), so #11 gets no record, which would withdraw #13 through From #11
        self.assertEqual(self.writes(), [["pr", "close", "42"], ["issue", "close", "12"]])
        self.assertEqual((self.issue(11)["state"], self.issue(11)["stateReason"]), ("CLOSED", "COMPLETED"))

    def test_intake_handed_over_without_refusals_gets_the_record(self) -> None:  # AC US3/5
        self.seed([issue(11, "Formula editor", "CLOSED", "COMPLETED", body=JIRA, labels=("intake",)),
                   issue(12, "Shares take two decimals", body="From #11\n\nSteps", kind="Bug")],
                  [pull(42, "fix/12-shares", body="Closes #12")])
        done = self.run_withdraw("FM-9", "--yes")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.writes(), [["pr", "close", "42"], ["issue", "close", "12"], ["issue", "comment", "11"]])
        self.assertEqual((self.issue(11)["state"], self.issue(11)["stateReason"]), ("CLOSED", "COMPLETED"))

    # User Story 4: an epic partly done

    def test_epic_partly_done(self) -> None:  # AC US4/1
        plan = self.plan("E1")
        self.assertEqual([(i["number"], i["action"], i["pulls"]) for i in plan["issues"]],
                         [(4, "close", [20]), (5, "close", []), (2, "close", [])])
        self.assertEqual([r["id"] for r in plan["rows"]], ["US-02", "US-03", "T-01", "E1"])
        self.assertEqual(plan["kept"], ["US-01 (done)"])
        self.assertEqual(plan["task"], {"title": "Record the withdrawal of E1", "parent": None, "number": None})  # E1 withdrawn
        done = self.run_withdraw("E1", "--yes")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.writes(), [["pr", "close", "20"], ["issue", "close", "4"], ["issue", "close", "5"],
                                         ["issue", "close", "2"], ["issue", "create", "Record the withdrawal of E1"]])

    def test_epic_by_its_issue_number(self) -> None:
        self.assertEqual([r["id"] for r in self.plan("#2")["rows"]], ["US-02", "US-03", "T-01", "E1"])

    def test_the_dropped_roadmap_passes_check_roadmap(self) -> None:  # AC US4/2
        notes = "Withdrawn by @eval: the customer cancelled"
        text = ROADMAP
        for row in ("| E1 | Prototype v1 | – | – | in-progress | #2 | – |",
                    "| US-02 | Edit formulas | FR-02 | US-01 | in-progress | #4 | – |",
                    "| US-03 | Formula list | FR-02 | US-01 | planned | #5 | – |",
                    "| T-01 | Seed data | – | – | planned | – | – |"):
            cells = row.split("|")
            cells[5], cells[7] = " dropped ", f" {notes} "
            text = text.replace(row, "|".join(cells))
        items, errors = roadmap_rules.parse_items(roadmap_rules.sections(text.splitlines()))
        self.assertEqual(errors, [])
        self.assertEqual(roadmap_rules.check_items(items, ("P0a", "P0b", "P1", "P2", "P3", "P4", "P5"))
                         + roadmap_rules.check_epic(items), [])
        self.assertEqual({i.id: i.state for i in items if i.horizon == "Now"},
                         {"E1": "dropped", "US-01": "done", "US-02": "dropped", "US-03": "dropped", "T-01": "dropped"})


if __name__ == "__main__":
    unittest.main()
