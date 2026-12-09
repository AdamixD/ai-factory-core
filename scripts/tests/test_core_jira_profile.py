"""Core's own profile turns the Jira overlay on for the trial T-50 (spec 430, FR-49, ADR-0078).

Stage 1 of the trial: the profile names the Jira project AF, and nothing in core calls Jira. Core
still has no copy of the managed workflow tracker-sync (spec 424); stage 2, after roadmap US-36,
adds it in its own item and changes the assertion below there.

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BOT = ROOT / "scripts/tracker_sync.py"
sys.path.insert(0, str(ROOT / "scripts"))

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

    def test_core_has_no_tracker_sync_workflow_yet(self) -> None:
        names = sorted(p.name for p in (ROOT / ".github/workflows").glob("*.y*ml"))
        self.assertNotIn("tracker-sync.yml", names, "stage 2 of T-50 adds it in its own item (spec 430)")


if __name__ == "__main__":
    unittest.main()
