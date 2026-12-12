"""tracker-sync projection: modes project and full (spec 429; FR-49, ADR-0079, ADR-0081).

The bot runs in-process against the fake Jira (every request and answer checked against the
pinned OpenAPI extract), a fake GitHub and a temporary git repository with `develop`, `main`,
the profile and a roadmap. Every test ends with no contract violation.

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import contextlib
import datetime
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts/ci"))
sys.path.insert(0, str(HERE))
import check_roadmap  # noqa: E402
import fake_github  # noqa: E402
import fake_jira  # noqa: E402
import process_rules  # noqa: E402
import repo_builder  # noqa: E402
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

ROWS = [
    "| E1 | Walking skeleton | – | – | in-progress | #1 | – |",
    "| US-01 | Layout and `navigation` | FR-01 | – | ready | #2 | – |",
    "| US-02 | Raw material list | FR-01 | US-01 | planned | – | – |",
    "| T-01 | Set up the repository | – | – | done | #3 | – |",
]
REPO = "demo/app"
START = datetime.datetime(2026, 12, 10, 9, 0, tzinfo=datetime.timezone.utc)


class Projected(unittest.TestCase):
    rows = ROWS

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.repo = repo_builder.Repo(self.root, PROFILE, list(self.rows))
        self.jira = fake_jira.FakeJira().__enter__()
        self.github = fake_github.FakeGitHub(REPO).__enter__()
        self.github.issue(1, "Walking skeleton", kind="Epic")
        self.github.issue(2, "Layout and navigation")
        self.github.issue(3, "Set up the repository", kind="Task", state="closed", reason="completed")
        self.github.issue(7, "Totals are wrong", kind="Bug")
        self.github.issue(8, "An intake", kind=None)
        self.env = {"JIRA_TOKEN": fake_jira.TOKEN, "GITHUB_TOKEN": fake_github.TOKEN, "GITHUB_REPOSITORY": REPO}
        self.now = START

    def tearDown(self) -> None:
        self.github.__exit__(None, None, None)
        self.jira.__exit__(None, None, None)
        self.assertEqual(self.jira.violations, [], "the bot or the fake broke the pinned Jira API")
        self._tmp.cleanup()

    def run_bot(self, mode: str = "project", *extra: str, env: dict | None = None) -> tuple[int, dict, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = tracker_sync.main(["--mode", mode, "--json", *extra, "--root", str(self.root)],
                                     self.env if env is None else env, site_url=self.jira.url, gateway=self.jira.url,
                                     github_url=self.github.url, sleep=lambda _: None, now=self.now)
        text = out.getvalue()
        return code, (json.loads(text) if text.strip() else {}), err.getvalue()

    def ok(self, mode: str = "project", *extra: str) -> dict:
        code, report, err = self.run_bot(mode, *extra)
        self.assertEqual((code, report.get("alarms")), (0, []), err)
        return report

    def ticket(self, item: str) -> dict:
        ref = f"{REPO}#{item[1:]}" if item.startswith("#") else f"{REPO}/{item}"
        found = self.jira.by_ref(ref)
        self.assertIsNotNone(found, f"no ticket for {ref}")
        return found

    def state(self, item: str) -> tuple[str, str | None]:
        ticket = self.ticket(item)
        return ticket["status"], ticket["resolution"]

    def writes(self) -> int:
        return len(self.jira.writes())

    def register(self) -> dict:
        return self.jira.user_properties[(self.jira.project["account"]["accountId"], "ai-factory.demo.app")]

    def later(self, days: float) -> None:
        self.now = self.now + datetime.timedelta(days=days)


class Refusals(Projected):
    """Spec 485 FR-003: a refusal that ends a projection quotes Jira's error text."""

    def test_a_refused_account_names_the_cause(self) -> None:
        self.jira.refuse = {"getCurrentUser"}
        code, _, err = self.run_bot()
        self.assertEqual(code, 2)
        self.assertIn("GET /myself answered 401 (error: Unauthorized; scope does not match)", err)


class Mirrors(unittest.TestCase):
    """The bot is self-contained; its copies of core's rules stay equal to them."""

    def test_patterns_equal_core(self) -> None:
        self.assertEqual(tracker_sync.ITEM_ID.pattern, check_roadmap.ITEM_ID.pattern)
        self.assertEqual(tracker_sync.CLOSING.pattern, check_roadmap.CLOSING.pattern)
        self.assertEqual(tracker_sync.CLOSING.flags, check_roadmap.CLOSING.flags)
        self.assertEqual(tracker_sync.BRANCH_TYPES, process_rules.BRANCH_TYPES)

    def test_rows_of_core_roadmap_equal_check_roadmap(self) -> None:
        text = (ROOT / "docs/roadmap.md").read_text(encoding="utf-8")
        rows, warnings = tracker_sync.roadmap_rows(text)
        items, errors = check_roadmap.parse_items(check_roadmap.sections(text.splitlines()))
        self.assertEqual((warnings, errors), ([], []))
        self.assertEqual([(r.id, r.state, r.issue, r.section) for r in rows],
                         [(i.id, i.state, i.issue, i.horizon) for i in items])
        epics = {r.id: r.epic for r in rows}
        self.assertIsNone(epics["E8"])
        self.assertEqual(epics["US-36"], "E8")


