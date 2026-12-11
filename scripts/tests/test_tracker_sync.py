"""tracker-sync: profile, overlay off, bootstrap, dry-run, authentication, retries (spec 424; FR-49, ADR-0078).

The bot runs in-process against the fake Jira (fake_jira.py), which checks every request and
answer against the pinned Jira OpenAPI extract; every test ends with no contract violation.

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import base64
import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(HERE))
import fake_jira  # noqa: E402
import tracker_sync  # noqa: E402

PROFILE = """schema: 1
product: demo
kind: product
stacks: []
external-tracker: jira      # none | jira
jira:
  site: https://example.atlassian.net
  project: FIN
  label: af-demo
"""


def write_profile(root: Path, text: str) -> Path:
    (root / ".factory").mkdir(parents=True, exist_ok=True)
    (root / ".factory/factory.yaml").write_text(text, encoding="utf-8")
    return root


class Repo(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        write_profile(self.root, PROFILE)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def profile(self, text: str) -> None:
        write_profile(self.root, text)


class ProfileReading(Repo):
    def test_jira_target(self) -> None:
        self.assertEqual(tracker_sync.read_target(self.root),
                         tracker_sync.Target("https://example.atlassian.net", "FIN", "af-demo"))

    def test_quoted_values_and_comments(self) -> None:
        self.profile(PROFILE.replace("project: FIN", 'project: "FIN"   # key').replace("label: af-demo", "label: 'af-demo'"))
        self.assertEqual(tracker_sync.read_target(self.root).project, "FIN")
        self.assertEqual(tracker_sync.read_target(self.root).label, "af-demo")

    def test_absent_or_none_is_off(self) -> None:
        self.profile("schema: 1\nproduct: demo\n")
        self.assertIsNone(tracker_sync.read_target(self.root))
        self.profile("schema: 1\nexternal-tracker: none\n")
        self.assertIsNone(tracker_sync.read_target(self.root))

    def test_errors_name_the_key(self) -> None:
        cases = {
            PROFILE.replace("external-tracker: jira", "external-tracker: github"): "external-tracker must be none | jira",
            PROFILE.replace("external-tracker: jira", "external-tracker: none"): "jira is allowed only with",
            PROFILE.split("jira:\n")[0]: "jira: is required",
            PROFILE.replace("  label: af-demo\n", ""): "jira.label is required",
            PROFILE + "  token: x\n": "unknown key jira.token",
            PROFILE.replace("af-demo", "demo"): "jira.label 'demo' must start with af-",
            PROFILE.replace("af-demo", "af:demo"): "must not contain a colon",
            PROFILE.replace("af-demo", "intake"): "must start with af-",
            PROFILE.replace("af-demo", "af-Demo"): "must be lower-case",
            PROFILE.replace("af-demo", "af--demo"): "kebab-case",
            PROFILE.replace("https://example.atlassian.net", "https://example.atlassian.net/"): "jira.site",
            PROFILE.replace("project: FIN", "project: fin"): "jira.project 'fin'",
            PROFILE.replace("  site:", "    site:"): "one key per line indented by 2",
        }
        for text, message in cases.items():
            with self.subTest(message=message):
                self.profile(text)
                with self.assertRaises(tracker_sync.ConfigError) as caught:
                    tracker_sync.read_target(self.root)
                self.assertIn(message, str(caught.exception))

    def test_no_profile_is_a_usage_error(self) -> None:
        empty = Path(self._tmp.name) / "empty"
        empty.mkdir()
        with self.assertRaises(tracker_sync.ConfigError):
            tracker_sync.read_target(empty)


class WithFake(Repo):
    """A repository with the overlay on and a fake trial project."""

    def setUp(self) -> None:
        super().setUp()
        self.fake = fake_jira.FakeJira().__enter__()
        self.env = {"JIRA_TOKEN": fake_jira.TOKEN}
        self.sleeps: list[float] = []

    def tearDown(self) -> None:
        self.fake.__exit__(None, None, None)
        self.assertEqual(self.fake.violations, [], "the bot or the fake broke the pinned Jira API")
        super().tearDown()

    def fresh(self) -> None:
        """A new repository and fake for the next case of a loop (the old fake must be clean)."""
        self.tearDown()
        self.setUp()

    def run_bot(self, *args: str, env: dict | None = None) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = tracker_sync.main([*args, "--root", str(self.root)], self.env if env is None else env,
                                     site_url=self.fake.url, gateway=self.fake.url, sleep=self.sleeps.append)
        return code, out.getvalue(), err.getvalue()

    def bootstrap(self, *extra: str) -> tuple[int, dict]:
        code, out, err = self.run_bot("--mode", "bootstrap", "--json", *extra)
        self.assertEqual(err, "")
        return code, json.loads(out)

    def gaps(self, report: dict) -> list[str]:
        return [gap for check in report["checks"] for gap in check["gaps"]]

    def warnings(self, report: dict) -> list[str]:
        return [warning for check in report["checks"] for warning in check["warnings"]]


class OverlayOff(WithFake):
    def test_no_request_in_any_mode(self) -> None:
        for text in ("schema: 1\nproduct: demo\n", "schema: 1\nexternal-tracker: none\n"):
            self.profile(text)
            for mode in ("bootstrap", "project", "full"):
                with self.subTest(mode=mode, text=text):
                    code, out, _ = self.run_bot("--mode", mode, env={})
                    self.assertEqual(code, 0)
                    self.assertIn("overlay is off", out)
        self.assertEqual(self.fake.requests, [])

    def test_print_tracker(self) -> None:
        self.assertEqual(self.run_bot("--print-tracker")[:2], (0, "jira\n"))
        self.profile("schema: 1\n")
        self.assertEqual(self.run_bot("--print-tracker")[:2], (0, "none\n"))
        self.profile(PROFILE.replace("af-demo", "demo"))
        code, _, err = self.run_bot("--print-tracker")
        self.assertEqual(code, 2)
        self.assertIn("jira.label", err)
        self.assertEqual(self.fake.requests, [])


class Notices(WithFake):
    """FR-010: a run that calls nothing reports as text or JSON and in the job summary."""

    def test_json_summary_and_report_file(self) -> None:
        summary, report = self.root / "summary.md", self.root / "report.json"
        env = {**self.env, "GITHUB_STEP_SUMMARY": str(summary)}
        self.profile("schema: 1\n")
        code, out, _ = self.run_bot("--mode", "full", "--json", "--report", str(report), env=env)
        self.assertEqual((code, json.loads(out)["status"]), (0, "off"))
        self.assertEqual(json.loads(report.read_text(encoding="utf-8")), json.loads(out))
        markdown = summary.read_text(encoding="utf-8")
        self.assertIn("### tracker-sync full\n\nexternal-tracker is none: the overlay is off", markdown)
        self.assertEqual(self.fake.requests, [])


class ProjectionNeeds(WithFake):
    """Spec 429 FR-001: project and full read GitHub and git before any Jira call."""

    def test_github_token_required(self) -> None:
        for mode in ("project", "full"):
            with self.subTest(mode=mode):
                code, _, err = self.run_bot("--mode", mode, env={**self.env, "GITHUB_REPOSITORY": "demo/app"})
                self.assertEqual(code, 2)
                self.assertIn("GITHUB_TOKEN is not set", err)
        self.assertEqual(self.fake.requests, [])

    def test_a_git_repository_required(self) -> None:
        env = {**self.env, "GITHUB_REPOSITORY": "demo/app", "GITHUB_TOKEN": "x"}
        report = self.root / "report.json"
        code, _, err = self.run_bot("--mode", "project", "--report", str(report), env=env)
        self.assertEqual(code, 2)
        self.assertIn("is not a git repository", err)
        self.assertEqual(json.loads(report.read_text(encoding="utf-8"))["status"], "error")
        self.assertEqual(self.fake.requests, [])

    def test_repository_name_required(self) -> None:
        code, _, err = self.run_bot("--mode", "project", env={**self.env, "GITHUB_TOKEN": "x"})
        self.assertEqual(code, 2)
        self.assertIn("cannot name the GitHub repository", err)

    def test_token_required(self) -> None:
        for mode in ("project", "full", "bootstrap"):
            with self.subTest(mode=mode):
                code, _, err = self.run_bot("--mode", mode, env={"JIRA_TOKEN": "  "})
                self.assertEqual(code, 2)
                self.assertIn("JIRA_TOKEN is not set", err)
        self.assertEqual(self.fake.requests, [])

    def test_usage_error(self) -> None:
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(self.run_bot("--mode", "sync")[0], 2)
            self.assertEqual(tracker_sync.main([], {}), 2)


class Bootstrap(WithFake):
    def test_trial_project_is_ready(self) -> None:
        for name in tracker_sync.BOT_TYPES:
            self.fake.person_ticket(f"a {name}", [], kind=name, status="To Do")
        code, report = self.bootstrap()
        self.assertEqual(code, 0)
        self.assertEqual(report["status"], "ok")
        self.assertEqual(self.gaps(report), [])
        self.assertEqual(self.warnings(report), [])
        self.assertEqual([c["id"] for c in report["checks"]],
                         ["token", "project", "states", "hierarchy", "permissions", "resolutions", "done", "link", "label",
                          "scope", "people"])
        self.assertEqual(report["target"]["cloud_id"], fake_jira.CLOUD_ID)
        facts = " ".join(f for c in report["checks"] for f in c["facts"])
        self.assertIn("Initiative: level 0", facts)
        self.assertIn("company-managed", facts)
        self.assertEqual(report["not_checked"], [])
        # the write probe reached Jira, was refused, and created nothing
        self.assertEqual([w["operation"] for w in self.fake.writes()], ["createIssue"])
        self.assertEqual(self.fake.created, len(tracker_sync.BOT_TYPES), "only the tickets of the test")

    def test_paging_reads_every_page(self) -> None:
        self.fake.project["page_size"] = 1
        self.assertEqual(self.bootstrap()[0], 0)
        pages = [r for r in self.fake.requests if r["operation"] == "getCreateIssueMetaIssueTypes"]
        self.assertEqual(len(pages), len(self.fake.project["types"]))

    def assert_one_gap(self, *needles: str) -> dict:
        code, report = self.bootstrap()
        gaps = self.gaps(report)
        self.assertEqual(code, 1, gaps)
        self.assertEqual(report["status"], "gaps")
        self.assertEqual(len(gaps), 1, gaps)
        for needle in needles:
            self.assertIn(needle, gaps[0])
        return report

    def type_(self, name: str) -> dict:
        return next(t for t in self.fake.project["types"] if t["name"] == name)

    def test_missing_state_per_type(self) -> None:
        for name in tracker_sync.BOT_TYPES:
            with self.subTest(type=name):
                self.fresh()
                self.type_(name)["states"].remove("Ready for Deployment")
                self.assert_one_gap(name, "Ready for Deployment")

    def test_state_names_ignore_case(self) -> None:
        self.type_("Story")["states"] = [s.upper() for s in fake_jira.STATES]
        self.assertEqual(self.bootstrap()[0], 0)

    def test_missing_type(self) -> None:
        self.fake.project["types"] = [t for t in self.fake.project["types"] if t["name"] != "Bug"]
        report = self.bootstrap()[1]
        self.assertEqual(self.gaps(report), ["no issue type Bug in the project",
                                             "the account cannot create Bug (not in the create metadata)"])

    def test_initiative_is_only_a_warning(self) -> None:
        self.type_("Initiative")["states"] = ["To Do", "In Progress", "Done"]
        code, report = self.bootstrap()
        self.assertEqual(code, 0)
        self.assertEqual(len(self.warnings(report)), 1)
        self.assertIn("Task for intake", self.warnings(report)[0])
        self.fake.project["types"] = [t for t in self.fake.project["types"] if t["name"] != "Initiative"]
        code, report = self.bootstrap()
        self.assertEqual(code, 0)
        self.assertIn("no issue type Initiative", self.warnings(report)[0])

    def test_hierarchy_levels(self) -> None:
        self.type_("Epic")["level"] = 0
        self.assert_one_gap("Epic is at hierarchy level 0, not 1")
        self.fresh()
        self.type_("Task")["subtask"] = True
        self.assert_one_gap("Task is a subtask type")

    def test_each_missing_permission(self) -> None:
        for permission in tracker_sync.PERMISSIONS:
            with self.subTest(permission=permission):
                self.fresh()
                self.fake.project["permissions"][permission] = False
                if permission == "CREATE_ISSUES":  # the create metadata is empty then too (SC-001)
                    code, report = self.bootstrap()
                    self.assertEqual(code, 1)
                    self.assertEqual(len(self.gaps(report)), 2, self.gaps(report))
                    for gap in self.gaps(report):
                        self.assertIn("CREATE_ISSUES", gap)
                else:
                    self.assert_one_gap(permission)

    def test_admin_permissions_only_warn(self) -> None:
        self.fake.project["permissions"]["ADMINISTER_PROJECTS"] = True
        code, report = self.bootstrap()
        self.assertEqual(code, 0)
        self.assertEqual(len(self.warnings(report)), 1)
        self.assertIn("ADMINISTER_PROJECTS", self.warnings(report)[0])

    def test_each_missing_resolution(self) -> None:
        for resolution in tracker_sync.RESOLUTIONS:
            with self.subTest(resolution=resolution):
                self.fresh()
                self.fake.project["resolutions"].remove(resolution)
                self.assert_one_gap(f"no resolution {resolution}")

    def test_link_type_relates_both_ways(self) -> None:
        self.fake.project["link_types"][-1] = ("Relates", "is related to", "relates to")
        self.assert_one_gap('"relates to"')

    def test_link_type_by_descriptions_not_name(self) -> None:
        self.fake.project["link_types"][-1] = ("Related", "Relates To", "relates to")
        self.assertEqual(self.bootstrap()[0], 0)

    def test_token_rejected_stops(self) -> None:
        code, out, err = self.run_bot("--mode", "bootstrap", "--json", env={"JIRA_TOKEN": "wrong"})
        report = json.loads(out)
        self.assertEqual(code, 1)
        self.assertEqual([c["id"] for c in report["checks"]], ["token"])
        self.assertIn("not accepted", self.gaps(report)[0])

    def test_project_missing_stops(self) -> None:
        self.fake.project["visible"] = False
        report = self.assert_one_gap("project FIN not found or not visible")
        self.assertEqual([c["id"] for c in report["checks"]], ["token", "project"])

    def test_without_write_scope(self) -> None:
        self.fake.project["scopes"].remove("write:jira-work")
        self.assert_one_gap("lacks write:jira-work")

    def test_without_read_scope(self) -> None:
        self.fake.project["scopes"].remove("read:jira-work")
        report = self.assert_one_gap("lacks read:jira-work")
        self.assertEqual([c["id"] for c in report["checks"]], ["token", "project"])

    def test_without_user_scope(self) -> None:
        self.fake.project["scopes"].remove("read:jira-user")
        report = self.assert_one_gap("lacks read:jira-user")
        self.assertEqual([c["id"] for c in report["checks"]], ["token"])

    def test_body_that_is_not_json(self) -> None:
        self.fake.fail_next = [(200, {}, b"<html>maintenance</html>")]
        code, out, err = self.run_bot("--mode", "bootstrap")
        self.assertEqual(code, 2)
        self.assertIn("with a body that is not JSON", err)

    def test_read_scope_fact(self) -> None:
        facts = lambda report: next(c for c in report["checks"] if c["id"] == "scope")["facts"]  # noqa: E731
        fact = "read:jira-user and read:jira-work: no read was refused for its scope"
        self.assertIn(fact, facts(self.bootstrap()[1]))
        self.fake.refuse = {"getIssueLinkTypes"}  # a later read refused for its scope
        report = self.assert_one_gap("Jira answered 401: the token lacks read:jira-work")
        self.assertEqual(next(c for c in report["checks"] if c["gaps"])["id"], "link")
        self.assertNotIn(fact, facts(report))

    def test_not_jira_only(self) -> None:
        self.fake.project["confluence"] = True
        self.assert_one_gap("not Jira-only")

    def test_basic_authentication_with_jira_user(self) -> None:
        self.fake.project["user"] = "ai-factory@serviceaccount.atlassian.com"
        self.assertEqual(self.bootstrap()[0], 1)  # Bearer is refused by a fake that wants Basic
        env = {**self.env, "JIRA_USER": "ai-factory@serviceaccount.atlassian.com"}
        code, out, _ = self.run_bot("--mode", "bootstrap", env=env)
        self.assertEqual(code, 0, out)

    def test_tenant_info_failure_is_an_error(self) -> None:
        self.fake.project["tenant_info"] = False
        code, out, err = self.run_bot("--mode", "bootstrap")
        self.assertEqual((code, out), (2, ""))
        self.assertIn("cannot read the cloudId", err)

    def test_text_and_summary_reports(self) -> None:
        self.type_("Bug")["states"].remove("In Review")
        summary = self.root / "summary.md"
        code, out, err = self.run_bot("--mode", "bootstrap", env={**self.env, "GITHUB_STEP_SUMMARY": str(summary)})
        self.assertEqual(code, 1)
        self.assertIn("GAP Bug lacks the state(s) In Review", out)
        self.assertIn("Result: 1 gap(s)", out)
        markdown = summary.read_text(encoding="utf-8")
        self.assertIn("### tracker-sync bootstrap", markdown)
        self.assertIn("| States per issue type | Bug lacks the state(s) In Review", markdown)

    def test_token_never_printed(self) -> None:
        summary = self.root / "summary.md"
        env = {**self.env, "GITHUB_STEP_SUMMARY": str(summary)}
        outputs = [self.run_bot("--mode", "bootstrap", env=env), self.run_bot("--mode", "bootstrap", "--json", env=env),
                   self.run_bot("--mode", "bootstrap", env={**env, "JIRA_USER": "x@example.invalid"})]
        self.fake.fail_next = [(503, {})] * tracker_sync.ATTEMPTS
        outputs.append(self.run_bot("--mode", "bootstrap", env=env))
        text = "".join(out + err for _, out, err in outputs) + summary.read_text(encoding="utf-8")
        self.assertNotIn(fake_jira.TOKEN, text)
        self.assertNotIn(fake_jira.TOKEN, repr(tracker_sync.Jira("https://x", "https://y", fake_jira.TOKEN, None, False)))


class DoneResolution(WithFake):
    """Bug #493 (spec 493 FR-001, FR-002): a move to Done can be resolved, checked before the first write."""

    def setUp(self) -> None:
        super().setUp()
        # the shape of AF before the fix: no field on the transition to Done and no post-function
        self.fake.project["resolution_field"] = False
        self.fake.project["done_sets_resolution"] = False
        self.open = {name: self.fake.person_ticket(f"a {name}", [], kind=name, status="To Do")
                     for name in tracker_sync.BOT_TYPES}

    def done_check(self, report: dict) -> dict:
        return next(c for c in report["checks"] if c["id"] == "done")

    def test_no_field_and_no_post_function_is_a_gap_per_type(self) -> None:
        for name in tracker_sync.BOT_TYPES:
            key = self.fake.person_ticket(f"a done {name}", [], kind=name, status="Done")
            self.assertIsNone(self.fake.issues[key]["resolution"])
        code, report = self.bootstrap()
        self.assertEqual(code, 1)
        gaps = self.done_check(report)["gaps"]
        self.assertEqual(len(gaps), len(tracker_sync.BOT_TYPES), gaps)
        for name, gap in zip(tracker_sync.BOT_TYPES, gaps):
            self.assertIn(f"{name}: the transition to Done ({self.open[name]}) takes no resolution", gap)
            self.assertIn("the field Resolution to the transition's screen", gap)
            self.assertIn("a post-function that sets it", gap)
        self.assertEqual(self.gaps(report), gaps)
        self.assertEqual([w["operation"] for w in self.fake.writes()], ["createIssue"], "only the invalid probe")

    def test_no_ticket_in_done_is_a_gap(self) -> None:
        code, report = self.bootstrap()
        self.assertEqual(code, 1)
        self.assertEqual(len(self.done_check(report)["gaps"]), len(tracker_sync.BOT_TYPES))

    def test_the_field_on_the_transition_passes(self) -> None:
        self.fake.project["resolution_field"] = True
        code, report = self.bootstrap()
        self.assertEqual(code, 0, self.gaps(report))
        facts = self.done_check(report)["facts"]
        self.assertIn(f"Story: the transition to Done sets the resolution ({self.open['Story']})", facts)

    def test_a_resolved_ticket_in_done_is_the_evidence_of_a_post_function(self) -> None:
        for name in tracker_sync.BOT_TYPES:
            key = self.fake.person_ticket(f"a done {name}", [], kind=name, status="Done")
            self.fake.issues[key]["resolution"] = "Done"
        code, report = self.bootstrap()
        self.assertEqual(code, 0, self.gaps(report))
        facts = " ".join(self.done_check(report)["facts"])
        self.assertIn("Task: the transition to Done takes no resolution; the workflow sets one", facts)

    def test_the_repository_s_unresolved_done_tickets_are_a_gap(self) -> None:
        self.fake.project["resolution_field"] = True
        keys = [self.fake.person_ticket(f"done {n}", ["af-demo"], kind="Story", status="Done") for n in range(4)]
        self.fake.person_ticket("someone else's", ["af-other"], kind="Story", status="Done")
        resolved = self.fake.person_ticket("resolved", ["af-demo"], kind="Story", status="Done")
        self.fake.issues[resolved]["resolution"] = "Done"
        code, report = self.bootstrap()
        self.assertEqual(code, 1)
        gaps = self.done_check(report)["gaps"]
        self.assertEqual(len(gaps), 1, gaps)
        self.assertIn(f"4 ticket(s) with af-demo are in Done without a resolution (for example {keys[0]})", gaps[0])
        self.assertIn("Resolving tickets in Done", gaps[0])

    def test_the_count_of_unresolved_tickets_is_capped(self) -> None:
        self.fake.project["resolution_field"] = True
        for n in range(4):
            self.fake.person_ticket(f"done {n}", ["af-demo"], kind="Story", status="Done")
        with mock.patch.object(tracker_sync, "UNRESOLVED_MAX", 4):
            gaps = " ".join(self.gaps(self.bootstrap()[1]))
            self.assertIn("4 ticket(s) with af-demo", gaps)
            self.assertNotIn("more than", gaps)
        with mock.patch.object(tracker_sync, "UNRESOLVED_MAX", 3):
            self.assertIn("more than 3 ticket(s) with af-demo", " ".join(self.gaps(self.bootstrap()[1])))

    def test_no_ticket_to_read_is_not_checked(self) -> None:
        self.fake.issues.clear()
        code, report = self.bootstrap()
        self.assertEqual(code, 0, self.gaps(report))
        self.assertEqual(len([n for n in report["not_checked"] if "the transition to Done" in n]),
                         len(tracker_sync.BOT_TYPES), report["not_checked"])
        self.assertIn("Epic: no Epic outside Done to read the transition to Done from", " ".join(report["not_checked"]))

    def test_no_direct_transition_to_done_is_not_checked(self) -> None:
        self.fake.project["workflow"] = {"To Do": ["In Progress"], "In Progress": ["Done"]}
        code, report = self.bootstrap()
        self.assertEqual(code, 0, self.gaps(report))
        self.assertIn(f"Bug: {self.open['Bug']} has no transition to Done", " ".join(report["not_checked"]))

    def test_a_refused_read_names_the_scope(self) -> None:
        self.fake.refuse.add("getTransitions")
        code, report = self.bootstrap()
        self.assertEqual(code, 1)
        self.assertIn("read:jira-work", " ".join(self.done_check(report)["gaps"]))


