"""Text rules of the PoC-readiness fixes that no script enforces (spec 096 US1/5, US4/2, US4/3, US5; ADR-0042).

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def text(path: str) -> str:
    matches = sorted(ROOT.glob(path))
    assert len(matches) == 1, f"{path}: {len(matches)} matches"
    return " ".join(matches[0].read_text(encoding="utf-8").split())


class PocReadinessTexts(unittest.TestCase):
    def test_af_pr_takes_review_coverage_from_the_router(self) -> None:  # US1/5, FR-003
        body = text("skills/af-pr/SKILL.md")
        self.assertIn("feature.review", body)
        self.assertIn("covers_head", body)
        self.assertNotIn("A review covers HEAD when its last round's SHA is HEAD", body)

    def test_core_adr_numbers_not_vault_numbers(self) -> None:  # US4/2, FR-008
        # the profile's `ui` went with core ADR-0047 (spec 193); products cite it with the core prefix
        self.assertIn("follows from what they provide (ai-factory-core ADR-0047)", text("stacks/common/template/.factory/factory.yaml"))
        profile = text(".factory/factory.yaml")
        self.assertIn("from HEAD (ADR-0014)", profile)
        self.assertIn("--ui is gone (ADR-0047)", text("generator/factory_init.py"))
        self.assertIn("Document ID checks (ai-factory-core ADR-0007)", text("scripts/ci/check_doc_ids.py"))

    def test_adr_notes_name_the_later_decisions(self) -> None:  # US4/3, FR-009
        adr_0006 = text("docs/adr/ADR-0006-*.md")
        self.assertIn("ADR-0034 (accepted 2026-12-01) replaces", adr_0006)
        self.assertNotIn("ADR-0034 (proposed)", adr_0006)
        self.assertIn("ADR-0018", adr_0006)
        adr_0001 = text("docs/adr/ADR-0001-*.md")
        for later in ("ADR-0002", "ADR-0018", "ADR-0020", "ADR-0037"):
            self.assertIn(later, adr_0001.split("## More Information", 1)[1])
        for refined in ("ADR-0002-*.md", "ADR-0019-*.md", "ADR-0031-*.md"):
            self.assertIn("Refined by ADR-0042", text(f"docs/adr/{refined}"))

    def test_contract_starts_at_p3(self) -> None:  # US5, FR-010
        self.assertIn("contract starts at P3", text("speckit/presets/ai-factory-react/templates/plan-react.md"))
        self.assertIn("first contract comes from `af-derive-model` at P3", text("skills/af-prototype/references/build.md"))
        constitution = text("speckit/presets/ai-factory-base/templates/constitution-template.md")
        self.assertIn("before P3 there is no contract", constitution)
        self.assertRegex(constitution, r"\*\*Version\*\*: 1\.1\.0 ")
        self.assertIn("Version: 1.1.0", constitution)

    def test_bootstrap_exception_is_recorded(self) -> None:  # ADR-0042
        self.assertIn("core ADR-0042", text("policies/git/POLICY.md"))
        runbook = text("stacks/common/template/docs/runbooks/bootstrap.md")
        self.assertRegex(runbook, r'git commit -m "chore: #<n> ')
        self.assertTrue(re.search(r"gh issue create", runbook))

    def test_bootstrap_names_the_visibility(self) -> None:  # ADR-0046
        runbook = text("stacks/common/template/docs/runbooks/bootstrap.md")
        self.assertIn("ADR-0046", runbook)
        self.assertRegex(runbook, r"gh repo create <owner>/<repository> --public")
        self.assertRegex(runbook, r"gh repo create <owner>/<repository> --private")


if __name__ == "__main__":
    unittest.main()