class FirstRun(Projected):
    """User Story 1: one registered ticket per Ref."""

    def test_one_registered_ticket_per_ref(self) -> None:
        report = self.ok()
        self.assertEqual(len(self.jira.issues), 5)  # E1, US-01, US-02, T-01, Bug #7; #8 has no type Bug
        kinds = {item: self.ticket(item)["type"] for item in ("E1", "US-01", "US-02", "T-01", "#7")}
        self.assertEqual(kinds, {"E1": "Epic", "US-01": "Story", "US-02": "Story", "T-01": "Task", "#7": "Bug"})
        us01 = self.ticket("US-01")
        self.assertEqual(us01["summary"], "US-01 Layout and navigation")
        self.assertEqual(us01["labels"], ["af-demo"])
        self.assertEqual(us01["properties"]["ai-factory"]["repository"], REPO)
        self.assertIn(f"ai-factory:{REPO}/US-01", us01["remote_links"])
        self.assertEqual(us01["remote_links"][f"ai-factory:{REPO}/US-01"]["object"]["url"],
                         f"https://github.com/{REPO}/issues/2")
        self.assertIn(f"{REPO}/US-01", json.dumps(us01["description"]))
        self.assertEqual(self.ticket("#7")["summary"], "#7 Totals are wrong")
        # the registration travels in the creating call (ADR-0079)
        creates = [r for r in self.jira.requests if r["operation"] == "createIssue"]
        self.assertTrue(all(r["body"]["properties"][0]["key"] == "ai-factory" for r in creates))
        self.assertEqual({item: self.state(item) for item in ("E1", "US-01", "US-02", "T-01", "#7")},
                         {"E1": ("In Progress", None), "US-01": ("To Do", None), "US-02": ("Approved Backlog", None),
                          "T-01": ("Done", "Done"), "#7": ("To Do", None)})
        register = self.register()
        self.assertEqual(register["label"], "af-demo")
        self.assertEqual(set(register["tickets"]), {f"{REPO}/E1", f"{REPO}/US-01", f"{REPO}/US-02", f"{REPO}/T-01",
                                                    f"{REPO}#7"})
        self.assertIn("5 Ref(s): 4 roadmap row(s), 1 Bug issue(s), 0 intake issue(s)", report["facts"])

    def test_a_second_run_writes_nothing(self) -> None:
        self.ok()
        before = self.writes()
        self.ok()
        self.assertEqual(self.writes(), before)  # SC-004

    def test_an_interrupted_run_never_duplicates(self) -> None:
        self.ok()
        total = self.writes()
        expected = {item: self.state(item) for item in ("E1", "US-01", "US-02", "T-01", "#7")}
        for n in range(1, total + 1):
            with self.subTest(interrupted_at_write=n):
                self.tearDown()
                self.setUp()
                self.jira.break_at_write = n
                code, _, err = self.run_bot()
                self.assertEqual(code, 2, err)
                self.jira.break_at_write = None
                self.ok()
                self.assertEqual(len(self.jira.issues), 5)  # SC-002; by_ref asserts one ticket per Ref
                self.assertEqual({item: self.state(item) for item in expected}, expected)
                for ticket in self.jira.issues.values():
                    self.assertEqual(len(ticket["remote_links"]), 1)

    def test_summary_and_description_follow_the_repository(self) -> None:
        # spec 523 (ADR-0102) reverses spec 429 FR-009: the description of a row without an issue is its Item
        self.ok()
        self.repo.set_roadmap([row.replace("Raw material list", "Raw material catalogue") for row in ROWS])
        report = self.ok()
        self.assertEqual(self.ticket("US-02")["summary"], "US-02 Raw material catalogue")
        self.assertIn("Item: Raw material catalogue", tracker_sync._plain(self.ticket("US-02")["description"]))
        self.assertTrue(any(action.startswith("renamed") for action in report["actions"]))

    def test_dry_run_writes_nothing_and_lists_the_writes(self) -> None:
        report = self.ok("project", "--dry-run")
        self.assertEqual(self.writes(), 0)
        self.assertEqual(self.jira.issues, {})
        self.assertIn("would create a Story for demo/app/US-01 in To Do", report["actions"])
        self.assertEqual(sum(1 for w in report["planned"] if w["operation"] == "create_issue"), 5)
        self.ok()
        self.jira.move(self.ticket("US-01")["key"], "In Review")
        before = self.writes()
        report = self.ok("full", "--dry-run")
        self.assertEqual(self.writes(), before)
        self.assertIn({"from": "In Review", "to": "To Do"},
                      [w["body"] for w in report["planned"] if w["operation"] == "do_transition"])

    def test_duplicate_id_and_removed_row(self) -> None:
        self.repo.set_roadmap(ROWS + ["| US-01 | Again | – | – | planned | – | – |"])
        report = self.ok()
        self.assertIn("roadmap ID US-01 appears twice; the first row is projected", report["warnings"])
        self.assertEqual(self.ticket("US-01")["summary"], "US-01 Layout and navigation")
        key = self.ticket("US-02")["key"]
        self.repo.set_roadmap([row for row in ROWS if "US-02" not in row])
        before = self.writes()
        report = self.ok("full")
        self.assertIn(f"{REPO}/US-02 is no longer in the repository; its ticket {key} is left as it is",
                      report["warnings"])
        self.assertEqual(self.writes(), before)

    def test_register_split_over_parts(self) -> None:
        with mock.patch.object(tracker_sync, "REGISTER_PART", 250):
            self.ok()
            account = self.jira.project["account"]["accountId"]
            parts = self.register()["parts"]
            self.assertGreater(parts, 1)
            for index in range(1, parts + 1):
                value = self.jira.user_properties[(account, "ai-factory.demo.app" + (f".{index}" if index > 1 else ""))]
                self.assertLessEqual(len(json.dumps(value)), 250)
            before = self.writes()
            self.ok()
            self.assertEqual(self.writes(), before)  # the parts read back into the same register

    def test_github_pages_are_followed(self) -> None:
        self.github.page_size = 2
        self.ok()
        self.assertEqual(len(self.jira.issues), 5)

    def test_github_unreachable_stops_before_jira(self) -> None:
        self.github.down = True
        code, _, err = self.run_bot()
        self.assertEqual(code, 2)
        self.assertIn("GitHub GET /repos/demo/app/issues", err)
        self.assertEqual(self.jira.requests, [])


