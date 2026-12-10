"""Consistency check (spec 373 US3, core ADR-0076): scripts/ci/check_consistency.py.

The rules run on built facts; the command line runs in a throwaway repository with a fake `gh`.

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "ci" / "check_consistency.py"
ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid",
       "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}

spec = importlib.util.spec_from_file_location("check_consistency_under_test", SCRIPT)
consistency = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = consistency  # dataclasses look their module up while the class is built
spec.loader.exec_module(consistency)
Item = consistency.roadmap_rules.Item
Issue = consistency.Issue
Window = consistency.Window


def item(ident: str, state: str, issue: int | None = None, fr: tuple[str, ...] = (), notes: str = "",
         text: str = "") -> Item:
    return Item(1, ident, fr, (), state, notes, issue, "Now", text)


def kinds(report) -> list[tuple[str, str]]:
    return [(d.kind, d.subject) for d in report.drift]


class Rules(unittest.TestCase):
    def test_state_of_2026_12_08_is_reported(self) -> None:
        """The coordinator's check (#373 Context): every class is listed with its fix."""
        items = [item("E3", "done", 183), item("T-36", "in-progress", 360), item("US-27", "planned", 301),
                 item("T-40", "done", 375)]
        issues = {183: Issue(183, True, type="Epic"), 360: Issue(360, False, "completed", "Task"),
                  301: Issue(301, False, "completed", "User Story"), 375: Issue(375, False, "completed", "Task"),
                  295: Issue(295, True, type="Task", title="Authorship allowlist")}
        status = {"ADR-0074": "proposed", "NFR-12": "proposed", "CR-013": "proposed", "FR-42": "implemented"}
        report = consistency.find_drift(items, issues, status, Window(), deletes_branches=False)
        self.assertEqual(kinds(report), [
            ("issue-open", "E3"), ("row-behind", "T-36"), ("row-behind", "US-27"), ("no-row", "#295"),
            ("unparked", "ADR-0074"), ("unparked", "CR-013"), ("unparked", "NFR-12"), ("setting", "repository")])
        self.assertIn("set T-36 done with af-roadmap", report.drift[1].line())
        self.assertIn("accepts or rejects", report.drift[4].fix)

    def test_clean_state_has_no_drift(self) -> None:
        items = [item("E7", "in-progress", 379), item("T-41", "done", 373), item("US-28", "planned", 305)]
        issues = {379: Issue(379, True, type="Epic"), 373: Issue(373, False, "completed", "Task"),
                  305: Issue(305, True, type="User Story")}
        report = consistency.find_drift(items, issues, {"FR-31": "implemented"})
        self.assertEqual(report.drift, [])
        self.assertEqual(report.skipped, [])

    def test_not_planned_issue_suggests_dropped(self) -> None:
        report = consistency.find_drift([item("T-09", "planned", 90)], {90: Issue(90, False, "not_planned", "Task")}, {})
        self.assertIn("set T-09 dropped", report.drift[0].fix)

    def test_proposed_cited_by_an_open_row_is_parked(self) -> None:
        items = [item("US-31", "planned", notes="ADR-0080 picks the service"), item("US-40", "needs-clarification",
                                                                                     fr=("FR-50",)),
                 item("T-01", "done", notes="ADR-0081")]
        status = {"ADR-0080": "proposed", "FR-50": "proposed", "ADR-0081": "proposed", "NFR-5": "proposed"}
        report = consistency.find_drift(items, {}, status)
        self.assertEqual(kinds(report), [("unparked", "ADR-0081"), ("unparked", "NFR-5")])

    def test_fr_id_inside_an_nfr_id_does_not_park(self) -> None:
        report = consistency.find_drift([item("T-02", "planned", notes="NFR-12 later")], {}, {"FR-12": "proposed"})
        self.assertEqual(kinds(report), [("unparked", "FR-12")])

    def test_release_window_tolerates_the_release_task_and_on_minor_the_epic(self) -> None:
        items = [item("E7", "done", 379), item("T-50", "done", 400), item("T-41", "done", 373)]
        issues = {379: Issue(379, True, type="Epic"), 400: Issue(400, True, type="Task"),
                  373: Issue(373, True, type="Task")}
        patch = consistency.find_drift(items, issues, {}, Window("0.3.3", 400, False))
        self.assertEqual(kinds(patch), [("issue-open", "E7"), ("issue-open", "T-41")])
        minor = consistency.find_drift(items, issues, {}, Window("0.4.0", 400, True))
        self.assertEqual(kinds(minor), [("issue-open", "T-41")])
        after = consistency.find_drift(items, issues, {}, Window())
        self.assertEqual(len(after.drift), 3)

    def test_deferred_findings_and_bugs_need_no_row(self) -> None:
        issues = {162: Issue(162, True, type="Task", title="Deferred review findings of #161"),
                  388: Issue(388, True, type="Bug", title="Sources IDs"),
                  391: Issue(391, True, type="Task", title="Record the withdrawal of US-40"),  # core ADR-0082
                  390: Issue(390, True, type="User Story", title="New story")}
        self.assertEqual(kinds(consistency.find_drift([], issues, {})), [("no-row", "#390")])

    def test_without_issue_types_no_row_is_skipped(self) -> None:
        report = consistency.find_drift([], {5: Issue(5, True, title="anything")}, {})
        self.assertEqual(report.drift, [])
        self.assertIn("no issue has a type", report.skipped[0])

    def test_unknown_setting_is_not_drift(self) -> None:
        self.assertEqual(consistency.find_drift([], {}, {}, Window(), None).drift, [])

    def test_a_body_over_the_jira_limit_is_listed(self) -> None:
        """Spec 523 FR-013: the issue of a row and a Bug issue, open or closed, but not an intake issue."""
        items = [item("US-50", "planned", 523), item("T-81", "done", 522)]
        issues = {523: Issue(523, True, type="User Story", body=30001), 522: Issue(522, False, "completed", "Task",
                                                                                   body=40000),
                  7: Issue(7, True, type="Bug", body=30001), 8: Issue(8, True, type="Bug", body=30001, intake=True),
                  9: Issue(9, True, type="Bug", body=30000), 10: Issue(10, True, type="Task", title="Deferred review "
                                                                       "findings of #1", body=50000)}
        report = consistency.find_drift(items, issues, {})
        self.assertEqual(kinds(report), [("long-body", "#7"), ("long-body", "#522"), ("long-body", "#523")])
        self.assertIn("30,001 characters, over the 30,000", report.drift[0].problem)
        self.assertIn("paraphras", report.drift[0].fix)


