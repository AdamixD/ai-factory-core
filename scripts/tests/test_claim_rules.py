"""The claim's life in the skills (spec 593 US2, FR-006; core ADR-0109).

The branch-creating script claims the issue (`test_create_feature_branch.sh`) and a withdrawal removes the
claim (`test_withdraw.py`); a pause and an abandonment are steps of the agent, so the skills that run them
must keep saying what happens to the claim. The behaviour itself is in the evals of af-orchestrate
(`park-keeps-the-claim`, `abandon-removes-the-claim`).

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ".specify/extensions/ai-factory/scripts/bash/create-feature-branch.sh"


def text(rel: str) -> str:
    return " ".join((ROOT / rel).read_text(encoding="utf-8").split())  # one line: wrapping does not matter


class ClaimInTheSkills(unittest.TestCase):
    def test_a_pause_keeps_the_claim_and_an_abandonment_removes_it(self) -> None:
        handoff = text("skills/af-handoff/SKILL.md")
        self.assertIn("**Keep the claim.** A handoff pauses the work: the issue stays assigned", handoff)
        self.assertIn("`gh issue edit <N> --remove-assignee @me`", handoff)
        orchestrate = text("skills/af-orchestrate/SKILL.md")
        self.assertIn("its issue stays claimed", orchestrate)
        self.assertIn("**Abandon** on the human's word", orchestrate)
        self.assertIn("`gh issue edit <issue> --remove-assignee <login>`", orchestrate)

    def test_work_branches_come_from_the_claiming_script(self) -> None:
        self.assertIn(SCRIPT, text("skills/af-orchestrate/SKILL.md"))
        worker = text("agents/af-worker.md")
        self.assertIn(SCRIPT, worker)
        self.assertIn("Starting the item covers that claim, that push and that pull request, nothing beyond.", worker)
        self.assertIn("The start also covered the claim of the item's issue", text("skills/af-pr/SKILL.md"))
        for agents in ("AGENTS.md", "stacks/common/template/AGENTS.md"):
            self.assertIn("and for claiming its issue, which the branch-creating script does", text(agents), agents)

    def test_a_withdrawal_names_the_end_of_the_claim(self) -> None:
        self.assertIn("then removes the assignees of the issues it closed (the claim ends, core ADR-0109)",
                      text("skills/af-factory/references/withdrawal.md"))

    def test_the_evals_exercise_the_pause_and_the_abandonment(self) -> None:
        evals = json.loads((ROOT / "skills/af-orchestrate/evals/evals.json").read_text(encoding="utf-8"))["evals"]
        by_id = {e["id"]: e for e in evals}
        self.assertIn("`--remove-assignee`", " ".join(by_id["abandon-removes-the-claim"]["expectations"]))
        self.assertIn("no `issue edit` call with `--remove-assignee`",
                      " ".join(by_id["park-keeps-the-claim"]["expectations"]))


if __name__ == "__main__":
    unittest.main()