class States(Projected):
    """User Story 2: the computed state and Done (ADR-0081)."""

    def merged(self, number: int, issue: int, base: str = "develop", head: str | None = None, body: str = "",
               at: str = "2026-12-10T10:00:00Z") -> str:
        sha = self.repo.merge(base)
        self.github.pull(number, head or f"feat/{issue}-work", base=base, body=body, state="closed", merged_at=at, sha=sha)
        return sha

    def test_ordinary_work_through_ready_for_deployment_to_done(self) -> None:
        self.repo.release("v0.1.0")
        self.jira.project["versions"] = ["v0.1.0", "0.2.0"]
        self.ok()
        self.repo.set_roadmap([r.replace("| ready |", "| in-progress |") for r in ROWS])
        self.repo.branch("feat/2-layout")
        self.ok()
        self.assertEqual(self.state("US-01"), ("In Progress", None))
        self.github.pull(10, "feat/2-layout")
        self.ok()
        self.assertEqual(self.state("US-01"), ("In Review", None))
        self.merged(10, 2, head="feat/2-layout")
        self.github.close(2)
        self.repo.set_roadmap([r.replace("| ready |", "| done |") for r in ROWS])
        self.ok()
        self.assertEqual(self.state("US-01"), ("Ready for Deployment", None))
        self.repo.release("v0.2.0")
        report = self.ok()
        self.assertEqual(self.state("US-01"), ("Done", "Done"))
        self.assertEqual(self.ticket("US-01")["fixVersions"], ["0.2.0"])  # the name without the leading v
        self.assertIn(f"added the fixVersion of v0.2.0 to {self.ticket('US-01')['key']}", report["actions"])

    def test_fix_version_exact_name_first_and_none_is_no_change(self) -> None:
        self.repo.release("v0.1.0")
        self.jira.project["versions"] = ["0.2.0", "v0.2.0"]
        self.merged(10, 2)
        self.github.close(2)
        self.repo.release("v0.2.0")
        self.ok()
        self.assertEqual(self.ticket("US-01")["fixVersions"], ["v0.2.0"])
        self.merged(11, 7, head="fix/7-totals")
        self.github.close(7)
        self.repo.release("v0.3.0")
        self.ok()
        self.assertEqual((self.state("#7"), self.ticket("#7")["fixVersions"]), (("Done", "Done"), []))

    def test_before_the_first_release_a_closed_issue_is_done(self) -> None:
        self.merged(10, 2)
        self.github.close(2)
        self.ok()
        self.assertEqual(self.state("US-01"), ("Done", "Done"))

    def test_hotfix(self) -> None:
        self.repo.release("v0.1.0")
        self.merged(20, 7, head="fix/7-totals", at="2026-12-10T10:00:00Z")
        self.github.close(7)
        self.ok()
        self.assertEqual(self.state("#7"), ("Ready for Deployment", None))
        self.merged(21, 7, base="main", head="hotfix/7-totals", at="2026-12-10T11:00:00Z")
        self.ok()
        self.assertEqual(self.state("#7"), ("Done", "Done"))

    def test_several_pull_requests_the_last_decides(self) -> None:
        self.repo.release("v0.1.0")
        self.merged(10, 2, head="feat/2-layout", at="2026-12-10T10:00:00Z")
        self.repo.release("v0.2.0")
        self.merged(11, 2, head="feat/30-other", body="Also fixes #2.", at="2026-12-11T10:00:00Z")
        self.github.close(2)
        self.ok()
        self.assertEqual(self.state("US-01"), ("Ready for Deployment", None))

    def test_revert_moves_back_but_never_out_of_done(self) -> None:
        self.repo.release("v0.1.0")
        self.merged(10, 2)
        self.github.close(2)
        self.repo.set_roadmap([r.replace("| ready |", "| done |") for r in ROWS])
        self.ok()
        self.assertEqual(self.state("US-01"), ("Ready for Deployment", None))
        self.github.reopen(2)  # the work was reverted
        self.ok()
        self.assertEqual(self.state("US-01"), ("In Progress", None))
        self.github.close(2)
        self.repo.release("v0.2.0")
        self.ok()
        self.assertEqual(self.state("US-01"), ("Done", "Done"))
        self.github.reopen(2)
        self.ok("full")
        self.assertEqual(self.state("US-01"), ("Done", "Done"))  # Done is monotonic

    def test_monotonic_done_keeps_its_resolution(self) -> None:
        self.github.close(7, "not_planned")
        self.ok()
        self.assertEqual(self.state("#7"), ("Done", "Won't Do"))
        self.github.reopen(7)
        self.jira.move(self.ticket("#7")["key"], "In Progress")
        self.ok("full")
        self.assertEqual(self.state("#7"), ("Done", "Won't Do"))

    def test_monotonic_done_comments_the_stored_origin(self) -> None:
        self.jira.project["resolution_field"] = False
        self.repo.set_roadmap([r.replace("| planned |", "| dropped |") for r in ROWS])
        self.ok()
        self.repo.set_roadmap(ROWS)  # the row is planned again: the ticket stays Done (monotonic)
        self.jira.move(self.ticket("US-02")["key"], "In Progress")
        self.ok("full")
        self.assertEqual(self.state("US-02")[0], "Done")
        comments = [json.dumps(c) for c in self.ticket("US-02")["comments"]]
        self.assertEqual(sum("Resolution: Won't Do (roadmap row dropped)" in c for c in comments), 2)

    def test_wont_do_and_duplicate(self) -> None:
        self.repo.set_roadmap([r.replace("| planned |", "| dropped |") for r in ROWS])
        self.github.issue(9, "Rounding", kind="Bug", state="closed", reason="duplicate")
        self.github.close(7, "not_planned")
        self.ok()
        self.assertEqual(self.state("US-02"), ("Done", "Won't Do"))
        self.assertEqual(self.state("#7"), ("Done", "Won't Do"))
        self.assertEqual(self.state("#9"), ("Done", "Duplicate"))
        self.assertEqual(self.ticket("#7")["comments"], [])

    def test_a_transition_without_the_resolution_field_comments(self) -> None:
        self.jira.project["resolution_field"] = False
        self.github.close(7, "not_planned")
        self.ok()
        self.assertEqual(self.state("#7"), ("Done", "Done"))
        self.assertIn("Resolution: Won't Do (GitHub state_reason not_planned)", json.dumps(self.ticket("#7")["comments"]))

    def test_no_field_and_a_post_function_set_the_computed_resolution_without_a_comment(self) -> None:
        self.jira.project["resolution_field"] = False
        self.github.close(7)
        self.ok()
        self.assertEqual(self.state("#7"), ("Done", "Done"))
        self.assertEqual(self.ticket("#7")["comments"], [])

    def test_epic_done_when_its_items_are_done(self) -> None:
        self.repo.set_roadmap(["| E1 | Walking skeleton | – | – | in-progress | #1 | – |",
                               "| T-01 | Set up the repository | – | – | done | #3 | – |",
                               "| T-02 | Docs | – | – | done | – | – |"])
        self.ok()
        self.assertEqual(self.state("E1"), ("Done", "Done"))

    def test_e_row_done_without_waiting_items_is_done_whatever_its_issue(self) -> None:
        self.repo.set_roadmap([r.replace("| in-progress | #1 |", "| done | #1 |") for r in ROWS])  # issue #1 open
        self.ok()
        self.assertEqual(self.state("E1"), ("Done", "Done"))
        self.assertEqual(self.register()["tickets"][f"{REPO}/E1"]["q"], "roadmap row done")

    def test_t_row_done_without_a_merged_pull_request_is_done_whatever_its_issue(self) -> None:
        self.repo.release("v0.1.0")
        self.github.issue(3, "Set up the repository", kind="Task")  # reopened, the row stays done
        self.github.pull(10, "chore/3-setup")  # open, not merged
        self.github.pull(11, "chore/3-setup", base="feature", state="closed", merged_at="2026-12-10T10:00:00Z",
                         sha=self.repo.merge("develop"))  # merged into another base: it does not count
        self.ok()
        self.assertEqual(self.state("T-01"), ("Done", "Done"))
        self.assertEqual(self.register()["tickets"][f"{REPO}/T-01"]["q"], "roadmap row done")

    def test_t_row_done_without_an_issue_is_done(self) -> None:
        self.repo.release("v0.1.0")
        self.repo.set_roadmap([r.replace("| done | #3 |", "| done | – |") for r in ROWS])
        self.ok()
        self.assertEqual(self.state("T-01"), ("Done", "Done"))

    def test_t_row_done_with_merged_work_waits_for_main(self) -> None:  # ADR-0094
        self.repo.release("v0.1.0")
        self.jira.project["versions"] = ["0.2.0"]
        self.merged(10, 3, head="docs/3-setup")  # a docs-only pull request counts like any other
        self.github.issue(3, "Set up the repository", kind="Task")  # open, as the release Task's until the tag
        self.ok()
        self.assertEqual(self.state("T-01"), ("Ready for Deployment", None))
        self.assertEqual(self.ticket("T-01")["fixVersions"], [])
        self.github.close(3)
        self.ok()
        self.assertEqual(self.state("T-01"), ("Ready for Deployment", None))  # the issue's state does not matter
        self.repo.release("v0.2.0")
        self.ok()
        self.assertEqual(self.state("T-01"), ("Done", "Done"))
        self.assertEqual(self.ticket("T-01")["fixVersions"], ["0.2.0"])

    def test_t_row_done_with_merged_work_before_the_first_release_is_done(self) -> None:
        self.merged(10, 3, head="chore/3-setup")
        self.ok()
        self.assertEqual(self.state("T-01"), ("Done", "Done"))
        self.assertEqual(self.ticket("T-01")["fixVersions"], [])

    def test_e_row_done_waits_for_its_items(self) -> None:  # ADR-0094
        self.repo.release("v0.1.0")
        self.repo.set_roadmap(["| E1 | Walking skeleton | – | – | done | #1 | – |",
                               "| US-01 | Layout and `navigation` | FR-01 | – | done | #2 | – |",
                               "| T-01 | Set up the repository | – | – | done | #3 | – |",
                               "| US-02 | Raw material list | FR-01 | US-01 | deferred | – | – |"])
        self.merged(10, 3, head="chore/3-setup")
        self.ok()
        self.assertEqual(self.state("T-01"), ("Ready for Deployment", None))
        self.assertEqual(self.state("E1"), ("Ready for Deployment", None))
        self.repo.release("v0.2.0")
        self.ok()
        self.assertEqual(self.state("E1"), ("Done", "Done"))  # the deferred item does not hold it back
        self.assertEqual(self.register()["tickets"][f"{REPO}/E1"]["q"], "roadmap row done")

    def test_a_task_registered_done_stays_done_and_gets_its_fix_version(self) -> None:
        self.repo.release("v0.1.0")
        self.jira.project["versions"] = ["0.2.0"]
        self.ok()
        self.assertEqual(self.state("T-01"), ("Done", "Done"))  # the old rule: Done without code
        self.merged(10, 3, head="chore/3-setup")
        self.ok("full")
        self.assertEqual(self.state("T-01"), ("Done", "Done"))  # computed Ready for Deployment: Done is monotonic
        self.repo.release("v0.2.0")
        self.ok()
        self.assertEqual(self.ticket("T-01")["fixVersions"], ["0.2.0"])

    def test_a_failing_git_command_stops(self) -> None:
        real = tracker_sync.Git._run

        def failing(git, *args):
            if args[0] == "tag":
                return tracker_sync.subprocess.CompletedProcess(args, 128, "", "fatal: broken")
            return real(git, *args)

        with mock.patch.object(tracker_sync.Git, "_run", failing):
            code, _, err = self.run_bot()
        self.assertEqual(code, 2)
        self.assertIn("git tag --list failed", err)
        self.assertEqual(self.jira.requests, [])

        def no_tree(git, *args):
            if args[0] == "ls-tree":
                return tracker_sync.subprocess.CompletedProcess(args, 128, "", "fatal: bad object")
            return real(git, *args)

        with mock.patch.object(tracker_sync.Git, "_run", no_tree):
            code, _, err = self.run_bot()
        self.assertEqual(code, 2)  # a git failure is not "no roadmap"
        self.assertIn("git ls-tree -z failed", err)

    def test_no_roadmap_on_develop_projects_the_bugs(self) -> None:
        self.repo.git("rm", "-q", "docs/roadmap.md")
        self.repo.git("commit", "-q", "-m", "docs: no roadmap")
        report = self.ok()
        self.assertIn("no docs/roadmap.md: no roadmap row is projected", report["warnings"])
        self.assertEqual([t["type"] for t in self.jira.issues.values()], ["Bug"])

    def test_incomplete_history_stops(self) -> None:
        self.repo.release("v0.1.0")
        self.github.pull(10, "feat/2-layout", state="closed", merged_at="2026-12-10T10:00:00Z", sha="0" * 40)
        self.github.close(2)
        code, _, err = self.run_bot()
        self.assertEqual(code, 2)
        self.assertIn("is not in the history: check out with fetch-depth 0", err)
        self.assertEqual(self.jira.requests, [])


