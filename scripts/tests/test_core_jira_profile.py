"""Core's own profile turns the Jira overlay on for the trial T-50 (spec 430, FR-49, ADR-0078).

The profile names the Jira project AF. Stage 1 of the trial (the local bootstrap --dry-run) is
pinned here; stages 2 and 3 run through core's copy of the managed workflow tracker-sync
(spec 480), which `factory sync` generates from `managed-copies:` (spec 507, ADR-0098). That core's
CI and merge train never call Jira is asserted by test_tracker_sync_workflow.py (specs 424, 480).
The generator's reader of the same profile is pinned in generator/tests/test_core_jira_profile.py.

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BOT = ROOT / "scripts/tracker_sync.py"
sys.path.insert(0, str(ROOT / "scripts"))

import fake_jira  # noqa: E402
import tracker_sync  # noqa: E402

TRIAL = {"site": "https://af-site.atlassian.net", "project": "AF", "label": "af-core"}


def run_bot(*args: str) -> subprocess.CompletedProcess[str]:
    env = {k: v for k, v in os.environ.items() if not k.startswith("JIRA_")}  # no token: no call can start
    return subprocess.run([sys.executable, str(BOT), *args, "--root", str(ROOT)],
                          capture_output=True, text=True, env=env, check=False, timeout=60)


class CoreProfile(unittest.TestCase):
    def test_names_the_trial_project(self) -> None:
        text = (ROOT / ".factory/factory.yaml").read_text(encoding="utf-8")
        tracker, values, errors = tracker_sync.profile_errors(text)
        self.assertEqual(errors, [])
        self.assertEqual(tracker, "jira")
        self.assertEqual(values, TRIAL)

    def test_the_bot_reads_jira(self) -> None:
        result = run_bot("--print-tracker")
        self.assertEqual((result.returncode, result.stdout), (0, "jira\n"), result.stderr)

    def test_without_the_token_the_dry_run_stops_before_any_call(self) -> None:
        result = run_bot("--mode", "bootstrap", "--dry-run")
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("JIRA_TOKEN is not set", result.stderr)

    def test_the_dry_run_reads_the_trial_project_and_writes_nothing(self) -> None:
        """The runbook's stage 1 command, against the fake Jira in the shape of AF (AC US3/1)."""
        with fake_jira.FakeJira() as fake:
            fake.project["key"] = "AF"
            for name in tracker_sync.BOT_TYPES:  # a ticket per type for the resolution on Done (Bug #493)
                fake.person_ticket(f"a {name}", [], kind=name, status="To Do")
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = tracker_sync.main(["--mode", "bootstrap", "--dry-run", "--json", "--root", str(ROOT)],
                                         {"JIRA_TOKEN": fake_jira.TOKEN}, site_url=fake.url, gateway=fake.url,
                                         sleep=lambda _: None)
            self.assertEqual(fake.violations, [])
            self.assertEqual(fake.writes(), [])
        self.assertEqual((code, err.getvalue()), (0, ""))
        report = json.loads(out.getvalue())
        self.assertEqual({k: report["target"][k] for k in ("site", "project", "label")}, TRIAL)
        self.assertTrue(report["dry_run"])
        self.assertEqual(report["planned"], [])
        self.assertEqual(report["not_checked"], ["write:jira-work (the write probe is skipped in a dry-run)"])


class CoreTrialRunbook(unittest.TestCase):
    """The runbook's steps around the merge of T-70 (spec 480 FR-005, AC US4/1)."""

    HEADING = "## Core's own trial (T-50)\n"

    @classmethod
    def setUpClass(cls) -> None:
        runbook = (ROOT / "docs/runbooks/jira-overlay.md").read_text(encoding="utf-8")
        cls.section = runbook.split(cls.HEADING, 1)[-1].split("\n## ", 1)[0] if cls.HEADING in runbook else ""
        cls.workflow = (ROOT / ".github/workflows/tracker-sync.yml").read_text(encoding="utf-8")

    def setUp(self) -> None:
        self.assertTrue(self.section, f"docs/runbooks/jira-overlay.md has no section {self.HEADING.strip()!r}")

    def test_each_step_around_the_merge_names_who_takes_it(self) -> None:
        merge = self.section.split("**Stages 2 and 3: the merge of T-70.**", 1)[1]
        steps = re.findall(r"(?ms)^(\d)\. (.*?)(?=^\d\. |^Then )", merge)
        self.assertEqual([number for number, _ in steps], ["1", "2", "3", "4"])
        for number, text in steps:
            self.assertIn("the maintainer", text, f"step {number} names no one")
        self.assertIn("Required reviewers", steps[1][1])

    def test_the_dispatches_use_the_workflows_inputs(self) -> None:
        dispatches = re.findall(r"gh workflow run tracker-sync\.yml .*", self.section)
        self.assertEqual(len(dispatches), 2, dispatches)
        options = re.search(r"options: \[(.*)\]", self.workflow).group(1).split(", ")
        for line in dispatches:
            self.assertIn("--ref develop", line)
            self.assertIn(re.search(r"-f mode=(\w+)", line).group(1), options)
            self.assertRegex(line, r"-f dry-run=(true|false)\b")
        self.assertIn("dry-run:", self.workflow)

    def test_no_token_is_printed_or_written(self) -> None:
        self.assertNotRegex(self.section, r"JIRA_TOKEN=\S|echo \S*\$\{?JIRA_TOKEN|ATATT|Bearer \S")
        self.assertEqual(self.section.count("read -rs JIRA_TOKEN && export JIRA_TOKEN"),
                         self.section.count("unset JIRA_TOKEN"))


if __name__ == "__main__":
    unittest.main()
