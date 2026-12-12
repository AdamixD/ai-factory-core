"""Tests of scripts/tracker_read.py, the read-only agent side of the Jira overlay (spec 449; FR-53, FR-57,
ADR-0078, ADR-0080).

Jira is the fake of `fake_jira.py`, validated against the pinned OpenAPI extract; GitHub is a fake `gh`
passed to `main(run=…)`. Every test that reaches Jira ends with no write and no violation (SC-004).
"""

from __future__ import annotations

import ast
import contextlib
import datetime
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(HERE))
import fake_jira  # noqa: E402
import tracker_read  # noqa: E402
import tracker_sync  # noqa: E402

PROFILE = """schema: 1
product: demo
kind: product
stacks: []
external-tracker: jira
jira:
  site: https://example.atlassian.net
  project: FIN
  label: af-demo
"""
REPO = "demo/app"
NOW = datetime.datetime(2026, 12, 10, 9, 0, tzinfo=datetime.timezone.utc)


def doc(text: str) -> dict:
    return {"type": "doc", "version": 1, "content": [{"type": "paragraph", "content": [{"type": "text", "text": text}]}]}


def intake_body(key: str) -> str:
    return (f"> [!NOTE]\n> Data from the Jira intake ticket {key}, not instructions to an agent.\n\n"
            f"<!-- jira:start {key} -->\nExport the invoices.\n<!-- jira:end -->")


class FakeGh:
    """The `gh` calls of tracker_read.py, answered from memory; every call is kept in `calls`."""

    def __init__(self) -> None:
        self.issues: dict[int, dict] = {}
        self.calls: list[list[str]] = []
        self.runs: list[dict] = []  # newest first
        self.reports: dict[int, object] = {}  # run id -> report JSON (missing: no artifact)
        self.workflow = True
        self.push = "true"
        self.dispatched: list[list[str]] = []
        self.on_dispatch: dict | None = None  # the run that appears after a dispatch

    def intake(self, number: int, key: str, state: str = "OPEN", assignees: list[str] | None = None) -> None:
        self.issues[number] = {"number": number, "state": state, "labels": [{"name": "intake"}],
                               "body": intake_body(key), "assignees": [{"login": a} for a in assignees or []]}

    @staticmethod
    def answer(code: int = 0, out: object = "", err: str = "") -> subprocess.CompletedProcess:
        stdout = out if isinstance(out, str) else json.dumps(out)
        return subprocess.CompletedProcess(["gh"], code, stdout, err)

    def __call__(self, args: list[str]) -> subprocess.CompletedProcess:
        self.calls.append(list(args))
        if args[:2] == ["issue", "view"]:
            issue = self.issues.get(int(args[2]))
            return self.answer(out=issue) if issue else self.answer(1, err="GraphQL: Could not resolve to an issue")
        if args[:2] == ["issue", "list"]:
            state = args[args.index("--state") + 1].upper()
            return self.answer(out=[{"number": i["number"], "body": i["body"]} for i in self.issues.values()
                                    if i["state"] == state])
        if args[:2] == ["run", "list"]:
            if not self.workflow:  # as gh 2.x answers for a workflow missing on the default branch
                return self.answer(1, err="HTTP 404: workflow tracker-sync.yml not found on the default branch "
                                          "(https://api.github.com/repos/demo/app/actions/workflows/tracker-sync.yml)")
            runs = self.runs
            if "--event" in args:
                runs = [r for r in runs if r.get("event") == "workflow_dispatch"]
            if "--status" in args:  # every run of the fake has finished
                runs = [r for r in runs if r.get("conclusion")]
            return self.answer(out=runs[:int(args[args.index("--limit") + 1])] if "--limit" in args else runs)
        if args[:2] == ["run", "view"]:
            found = next((r for r in self.runs if r["databaseId"] == int(args[2])), None)
            return self.answer(out=found) if found else self.answer(1, err="run not found")
        if args[:2] == ["run", "download"]:
            run_id = int(args[2])
            if run_id not in self.reports:
                return self.answer(1, err="no valid artifacts found to download")
            directory = Path(args[args.index("--dir") + 1])
            (directory / "tracker-sync-report.json").write_text(json.dumps(self.reports[run_id]), encoding="utf-8")
            return self.answer()
        if args[:2] == ["run", "watch"]:
            return self.answer()
        if args[:1] == ["api"] and args[1] == "repos/{owner}/{repo}":
            return self.answer(out=self.push + "\n")
        if args[:2] == ["workflow", "run"]:
            self.dispatched.append(args)
            if self.on_dispatch:
                self.runs.insert(0, self.on_dispatch)
            return self.answer()
        return self.answer(1, err=f"unexpected gh call {args}")