FAKE_GH = r'''#!PYTHON
import json, os, sys
args = sys.argv[1:]
if os.environ.get("FAKE_GH_FAIL"):
    print("HTTP 503: unavailable", file=sys.stderr); sys.exit(1)
if args[:2] == ["api", "--paginate"]:
    for issue in json.loads(os.environ["FAKE_ISSUES"]):
        print(json.dumps(issue))
elif args[:2] == ["api", "repos/{owner}/{repo}"]:
    print(os.environ.get("FAKE_DELETE", "true"))
else:
    print("fake gh: unexpected " + " ".join(args), file=sys.stderr); sys.exit(1)
'''

ROADMAP = """\
# Roadmap – demo

## Stage
- Current: KM4
- Stages: KM2, KM3, KM3b, KM4, KM5
- Gate: g
- Done when: d

## Now
| ID | Item | FR | After | State | Issue | Notes |
|---|---|---|---|---|---|---|
| E7 | Core v0.4.0 | – | – | in-progress | #379 | – |
| T-41 | Guard | – | – | done | #373 | – |
| T-50 | Release `v0.3.3` | – | – | {release} | #400 | – |

## Next
| ID | Item | FR | After | State | Issue | Notes |
|---|---|---|---|---|---|---|

## Later
| ID | Item | FR | After | State | Issue | Notes |
|---|---|---|---|---|---|---|
"""

CHANGELOG = """\
# Changelog

## [0.3.3] - 2026-12-10

### Fixed

- x

## [0.3.2] - 2026-12-09
"""