def jitter(pick):
    """The jitter factor at one end of its range: `min` for the shortest waits, `max` for the longest."""
    return mock.patch.object(tracker_sync.random, "uniform", lambda low, high: pick(low, high))


class Retries(WithFake):
    """Spec 485 FR-001, FR-002: six attempts, doubling waits with jitter, `Retry-After` as given."""

    def test_waits_double_with_jitter(self) -> None:
        for pick, factor in ((min, 0.7), (max, 1.3)):
            with self.subTest(factor=factor):
                self.fresh()
                self.fake.fail_next = [(503, {})] * 5
                with jitter(pick):
                    self.assertEqual(self.bootstrap()[0], 0)
                for slept, base in zip(self.sleeps, (2, 4, 8, 16, 32), strict=True):
                    self.assertAlmostEqual(slept, base * factor)

    def test_a_wait_is_capped(self) -> None:
        with jitter(max):
            self.assertEqual(tracker_sync._delay(None, 6), 60.0)

    def test_an_outage_of_30_s_lets_the_run_finish(self) -> None:
        for pick in (min, max):
            with self.subTest(pick=pick.__name__):
                self.fresh()
                self.fake.fail_next = [(503, {})] * 100

                def sleep(seconds: float) -> None:
                    self.sleeps.append(seconds)
                    if sum(self.sleeps) >= 30:  # the gateway is back
                        self.fake.fail_next.clear()

                with jitter(pick), contextlib.redirect_stdout(io.StringIO()):
                    code = tracker_sync.main(["--mode", "bootstrap", "--root", str(self.root)], self.env,
                                             site_url=self.fake.url, gateway=self.fake.url, sleep=sleep)
                self.assertEqual(code, 0)

    def test_retry_honours_retry_after(self) -> None:
        self.fake.fail_next = [(429, {"Retry-After": "7"}), (503, {})]
        with jitter(max):
            self.assertEqual(self.bootstrap()[0], 0)
        self.assertEqual(self.sleeps, [7.0, 4 * 1.3])

    def test_retry_after_is_capped(self) -> None:
        self.fake.fail_next = [(429, {"Retry-After": "3600"})]
        self.assertEqual(self.bootstrap()[0], 0)
        self.assertEqual(self.sleeps, [60.0])


