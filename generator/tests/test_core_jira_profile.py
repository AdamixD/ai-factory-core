"""Core's own profile turns the Jira overlay on for the trial T-50 (spec 430, FR-49, ADR-0078).

The generator's reader; the bot's reader is pinned in scripts/tests/test_core_jira_profile.py.
"""

from __future__ import annotations

import unittest
from pathlib import Path

from factory.profile import Jira, load_profile

CORE = Path(__file__).resolve().parents[2]


class CoreProfile(unittest.TestCase):
    def test_names_the_trial_project(self) -> None:
        profile, errors = load_profile(CORE)
        self.assertEqual(errors, [])
        self.assertEqual(profile.tracker, "jira")
        self.assertEqual(profile.jira, Jira(site="https://af-site.atlassian.net", project="AF", label="af-core"))


if __name__ == "__main__":
    unittest.main()
