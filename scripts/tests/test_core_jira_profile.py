"""Core's own profile turns the Jira overlay on for the trial T-50 (spec 430, FR-49, ADR-0078).

Stage 1 of the trial: the profile names the Jira project AF, and nothing in core calls Jira. That
core has no copy of the managed workflow tracker-sync, and that its CI and merge train never call
Jira, is asserted by test_tracker_sync_workflow.py (spec 424); stage 2, after roadmap US-36, adds
the workflow in its own item and changes that assertion there. The generator's reader of the same
profile is pinned in generator/tests/test_core_jira_profile.py.

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import contextlib
import io
import json
import os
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


if __name__ == "__main__":
    unittest.main()