class Diagnostics(WithFake):
    """Spec 485 FR-003, FR-004: a run that ends on a non-2xx names the cause, never a credential."""

    def failed(self, *answer: object, env: dict | None = None) -> str:
        """The message of a run in which every request gets `answer`."""
        self.fake.fail_next = [answer] * tracker_sync.ATTEMPTS
        code, out, err = self.run_bot("--mode", "bootstrap", env=env)
        self.assertEqual((code, out), (2, ""))
        return err

    def test_the_final_message_names_the_cause(self) -> None:
        body = json.dumps({"errorMessages": ["The gateway is degraded.", "x" * 300]}).encode()
        err = self.failed(503, {"ATL-TraceId": "trace-1", "X-Request-Id": "request-2", "Retry-After": "5"}, body)
        self.assertIn(f"GET /_edge/tenant_info answered 503 {tracker_sync.ATTEMPTS} times; giving up (", err)
        for part in ("ATL-TraceId: trace-1", "X-Request-Id: request-2", "Retry-After: 5",
                     "error: The gateway is degraded."):
            self.assertIn(part, err)
        text = err.split("error: ", 1)[1].rstrip().removesuffix(")")
        self.assertEqual(len(text), 200)
        self.assertEqual(len(self.sleeps), tracker_sync.ATTEMPTS - 1)

    def test_header_names_in_any_case_and_a_message_field(self) -> None:
        err = self.failed(502, {"atl-traceid": "trace-1"}, b'{"message": "Bad\\ngateway"}')
        self.assertIn("(ATL-TraceId: trace-1; error: Bad gateway)", err)

    def test_an_error_page_gives_the_identifiers_only(self) -> None:
        err = self.failed(503, {"ATL-TraceId": "trace-1"}, b"<html>Service Unavailable</html>")
        self.assertTrue(err.rstrip().endswith("giving up (ATL-TraceId: trace-1)"), err)

    def test_nothing_to_quote(self) -> None:
        err = self.failed(503, {}, b"")
        self.assertTrue(err.rstrip().endswith(f"{tracker_sync.ATTEMPTS} times; giving up"), err)

    def test_an_echoed_credential_is_removed(self) -> None:
        user, token = "bot@example.invalid", fake_jira.TOKEN
        basic = base64.b64encode(f"{user}:{token}".encode()).decode()
        with_user = {**self.env, "JIRA_USER": user}
        cases = {
            "Bearer across the cut": (self.env, "x" * 180 + f" got Bearer {token}"),
            "Basic as sent": (with_user, f"got Basic {basic}"),
            "Basic decoded": (with_user, f"got {user}:{token}"),
            "the token of a Basic pair": (with_user, f"got {token}"),
        }
        for name, (env, echoed) in cases.items():
            with self.subTest(name):
                self.fresh()
                # tenant_info carries no credential, so the echo comes from the first authenticated request
                body = json.dumps({"errorMessages": [echoed]}).encode()
                self.fake.fail_next = [(200, {}, json.dumps({"cloudId": fake_jira.CLOUD_ID}).encode())]
                self.fake.fail_next += [(503, {}, body)] * tracker_sync.ATTEMPTS
                code, out, err = self.run_bot("--mode", "bootstrap", env=env)
                self.assertEqual(code, 2)
                self.assertIn("GET /rest/api/3/myself answered 503", err)
                self.assertIn("…", err)  # the echo was quoted, without the credential
                for secret in (token[:8], basic[:8]):
                    self.assertNotIn(secret, out + err)

    def test_a_refusal_that_ends_the_run_names_the_cause(self) -> None:
        self.fake.fail_next = [(403, {"ATL-TraceId": "trace-1"}, b'{"message": "blocked"}')]
        code, _, err = self.run_bot("--mode", "bootstrap")
        self.assertEqual(code, 2)
        self.assertIn("GET /_edge/tenant_info answered 403) (ATL-TraceId: trace-1; error: blocked)", err)
        self.assertEqual(self.sleeps, [])