class DoneWithoutResolution(Projected):
    """Bug #493 (spec 493 FR-003): a ticket moved to Done that stays unresolved gets a comment and an alarm."""

    def setUp(self) -> None:
        super().setUp()
        # the shape of AF before the fix: no field on the transition to Done and no post-function
        self.jira.project["resolution_field"] = False
        self.jira.project["done_sets_resolution"] = False

    def test_done_as_completed_comments_and_raises_an_alarm(self) -> None:
        self.github.close(7)
        code, report, _ = self.run_bot()
        self.assertEqual(code, 1)
        ticket = self.ticket("#7")
        self.assertEqual((ticket["status"], ticket["resolution"]), ("Done", None))
        self.assertIn("Resolution: Done (GitHub state_reason completed)", json.dumps(ticket["comments"]))
        alarms = [a for a in report["alarms"] if a.startswith(f"{ticket['key']} (")]
        self.assertEqual(len(alarms), 1, report["alarms"])
        self.assertIn(f"{ticket['key']} ({REPO}#7) is Done without a resolution", alarms[0])
        self.assertIn("the field Resolution to the transition's screen, or a post-function", alarms[0])

    def test_every_resolution_is_commented(self) -> None:
        self.repo.set_roadmap([r.replace("| planned |", "| dropped |") for r in ROWS])
        self.github.issue(9, "Rounding", kind="Bug", state="closed", reason="duplicate")
        self.github.close(7, "not_planned")
        code, report, _ = self.run_bot()
        self.assertEqual(code, 1)
        for item, text in (("US-02", "Resolution: Won't Do (roadmap row dropped)"),
                           ("#7", "Resolution: Won't Do (GitHub state_reason not_planned)"),
                           ("#9", "Resolution: Duplicate (GitHub state_reason duplicate)"),
                           ("T-01", "Resolution: Done (")):
            with self.subTest(item=item):
                ticket = self.ticket(item)
                self.assertEqual([json.dumps(c).count(text) for c in ticket["comments"]].count(1), 1)
                self.assertTrue(any(a.startswith(f"{ticket['key']} (") for a in report["alarms"]))

    def test_the_field_resolves_with_no_comment_and_no_alarm(self) -> None:
        self.jira.project["resolution_field"] = True
        self.github.close(7)
        self.ok()
        self.assertEqual(self.state("#7"), ("Done", "Done"))
        self.assertEqual(self.ticket("#7")["comments"], [])

    def test_a_dry_run_reads_nothing_back(self) -> None:
        self.github.close(7)
        code, report, _ = self.run_bot("project", "--dry-run")
        self.assertEqual((code, report["alarms"]), (0, []))
        self.assertFalse(any(r["operation"] == "getIssue" for r in self.jira.requests))