class CommandLine(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name) / "repo"
        self.root.mkdir()
        bin_dir = Path(self._tmp.name) / "bin"
        bin_dir.mkdir()
        (bin_dir / "gh").write_text(FAKE_GH.replace("PYTHON", sys.executable, 1))
        (bin_dir / "gh").chmod(0o755)
        self.env = {**ENV, "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}"}
        self.git("init", "-q", "-b", "develop")
        self.write("docs/roadmap.md", ROADMAP.format(release="in-progress"))
        self.issues = [[379, "open", "", "Epic", False, "E7"], [373, "closed", "completed", "Task", False, "T-41"],
                       [400, "open", "", "Task", False, "Release v0.3.3"], [401, "closed", "", "", True, "a PR"]]

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def git(self, *args: str) -> str:
        return subprocess.run(["git", *args], cwd=self.root, env=self.env, check=True, capture_output=True,
                              text=True).stdout

    def write(self, rel: str, text: str) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def run_check(self, *args: str, **env: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(SCRIPT), "--root", str(self.root), *args],
                              env={**self.env, "FAKE_ISSUES": json.dumps(self.issues), **env},
                              capture_output=True, text=True)

    def test_no_drift_exits_0(self) -> None:
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("[ok] Consistency: 0 drift(s)", result.stdout)

    def test_the_body_length_and_the_intake_label_come_from_gh(self) -> None:
        self.issues[0] += [30001, False]
        self.issues.append([7, "open", "", "Bug", False, "Totals", 30001, True])
        result = self.run_check("--json")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertEqual([(d["kind"], d["subject"]) for d in json.loads(result.stdout)["drift"]],
                         [("long-body", "#379")])

    def test_drift_exits_1_and_json_lists_it(self) -> None:
        self.issues[1][1] = "open"
        self.write("docs/adr/ADR-0080-x.md", "---\nstatus: proposed\n---\n# ADR-0080\n")
        result = self.run_check("--json", FAKE_DELETE="false")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual([(d["kind"], d["subject"]) for d in data["drift"]],
                         [("issue-open", "T-41"), ("unparked", "ADR-0080"), ("setting", "repository")])

    def test_github_failure_exits_2(self) -> None:
        result = self.run_check(FAKE_GH_FAIL="1")
        self.assertEqual(result.returncode, 2)
        self.assertIn("the facts could not be read: gh api --paginate failed: HTTP 503", result.stdout)

    def test_prepared_release_is_tolerated_until_its_tag(self) -> None:
        self.write("docs/roadmap.md", ROADMAP.format(release="done"))
        self.write("CHANGELOG.md", CHANGELOG)
        self.git("add", ".")
        self.git("commit", "-q", "-m", "chore(release): #400 v0.3.3")
        self.assertEqual(self.run_check().returncode, 0, self.run_check().stdout)
        self.assertEqual(consistency.release_window(self.root), Window("0.3.3", 400, False))
        self.git("tag", "-a", "-m", "v0.3.3", "v0.3.3")
        result = self.run_check()
        self.assertEqual(result.returncode, 1)
        self.assertIn("issue-open T-50: the row is done but #400 is open", result.stdout)

    def test_git_failure_is_unavailable_not_a_window(self) -> None:
        """A failing git never opens a release window silently (exit 2)."""
        self.write("CHANGELOG.md", CHANGELOG)
        (self.root / ".git" / "HEAD").write_text("ref: refs/heads/broken\n")  # git log HEAD fails
        result = self.run_check()
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("the facts could not be read: git log", result.stdout)

    def test_minor_release_window_covers_the_epic(self) -> None:
        self.write("CHANGELOG.md", CHANGELOG.replace("0.3.3", "0.4.0"))
        self.git("add", ".")
        self.git("commit", "-q", "-m", "chore(release): #400 v0.4.0 (#402)")
        self.assertEqual(consistency.release_window(self.root), Window("0.4.0", 400, True))


if __name__ == "__main__":
    unittest.main()