class CauseInEveryRunEndingMessage(unittest.TestCase):
    """Spec 485 FR-003: each message that ends a run on a non-2xx answer carries the answer's cause."""

    def test_the_cause_is_appended(self) -> None:
        refused = tracker_sync.Response(403, None, {}, " (CAUSE)")
        github = tracker_sync.GitHub("http://github.invalid", "o/r", "t", lambda _: None)
        jira = mock.Mock()
        jira.call.return_value = refused
        register = tracker_sync.Register("o/r")
        search = mock.Mock(jira=jira)
        sites = {
            "GitHub write": lambda: github.write("POST", "issues", {}, (201,)),
            "GitHub comments": lambda: github.comments(1),
            "GitHub label": lambda: github.has_label("intake"),
            "GitHub listing": lambda: github.listing("issues"),
            "register read": lambda: tracker_sync.Register._get(jira, "account", "key"),
            "register write": lambda: register.save(jira, "account"),
            "ticket search": lambda: tracker_sync.Projection._search_jql(search, "project = FIN", ("summary",)),
            "refused token on a ticket": lambda: tracker_sync.Projection._ok(
                tracker_sync.Response(401, None, {}, " (CAUSE)"), (204,), "edit issue on FIN-1"),
        }
        with mock.patch.object(tracker_sync, "_request", return_value=refused):
            for name, site in sites.items():
                with self.subTest(name):
                    with self.assertRaises(tracker_sync.TrackerError) as caught:
                        site()
                    self.assertTrue(str(caught.exception).endswith("(CAUSE)"), str(caught.exception))