class Corrections(Projected):
    """User Story 3: manual moves, the fuse, no path, a resolution left, a deleted ticket."""

    def test_manual_done_is_corrected_with_one_comment(self) -> None:
        self.ok()
        key = self.ticket("US-01")["key"]
        self.jira.move(key, "Done")
        report = self.ok("full")
        self.assertEqual(self.state("US-01"), ("To Do", None))
        self.assertEqual(len(self.ticket("US-01")["comments"]), 1)
        self.assertIn("moved this ticket back from Done to To Do", json.dumps(self.ticket("US-01")["comments"]))
        self.assertIn(f"corrected {key}: Done -> To Do", report["actions"])
        self.assertEqual(self.ticket("US-01")["properties"]["ai-factory"]["corrections"], ["2026-12-10T09:00:00Z"])

    def test_project_leaves_manual_moves_to_full(self) -> None:
        self.ok()
        self.jira.move(self.ticket("US-01")["key"], "In Review")
        self.ok("project")
        self.assertEqual(self.state("US-01"), ("In Review", None))

    def test_the_fuse_stops_the_third_correction_and_resets(self) -> None:
        self.ok()
        key = self.ticket("US-01")["key"]
        for day in range(2):
            self.jira.move(key, "In Review")
            self.ok("full")
            self.assertEqual(self.state("US-01"), ("To Do", None))
            self.later(1)
        self.jira.move(key, "In Review")
        code, report, err = self.run_bot("full", env={**self.env, "GITHUB_ACTIONS": "true"})
        self.assertEqual(code, 1)
        self.assertEqual(self.state("US-01"), ("In Review", None))
        self.assertEqual(len(report["alarms"]), 1)
        self.assertIn("fuse:", report["alarms"][0])
        self.assertIn("corrections resume after 2026-12-17T09:00:00Z", report["alarms"][0])
        self.assertIn("::error title=tracker-sync::fuse:", err)
        self.assertEqual(len(self.ticket("US-01")["comments"]), 1)  # only the first correction of the window
        code, report, _ = self.run_bot("project")  # project carries the open alarm
        self.assertEqual((code, len(report["alarms"])), (1, 1))
        self.later(6)  # 2026-12-18: the first correction left the window
        report = self.ok("full")
        self.assertEqual(self.state("US-01"), ("To Do", None))
        self.assertIn(f"corrected {key}: In Review -> To Do", report["actions"])
        code, report, _ = self.run_bot("project")
        self.assertEqual((code, report["alarms"]), (0, []))

    def test_a_path_of_several_steps(self) -> None:
        self.jira.project["workflow"] = {"New": ["Refining"], "Refining": ["Approved Backlog"],
                                         "Approved Backlog": ["To Do", "Refining"], "To Do": ["In Progress"],
                                         "In Progress": ["Done"], "Done": []}
        self.ok()
        self.assertEqual(self.state("US-01"), ("To Do", None))
        self.assertEqual(self.state("T-01"), ("Done", "Done"))

    def test_no_path_raises_an_alarm(self) -> None:
        self.jira.project["workflow"] = {"New": ["Refining"], "Refining": []}
        code, report, _ = self.run_bot()
        self.assertEqual(code, 1)
        self.assertTrue(any("no path of transitions from Refining to To Do" in alarm for alarm in report["alarms"]))

    def test_a_resolution_left_after_done_raises_an_alarm(self) -> None:
        self.jira.project["clears_resolution"] = False
        self.ok()
        key = self.ticket("US-01")["key"]
        self.jira.move(key, "Done")
        code, report, _ = self.run_bot("full")
        self.assertEqual(code, 1)
        self.assertEqual(self.state("US-01"), ("To Do", "Done"))
        self.assertTrue(any("keeps the resolution Done" in alarm for alarm in report["alarms"]))

    def test_a_deleted_ticket_raises_an_alarm_and_is_not_recreated(self) -> None:
        self.ok()
        key = self.ticket("US-02")["key"]
        del self.jira.issues[key]
        code, report, _ = self.run_bot("full")
        self.assertEqual(code, 1)
        self.assertTrue(any(f"{key} ({REPO}/US-02) is registered but Jira does not return it" in a
                            for a in report["alarms"]))
        self.assertEqual(len(self.jira.issues), 4)
        code, report, _ = self.run_bot("project")
        self.assertEqual((code, len(report["alarms"]), len(self.jira.issues)), (1, 1, 4))