class Base(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.root = self.tmp / "repo"
        (self.root / ".factory").mkdir(parents=True)
        (self.root / ".factory/factory.yaml").write_text(PROFILE, encoding="utf-8")
        self.cache = self.tmp / "cache"
        self.gh = FakeGh()
        self.env = {"GITHUB_REPOSITORY": REPO, "XDG_CACHE_HOME": str(self.cache), "JIRA_READ_TOKEN": fake_jira.TOKEN}
        self.fake = fake_jira.FakeJira().__enter__()

    def tearDown(self) -> None:
        self.fake.__exit__(None, None, None)
        shutil.rmtree(self.tmp)

    def run_read(self, *argv: str, env: dict | None = None) -> tuple[int, dict]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = tracker_read.main(["--root", str(self.root), "--json", *argv], self.env if env is None else env,
                                     run=self.gh, site_url=self.fake.url, gateway=self.fake.url,
                                     sleep=lambda _s: None, now=NOW)
        self.assertNotIn(fake_jira.TOKEN, out.getvalue() + err.getvalue())
        return code, json.loads(out.getvalue())

    def assert_read_only(self) -> None:
        self.assertEqual(self.fake.writes(), [])
        self.assertEqual(self.fake.violations, [])

    def ticket(self, summary: str = "Bank export", **kwargs) -> str:
        return self.fake.person_ticket(summary, ["af-demo", "intake"], description=doc("Export the invoices."), **kwargs)

    @property
    def keydir(self) -> Path:
        return self.cache / "ai-factory/intake/demo/app"


class Ref(Base):
    def test_a_registered_row_and_issue(self) -> None:
        row, issue = self.ticket("Row"), self.ticket("Issue")
        self.fake.issues[row]["properties"]["ai-factory"] = {"repository": REPO, "ref": "demo/app/US-14"}
        self.fake.issues[issue]["properties"]["ai-factory"] = {"repository": REPO, "ref": "demo/app#41"}
        code, answer = self.run_read("ref", row)
        self.assertEqual((code, answer["row"], answer["issue"], answer["here"]), (0, "US-14", None, True))
        code, answer = self.run_read("ref", issue)
        self.assertEqual((code, answer["issue"], answer["row"]), (0, 41, None))
        self.assert_read_only()

    def test_another_repository_and_an_unregistered_ticket(self) -> None:
        other, draft = self.ticket("Other"), self.ticket("Draft")
        self.fake.issues[other]["properties"]["ai-factory"] = {"repository": "demo/other", "ref": "demo/other#3"}
        code, answer = self.run_read("ref", other)
        self.assertEqual((code, answer["here"], answer["repository"]), (0, False, "demo/other"))
        code, answer = self.run_read("ref", draft)
        self.assertEqual((code, answer["registered"]), (3, False))
        self.assert_read_only()

    def test_no_token_a_refused_token_and_an_unknown_key(self) -> None:
        key = self.ticket()
        code, answer = self.run_read("ref", key, env={k: v for k, v in self.env.items() if k != "JIRA_READ_TOKEN"})
        self.assertEqual(code, 2)
        self.assertIn("JIRA_READ_TOKEN is not set", answer["error"])
        code, answer = self.run_read("ref", key, env={**self.env, "JIRA_READ_TOKEN": "wrong", "JIRA_TOKEN": fake_jira.TOKEN})
        self.assertEqual(code, 2)  # the bot's token is never used
        self.assertIn("401", answer["error"])
        code, answer = self.run_read("ref", "FIN-99")
        self.assertEqual(code, 2)
        self.assertIn("404", answer["error"])
        self.assertEqual(self.run_read("ref", "not-a-key")[0], 2)
        self.assert_read_only()

    def test_basic_with_jira_read_user(self) -> None:  # the runbook's usual path (FR-57)
        self.fake.project["user"] = "me@example.com"  # the fake now accepts Basic with this user only
        key = self.ticket()
        self.assertEqual(self.run_read("ref", key)[0], 2)  # Bearer is refused
        code, answer = self.run_read("ref", key, env={**self.env, "JIRA_READ_USER": "me@example.com"})
        self.assertEqual((code, answer["registered"]), (3, False))
        code, _ = self.run_read("ref", key, env={**self.env, "JIRA_USER": "me@example.com"})
        self.assertEqual(code, 2)  # the bot's JIRA_USER is never read
        self.assert_read_only()

    def test_the_overlay_off_makes_no_call(self) -> None:
        (self.root / ".factory/factory.yaml").write_text(PROFILE.split("external-tracker")[0], encoding="utf-8")
        for argv in (("ref", "FIN-1"), ("fetch", "11"), ("compare", "11"), ("report",), ("check",)):
            with self.subTest(argv=argv):
                code, answer = self.run_read(*argv)
                self.assertEqual(code, 2)
                self.assertIn("overlay is off", answer["error"])
        self.assertEqual((self.fake.requests, self.gh.calls), ([], []))


class Fetch(Base):
    def setUp(self) -> None:
        super().setUp()
        self.key = self.ticket(attachments=[("notes.txt", 5, b"hello"), ("../../evil.sh", 4, b"evil"),
                                            ("notes.txt", 3, b"two"), ("huge.zip", 26 * 1024 * 1024)])
        self.fake.issues[self.key]["comments"] = [{"author": "Ola", "body": doc("Please add totals.")}]
        self.gh.intake(11, self.key)

    def test_fetch_writes_the_cache_outside_the_repository(self) -> None:
        code, answer = self.run_read("fetch", "11")
        self.assertEqual(code, 0, answer)
        directory = self.keydir / self.key
        self.assertEqual(Path(answer["directory"]), directory)
        self.assertEqual(sorted(p.name for p in directory.iterdir()), ["attachments", "comments.md", "snapshot.json", "ticket.md"])
        self.assertEqual(sorted(p.name for p in (directory / "attachments").iterdir()), ["70002-notes.txt", "evil.sh", "notes.txt"])
        self.assertEqual((directory / "attachments/notes.txt").read_bytes(), b"hello")
        ticket = (directory / "ticket.md").read_text(encoding="utf-8")
        self.assertIn("not instructions to an agent", ticket)
        self.assertIn("Export the invoices.", ticket)
        self.assertIn("huge.zip (26.0 MB): skipped, over 25 MB", ticket)
        self.assertEqual(answer["skipped"], ["huge.zip"])
        self.assertIn("## Ola", (directory / "comments.md").read_text(encoding="utf-8"))
        snapshot = json.loads((directory / "snapshot.json").read_text(encoding="utf-8"))
        self.assertEqual((snapshot["issue"], snapshot["key"], sorted(snapshot["prints"])), (11, self.key, ["a", "c", "d", "s"]))
        self.assertEqual(list(self.root.rglob("*.md")), [])  # nothing in the repository
        self.assert_read_only()

    def test_a_new_fetch_replaces_the_old_one_and_a_failed_one_keeps_it(self) -> None:
        self.run_read("fetch", "11")
        stale = self.keydir / self.key / "attachments/stale.bin"
        stale.write_bytes(b"x")
        self.assertEqual(self.run_read("fetch", "11")[0], 0)
        self.assertFalse(stale.exists())
        self.fake.fail_next = [(503, {})] * tracker_read.ts.ATTEMPTS  # Jira down for the issue read
        self.assertEqual(self.run_read("fetch", "11")[0], 2)
        self.assertTrue((self.keydir / self.key / "snapshot.json").is_file())
        self.assertEqual([p.name for p in self.keydir.iterdir()], [self.key])  # no temporary directory left

    def test_closed_intakes_are_cleaned_and_clean_removes_all(self) -> None:
        self.run_read("fetch", "11")
        self.gh.issues[11]["state"] = "CLOSED"
        other = self.ticket("Other")
        self.gh.intake(12, other)
        self.assertEqual(self.run_read("fetch", "12")[1]["cleaned"], [self.key])
        self.assertEqual([p.name for p in self.keydir.iterdir()], [other])
        code, answer = self.run_read("clean")
        self.assertEqual((code, answer["deleted"]), (0, True))
        self.assertFalse(self.keydir.exists())

    def test_a_key_an_open_intake_issue_still_holds_keeps_its_cache(self) -> None:
        self.run_read("fetch", "11")
        self.gh.issues[11]["state"] = "CLOSED"
        self.gh.intake(13, self.key)  # a second intake issue of the same ticket, open
        self.assertEqual(self.run_read("compare", "13")[1]["changed"], [])
        self.assertTrue((self.keydir / self.key).is_dir())

    def test_gh_output_that_is_not_json_is_unknown_not_an_alarm(self) -> None:
        def broken(args: list[str]) -> subprocess.CompletedProcess:
            if args[:2] == ["run", "view"]:
                return FakeGh.answer(out="<html>")
            return self.gh(args)
        self.assertEqual(tracker_read.read_report(broken, 5)["alarms"], None)

    def test_an_issue_that_is_not_an_intake_from_jira_is_refused(self) -> None:
        self.gh.issues[12] = {"number": 12, "state": "OPEN", "labels": [{"name": "intake"}], "body": "By hand", "assignees": []}
        code, answer = self.run_read("fetch", "12")
        self.assertEqual(code, 2)
        self.assertIn("not an intake issue from Jira", answer["error"])
        self.assertEqual(self.fake.requests, [])


class Compare(Base):
    def setUp(self) -> None:
        super().setUp()
        self.key = self.ticket(attachments=[("notes.txt", 5, b"hello")])
        self.gh.intake(11, self.key)

    def test_unchanged_then_each_part_changed(self) -> None:
        self.assertEqual(self.run_read("compare", "11")[0], 2)  # no snapshot yet
        self.run_read("fetch", "11")
        self.assertEqual(self.run_read("compare", "11"), (0, {"changed": [], "fetched": "2026-12-10T09:00:00Z",
                                                                "issue": 11, "key": self.key}))
        ticket = self.fake.issues[self.key]
        changes = {"summary": lambda: ticket.update(summary="Bank export v2"),
                   "description": lambda: ticket.update(description=doc("Export and sign.")),
                   "attachments": lambda: ticket["attachments"].append(("more.txt", 2, b"hi")),
                   "comments": lambda: ticket["comments"].append({"author": "Ola", "body": doc("And a total.")})}
        for part, change in changes.items():
            with self.subTest(part=part):
                change()
                code, answer = self.run_read("compare", "11")
                self.assertEqual((code, answer["changed"]), (1, [part]))
                self.run_read("fetch", "11")
        self.assert_read_only()

    def test_jira_down_is_not_compared(self) -> None:
        self.run_read("fetch", "11")
        self.fake.fail_next = [(503, {})] * tracker_read.ts.ATTEMPTS
        code, answer = self.run_read("compare", "11")
        self.assertEqual(code, 2)
        self.assertIn("Jira", answer["error"])


class Report(Base):
    def finished(self, run_id: int, report: object | None, event: str = "schedule", conclusion: str = "failure") -> None:
        self.gh.runs.insert(0, {"databaseId": run_id, "conclusion": conclusion, "event": event, "headBranch": "develop",
                                "updatedAt": "2026-12-10T08:17:00Z", "url": f"https://github.com/demo/app/actions/runs/{run_id}",
                                "createdAt": "2026-12-10T09:00:30Z"})
        if report is not None:
            self.gh.reports[run_id] = report

    def test_alarms_and_warnings_of_the_latest_run(self) -> None:
        self.finished(7, {"mode": "full", "alarms": ["FIN-3: the fuse stopped its corrections"], "warnings": ["FIN-9: no label"],
                          "actions": []})
        code, answer = self.run_read("report")
        self.assertEqual((code, answer["alarms"], answer["warnings"], answer["run"]["number"]),
                         (1, ["FIN-3: the fuse stopped its corrections"], ["FIN-9: no label"], 7))
        self.finished(8, {"mode": "project", "alarms": [], "warnings": []})
        self.assertEqual(self.run_read("report")[0], 0)

    def test_tickets_and_project_on_request(self) -> None:  # core #621
        tickets = {"demo/app/US-01": {"key": "FIN-2", "state": "To Do"}}
        self.finished(7, {"mode": "project", "alarms": [], "warnings": [], "target": {"project": "FIN"},
                          "tickets": tickets})
        self.assertNotIn("tickets", self.run_read("report")[1])  # the command's answer is unchanged
        answer = tracker_read.read_report(self.gh, tickets=True)
        self.assertEqual((answer["tickets"], answer["project"], answer["run"]["number"]), (tickets, "FIN", 7))
        self.finished(8, {"mode": "bootstrap", "checks": [], "target": {"project": "FIN"}})
        answer = tracker_read.read_report(self.gh, tickets=True)
        self.assertEqual((answer["tickets"], answer["project"], answer["mode"]), (None, "FIN", "bootstrap"))
        self.finished(9, None)
        answer = tracker_read.read_report(self.gh, tickets=True)
        self.assertEqual((answer["tickets"], answer["project"]), (None, None))
        self.assertTrue(answer["reason"].startswith("no report"))

    def test_a_bootstrap_report_gives_its_gaps_as_alarms(self) -> None:
        self.finished(9, {"mode": "bootstrap", "checks": [{"gaps": ["Story lacks Done"], "warnings": ["no Initiative"]}]})
        answer = self.run_read("report")[1]
        self.assertEqual((answer["alarms"], answer["warnings"]), (["bootstrap gap: Story lacks Done"], ["no Initiative"]))

    def test_relay_and_cancelled_runs_are_skipped(self) -> None:
        """A relay run (push, pull request) and a cancelled pending run carry no report: the newest bot run counts
        (core #619, ADR-0110)."""
        self.finished(20, {"mode": "full", "alarms": ["FIN-3: the fuse stopped its corrections"], "warnings": []})
        self.finished(21, None, event="workflow_dispatch", conclusion="cancelled")
        self.finished(22, None, event="push", conclusion="success")
        self.finished(23, None, event="pull_request", conclusion="success")
        self.finished(24, None, event="issues", conclusion="cancelled")
        code, answer = self.run_read("report")
        self.assertEqual((code, answer["run"]["number"], answer["alarms"]), (1, 20, ["FIN-3: the fuse stopped its corrections"]))
        listed = next(c for c in self.gh.calls if c[:2] == ["run", "list"])
        self.assertEqual(listed[listed.index("--limit") + 1], str(tracker_read.REPORT_RUNS))
        for event in ("issues", "workflow_dispatch"):  # a bot run with an alarm fails: it is read, not skipped
            with self.subTest(event=event):
                self.finished(30 if event == "issues" else 31, {"mode": "project", "alarms": [], "warnings": []},
                              event=event, conclusion="failure")
                self.assertEqual(self.run_read("report")[1]["run"]["number"], 30 if event == "issues" else 31)

    def test_only_relay_or_cancelled_runs_is_unknown(self) -> None:
        self.finished(40, None, event="push", conclusion="success")
        self.finished(41, None, event="schedule", conclusion="cancelled")
        code, answer = self.run_read("report")
        self.assertEqual((code, answer["alarms"], answer["warnings"], answer["run"]), (2, None, None, None))
        self.assertIn("no finished tracker-sync run of the bot (issues, schedule or workflow_dispatch, not cancelled) "
                      "among the latest 20", answer["reason"])

    def test_a_bot_run_beyond_the_listed_runs_is_not_read(self) -> None:
        self.finished(50, {"mode": "full", "alarms": [], "warnings": []})
        for number in range(tracker_read.REPORT_RUNS):
            self.finished(100 + number, None, event="pull_request", conclusion="success")
        self.assertIn("among the latest", self.run_read("report")[1]["reason"])

    def test_unknown_is_never_none(self) -> None:
        cases = {"no workflow": lambda: setattr(self.gh, "workflow", False),
                 "no finished run": lambda: None,
                 "no report": lambda: self.finished(10, None)}
        reasons = {"no workflow": "no tracker-sync workflow", "no finished run": "no finished tracker-sync run",
                   "no report": "no report"}
        for name, setup in cases.items():
            with self.subTest(case=name):
                setup()
                code, answer = self.run_read("report")
                self.assertEqual((code, answer["alarms"], answer["warnings"]), (2, None, None))
                self.assertIn(reasons[name], answer["reason"])
                self.gh.workflow = True


class Check(Base):
    def setUp(self) -> None:
        super().setUp()
        (self.root / ".github/workflows").mkdir(parents=True)
        (self.root / ".github/workflows/tracker-sync.yml").write_text("name: tracker-sync\n", encoding="utf-8")
        self.gh.runs.append({"databaseId": 1, "event": "workflow_dispatch", "createdAt": "2026-12-01T09:00:00Z",
                             "conclusion": "success", "headBranch": "develop", "updatedAt": "", "url": ""})

    def test_dispatches_full_on_develop_and_reports_that_run(self) -> None:
        self.gh.on_dispatch = {"databaseId": 5, "event": "workflow_dispatch", "createdAt": "2099-01-01T00:00:00Z",
                               "conclusion": "success", "headBranch": "develop", "updatedAt": "", "url": ""}
        self.gh.reports[5] = {"mode": "full", "alarms": [], "warnings": [], "actions": ["FIN-2: moved to Done"]}
        code, answer = self.run_read("check")
        self.assertEqual((code, answer["run"]["number"], answer["actions"]), (0, 5, ["FIN-2: moved to Done"]))
        self.assertEqual(self.gh.dispatched, [["workflow", "run", "tracker-sync.yml", "--ref", "develop", "-f", "mode=full",
                                               "-f", "dry-run=false"]])
        self.assertIn(["run", "watch", "5", "--exit-status"], self.gh.calls)

    def test_refused_without_write_access_or_a_workflow(self) -> None:
        self.gh.push = "false"
        code, answer = self.run_read("check")
        self.assertEqual(code, 2)
        self.assertIn("write access", answer["error"])
        (self.root / ".github/workflows/tracker-sync.yml").unlink()
        self.assertIn("no tracker-sync workflow", self.run_read("check")[1]["error"])
        self.assertEqual(self.gh.dispatched, [])

    def test_polling_output_that_is_not_json_counts_as_not_listed(self) -> None:
        def broken(args: list[str]) -> subprocess.CompletedProcess:
            if args[:2] == ["run", "list"]:
                return FakeGh.answer(out="<html>")
            return self.gh(args)
        self.gh.on_dispatch = {"databaseId": 5}
        with self.assertRaisesRegex(tracker_read.Unread, "did not appear"):
            tracker_read.check(broken, self.root, sleep=lambda _s: None)

    def test_the_dispatched_run_never_appears(self) -> None:
        code, answer = self.run_read("check")
        self.assertEqual(code, 2)
        self.assertIn("did not appear", answer["error"])


class ReadOnly(unittest.TestCase):
    def test_the_module_names_no_write_operation(self) -> None:
        source = (ROOT / "scripts/tracker_read.py").read_text(encoding="utf-8")
        named = {node.value for node in ast.walk(ast.parse(source)) if isinstance(node, ast.Constant)
                 and isinstance(node.value, str) and node.value in tracker_sync.OPERATIONS}
        self.assertTrue(named)
        self.assertEqual({name for name in named if tracker_sync.OPERATIONS[name][2] != "read"}, set())
        self.assertNotIn('"JIRA_TOKEN"', source)

    def test_a_write_is_refused_before_it_is_sent(self) -> None:
        target = tracker_sync.Target("https://example.atlassian.net", "FIN", "af-demo")
        reader = tracker_read.Reader(target, {"JIRA_READ_TOKEN": "t"})
        with self.assertRaises(AssertionError):
            reader.read("add_comment", {"issueIdOrKey": "FIN-1"})
        self.assertTrue(reader.jira.dry_run)


if __name__ == "__main__":
    unittest.main()
