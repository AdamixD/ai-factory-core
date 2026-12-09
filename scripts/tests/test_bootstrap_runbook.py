"""The product's bootstrap runbook prepares the maintainer for a new repository's delayed
workflows (#394): event-triggered runs may start hours after creation, the dispatched runs cover
develop meanwhile, how to see that they run, and no reuse of a name renamed away the same day.

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUNBOOK = ROOT / "stacks/common/template/docs/runbooks/bootstrap.md"


def step(number: int) -> str:
    """One numbered step of the runbook, whitespace folded."""
    text = RUNBOOK.read_text(encoding="utf-8")
    found = re.search(rf"^{number}\. \*\*.*?(?=^{number + 1}\. \*\*|\Z)", text, re.MULTILINE | re.DOTALL)
    if found is None:
        raise AssertionError(f"{RUNBOOK.relative_to(ROOT)} has no step {number}")
    return " ".join(found[0].split())


class BootstrapRunbook(unittest.TestCase):
    def test_step_7_expects_delayed_event_triggered_workflows(self) -> None:
        text = step(7)
        for event in ("`push`", "`pull_request`", "`pull_request_target`"):
            self.assertIn(event, text)
        self.assertRegex(text, r"hours after the repository (was|is) created")
        self.assertIn("2 h 09 min", text)  # report-service run2, #394
        self.assertIn("8.5 h", text)  # formula-maker

    def test_step_7_says_what_covers_develop_meanwhile_and_how_to_verify(self) -> None:
        text = step(7)
        self.assertIn("`workflow_dispatch`", text)
        self.assertIn("gh run list", text)
        self.assertRegex(text, r"--event (push|pull_request)")
        for cause in ("not the Actions events policy", "the webhooks", "the rulesets", "Actions settings"):
            self.assertIn(cause, text)

    def test_step_7_says_what_to_do_with_a_pull_request_without_checks(self) -> None:
        text = step(7)
        self.assertIn('"no checks" (exit 4)', text)  # scripts/merge-pr.sh, wait_for_checks
        self.assertIn("push to the pull request (or close and reopen it)", text)
        self.assertIn("run the train again", text)

    def test_step_2_advises_against_a_name_renamed_away_the_same_day(self) -> None:
        text = step(2)
        self.assertIn("renamed", text)
        self.assertIn("the same day", text)
        self.assertIn("redirect", text)


if __name__ == "__main__":
    unittest.main()