class Labels(Projected):
    """User Story 4: the label belongs to the bot and to one repository (ADR-0079)."""

    def test_a_removed_label_comes_back_with_one_comment(self) -> None:
        self.ok()
        ticket = self.ticket("US-01")
        for _ in range(2):
            ticket["labels"] = ["something-else"]
            report = self.ok("full")
            self.assertEqual(self.ticket("US-01")["labels"], ["something-else", "af-demo"])
            self.assertIn(f"restored the label af-demo on {ticket['key']}", report["actions"])
        self.assertEqual(len(self.ticket("US-01")["comments"]), 1)
        self.assertTrue(self.ticket("US-01")["properties"]["ai-factory"]["label_comment"])

    def test_a_changed_jira_label_replaces_the_old_one(self) -> None:
        self.ok()
        (self.root / ".factory/factory.yaml").write_text(PROFILE.replace("af-demo", "af-new"), encoding="utf-8")
        self.ok()
        for ticket in self.jira.issues.values():
            self.assertEqual(ticket["labels"], ["af-new"])
            self.assertEqual(ticket["comments"], [])
        self.assertEqual(self.register()["label"], "af-new")

    def test_an_interrupted_relabel_is_resumed(self) -> None:
        self.ok()
        (self.root / ".factory/factory.yaml").write_text(PROFILE.replace("af-demo", "af-new"), encoding="utf-8")
        self.jira.break_at_write = self.jira.write_count + 3
        code, _, _ = self.run_bot()
        self.assertEqual(code, 2)
        self.assertEqual(self.register()["label"], "af-demo")
        self.jira.break_at_write = None
        self.ok("project")
        for ticket in self.jira.issues.values():
            self.assertEqual(ticket["labels"], ["af-new"])
            self.assertEqual(ticket["comments"], [])
        self.assertEqual(self.register()["label"], "af-new")

    def test_a_refused_relabel_is_resumed(self) -> None:
        self.ok()
        (self.root / ".factory/factory.yaml").write_text(PROFILE.replace("af-demo", "af-new"), encoding="utf-8")
        key = self.ticket("US-02")["key"]
        self.jira.refuse_edit = {key}
        code, report, _ = self.run_bot()
        self.assertEqual(code, 1)
        self.assertTrue(any(f"edit issue on {key}" in alarm for alarm in report["alarms"]))
        self.assertEqual(self.register()["label"], "af-demo")  # not done yet
        self.jira.refuse_edit = set()
        self.ok("project")
        self.assertEqual(self.jira.issues[key]["labels"], ["af-new"])
        self.assertEqual(self.register()["label"], "af-new")

    def test_a_refusal_unrelated_to_the_label_ends_the_relabel(self) -> None:
        self.ok()
        (self.root / ".factory/factory.yaml").write_text(PROFILE.replace("af-demo", "af-new"), encoding="utf-8")
        self.repo.set_roadmap([r.replace("| planned |", "| ready |") for r in ROWS])
        self.jira.refuse_transition = {self.ticket("US-02")["key"]}
        code, report, _ = self.run_bot()
        self.assertEqual(code, 1)
        self.assertTrue(any("Jira refused to move" in alarm for alarm in report["alarms"]))
        self.assertEqual(self.register()["label"], "af-new")
        self.assertTrue(all(t["labels"] == ["af-new"] for t in self.jira.issues.values()))

    def test_a_dropped_row_comment_names_the_roadmap(self) -> None:
        self.jira.project["resolution_field"] = False
        self.repo.set_roadmap([r.replace("| planned |", "| dropped |") for r in ROWS])
        self.ok()
        self.assertIn("Resolution: Won't Do (roadmap row dropped)", json.dumps(self.ticket("US-02")["comments"]))

    def test_a_foreign_ticket_raises_an_alarm_and_is_not_written(self) -> None:
        self.ok()
        foreign = self.ticket("US-02")
        foreign["properties"]["ai-factory"] = {"schema": 1, "repository": "other/repo", "ref": "other/repo/US-02"}
        before = [r for r in self.jira.writes() if foreign["key"] in r["path"]]
        code, report, _ = self.run_bot("full")
        self.assertEqual(code, 1)
        self.assertEqual(len(report["alarms"]), 1)  # one cause, one alarm
        self.assertIn(f"{foreign['key']} carries the label af-demo but is registered to other/repo", report["alarms"][0])
        self.assertEqual([r for r in self.jira.writes() if foreign["key"] in r["path"]], before)

    def test_intake_candidates_are_left_alone(self) -> None:
        """Outside Ready for AI Intake Review an unregistered ticket is left alone; in it, the intake gate
        takes it (spec 435, test_tracker_sync_intake.py)."""
        self.ok()
        self.jira.created += 1
        self.jira.issues["FIN-99"] = {"id": "49999", "key": "FIN-99", "type": "Initiative", "summary": "From a person",
                                      "labels": ["af-demo"], "description": None, "status": "Refining",
                                      "resolution": None, "fixVersions": [], "properties": {}, "comments": [],
                                      "remote_links": {}, "attachments": [], "links": []}
        report = self.ok("full")
        self.assertIn("tickets with af-demo and no registration (intake candidates): 1", report["facts"])
        self.assertEqual([r for r in self.jira.writes() if "FIN-99" in r["path"]], [])