class DryRun(WithFake):
    def test_bootstrap_sends_no_write(self) -> None:
        for name in tracker_sync.BOT_TYPES:
            self.fake.person_ticket(f"a {name}", [], kind=name, status="To Do")
        code, report = self.bootstrap("--dry-run")
        self.assertEqual(code, 0)
        self.assertTrue(report["dry_run"])
        self.assertEqual(self.fake.writes(), [])
        self.assertEqual(report["not_checked"], ["write:jira-work (the write probe is skipped in a dry-run)"])
        self.assertEqual(report["planned"], [])
        self.assertTrue(any(r["operation"] == "searchAndReconsileIssuesUsingJqlPost" for r in self.fake.requests))

    def test_client_lists_held_back_writes(self) -> None:
        jira = tracker_sync.Jira(self.fake.url, self.fake.url, fake_jira.TOKEN, None, dry_run=True)
        body = {"fields": {"project": {"key": "FIN"}, "summary": "US-35"}}
        self.assertIsNone(jira.call("create_issue", body=body))
        self.assertEqual(jira.planned, [{"operation": "create_issue", "method": "POST", "path": "/rest/api/3/issue",
                                         "body": body}])
        self.assertEqual(self.fake.writes(), [])
        self.assertEqual(jira.call("myself").status, 200)  # reads still happen


class ReportRendering(unittest.TestCase):
    """AC US2/1: held-back writes reach the report in every form."""

    def test_planned_writes(self) -> None:
        target = tracker_sync.Target("https://example.atlassian.net", "FIN", "af-demo")
        write = {"operation": "create_issue", "method": "POST", "path": "/rest/api/3/issue", "body": {"fields": {}}}
        report = tracker_sync.Report("bootstrap", target, True, planned=[write])
        self.assertEqual(report.as_json()["planned"], [write])
        self.assertIn("Would POST /rest/api/3/issue (create_issue)", report.as_text())
        self.assertIn("Would write: `POST /rest/api/3/issue`", report.as_markdown())

    def test_bootstrap_copies_the_client_s_planned_writes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, fake_jira.FakeJira() as fake:
            target = tracker_sync.Target("https://example.atlassian.net", "FIN", "af-demo")
            jira = tracker_sync.Jira(fake.url, fake.url, fake_jira.TOKEN, None, dry_run=True)
            jira.call("create_issue", body={"fields": {"summary": "x"}})
            report = tracker_sync.bootstrap(jira, target)
            self.assertEqual([w["operation"] for w in report.planned], ["create_issue"])
            self.assertEqual(fake.writes(), [])
            self.assertEqual(fake.violations, [])


class CommandLine(unittest.TestCase):
    """The script as the workflow runs it (no fake needed with the overlay off)."""

    def test_overlay_off_in_a_subprocess(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            write_profile(Path(tmp), "schema: 1\nproduct: demo\n")
            env = {k: v for k, v in os.environ.items() if not k.startswith("JIRA_")}
            for args in (["--mode", "full"], ["--print-tracker"]):
                result = subprocess.run([sys.executable, str(ROOT / "scripts/tracker_sync.py"), *args, "--root", tmp],
                                        capture_output=True, text=True, env=env, check=False)
                self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, "none\n")


if __name__ == "__main__":
    unittest.main()