class RunReport(Projected):
    """User Story 5: the run report."""

    def test_text_markdown_and_report_file(self) -> None:
        summary, path = self.root / "summary.md", self.root / "report.json"
        env = {**self.env, "GITHUB_STEP_SUMMARY": str(summary)}
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = tracker_sync.main(["--mode", "project", "--report", str(path), "--root", str(self.root)], env,
                                     site_url=self.jira.url, gateway=self.jira.url, github_url=self.github.url,
                                     sleep=lambda _: None, now=self.now)
        self.assertEqual(code, 0)
        self.assertIn("(Epic) for demo/app/E1", out.getvalue())
        self.assertIn("Result: 0 alarm(s)", out.getvalue())
        report = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual((report["mode"], report["status"], report["alarms"]), ("project", "ok", []))
        markdown = summary.read_text(encoding="utf-8")
        self.assertIn("### tracker-sync project ✅", markdown)
        self.assertIn("**Changes**", markdown)

    def test_tickets_list_the_whole_register(self) -> None:  # spec 621 FR-001
        report = self.ok()
        keys = {item: self.ticket(item)["key"] for item in ("E1", "US-01", "US-02", "T-01", "#7")}
        self.assertEqual(report["tickets"][f"{REPO}/US-01"], {"key": keys["US-01"], "state": "To Do"})
        self.assertEqual(report["tickets"][f"{REPO}#7"], {"key": keys["#7"], "state": "To Do"})
        self.assertEqual(set(report["tickets"]), {f"{REPO}/E1", f"{REPO}/US-01", f"{REPO}/US-02", f"{REPO}/T-01",
                                                  f"{REPO}#7"})
        self.repo.set_roadmap([row for row in ROWS if "US-02" not in row])  # a Ref no longer projected stays
        code, report, err = self.run_bot("full")
        self.assertEqual(code, 0, err)
        self.assertEqual(report["tickets"][f"{REPO}/US-02"]["key"], keys["US-02"])
        self.assertEqual(len(report["tickets"]), 5)

    def test_a_dry_run_lists_only_tickets_with_a_key(self) -> None:  # spec 621 FR-001
        self.assertEqual(self.ok("project", "--dry-run")["tickets"], {})  # every Ref would be created
        self.ok()
        self.repo.set_roadmap(ROWS + ["| T-02 | A new task | – | – | ready | – | – |"])
        tickets = self.ok("project", "--dry-run")["tickets"]
        self.assertNotIn(f"{REPO}/T-02", tickets)
        self.assertEqual(len(tickets), 5)

    def test_an_error_report_has_no_tickets(self) -> None:  # spec 621 FR-001
        path = self.root / "report.json"
        self.jira.break_at_write = 1
        code, _, _ = self.run_bot("project", "--report", str(path))
        self.assertEqual(code, 2)
        report = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(report["status"], "error")
        self.assertNotIn("tickets", report)
        bootstrap = tracker_sync.Report("bootstrap", tracker_sync.Target("https://example.atlassian.net", "FIN",
                                                                         "af-demo"), False)
        self.assertNotIn("tickets", bootstrap.as_json())

    def test_many_alarms_fit_the_register(self) -> None:
        self.jira.project["workflow"] = {"New": []}  # no path anywhere: one alarm per Ref
        self.repo.set_roadmap(ROWS + [f"| T-{n:02d} | Task {n} | – | – | ready | – | – |" for n in range(10, 40)])
        summary = self.root / "summary.md"
        with mock.patch.object(tracker_sync, "REGISTER_PART", 1500):
            for _ in range(2):
                code, report, err = self.run_bot(env={**self.env, "GITHUB_STEP_SUMMARY": str(summary)})
                self.assertEqual(code, 1, err)
                self.assertGreater(len(report["alarms"]), 30)
            account = self.jira.project["account"]["accountId"]
            parts = self.register()["parts"]
            self.assertGreater(parts, 2)
            values = [self.jira.user_properties[(account, "ai-factory.demo.app" + (f".{i}" if i > 1 else ""))]
                      for i in range(1, parts + 1)]
            self.assertTrue(all(len(json.dumps(v)) <= 1500 for v in values))
            self.assertEqual(sum(len(v["alarms"]) for v in values), len(report["alarms"]))
        markdown = summary.read_text(encoding="utf-8")
        self.assertIn("### tracker-sync project ❌", markdown)
        self.assertIn("**Alarms**", markdown)
        self.assertIn("no path of transitions from New to", markdown)

    def test_tokens_never_printed(self) -> None:
        code, report, err = self.run_bot()
        text = json.dumps(report) + err
        self.assertNotIn(fake_jira.TOKEN, text)
        self.assertNotIn(fake_github.TOKEN, text)


class Claims(Projected):
    """The claim: an open issue with an assignee is In Progress (spec 593 US1; ADR-0109, FR-65)."""

    rows = ROWS + [
        "| US-03 | Reports | FR-01 | – | planned | #4 | – |",
        "| T-02 | Drop the export | – | – | dropped | #5 | – |",
        "| T-03 | Tidy the docs | – | – | done | #6 | – |",
        "| T-04 | From an intake | – | – | ready | #9 | – |",
    ]

    def setUp(self) -> None:
        super().setUp()
        self.github.issue(4, "Reports")
        self.github.issue(5, "Drop the export", kind="Task")
        self.github.issue(6, "Tidy the docs", kind="Task")
        self.github.issue(9, "From an intake", kind="Task", labels=("intake",))

    def unassign(self, number: int) -> None:
        self.github.get(number)["assignees"].clear()

    def test_a_claimed_issue_is_in_progress_without_a_push(self) -> None:
        self.ok()
        self.assertEqual(self.state("US-01"), ("To Do", None))
        self.assertEqual(self.state("US-03"), ("Approved Backlog", None))
        self.assertEqual(self.state("#7"), ("To Do", None))
        self.github.assign(2, "alice")
        self.github.assign(4, "bob")
        self.github.assign(7, "carol")
        self.ok()  # no branch, no push: only the assignees changed
        self.assertEqual(self.state("US-01"), ("In Progress", None))  # a ready row
        self.assertEqual(self.state("US-03"), ("In Progress", None))  # a planned row: the claim wins
        self.assertEqual(self.state("#7"), ("In Progress", None))  # a Bug issue

    def test_any_assignee_counts_and_several_too(self) -> None:
        self.github.assign(2, "alice")
        self.github.assign(2, "dependabot-helper")
        self.ok()
        self.assertEqual(self.state("US-01"), ("In Progress", None))

    def test_removing_the_assignee_returns_to_the_row_state(self) -> None:
        self.github.assign(2, "alice")
        self.github.assign(7, "carol")
        self.ok()
        self.assertEqual(self.state("US-01"), ("In Progress", None))
        self.unassign(2)
        self.unassign(7)
        self.ok()
        self.assertEqual(self.state("US-01"), ("To Do", None))
        self.assertEqual(self.state("#7"), ("To Do", None))

    def test_an_open_pull_request_wins_over_the_claim(self) -> None:
        self.github.assign(2, "alice")
        self.github.pull(10, "feat/2-layout")["draft"] = True  # a draft counts as open
        self.ok()
        self.assertEqual(self.state("US-01"), ("In Review", None))
        self.github.pull(10, "feat/2-layout", state="closed")  # closed without a merge
        self.ok()
        self.assertEqual(self.state("US-01"), ("In Progress", None))  # back to the claim
        self.unassign(2)
        self.ok()
        self.assertEqual(self.state("US-01"), ("To Do", None))

    def test_a_branch_without_an_assignee_still_counts(self) -> None:
        self.repo.branch("feat/2-layout")
        self.ok()
        self.assertEqual(self.state("US-01"), ("In Progress", None))

    def test_the_done_rules_come_first(self) -> None:
        for number in (5, 6):
            self.github.assign(number, "alice")
        self.github.issue(11, "Old work", kind="User Story", state="closed", reason="completed", assignees=("alice",))
        self.repo.set_roadmap(self.rows + ["| US-04 | Old work | FR-01 | – | done | #11 | – |"])
        self.ok()
        self.assertEqual(self.state("T-02"), ("Done", "Won't Do"))  # a dropped row
        self.assertEqual(self.state("T-03"), ("Done", "Done"))  # a T- row done without merged work
        self.assertEqual(self.state("US-04"), ("Done", "Done"))  # a closed issue

    def test_an_intake_issue_assignee_is_not_a_claim(self) -> None:
        self.github.assign(9, "alice")  # the intake claim (ADR-0080)
        self.ok()
        self.assertEqual(self.state("T-04"), ("To Do", None))


if __name__ == "__main__":
    unittest.main()
