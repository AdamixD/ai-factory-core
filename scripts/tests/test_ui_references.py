"""Adopted UI review knowledge is pinned and attributed (spec 061 FR-005, US7, ADR-0037).

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import hashlib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REFERENCES = ROOT / "skills/af-code-review/references"
# vercel-labs/web-interface-guidelines 434b7f91364665f2f733b310ec54809bf8f37937, command.md
GUIDELINES_SHA256 = "d246b026f4f29b5823a9cc857f9edf3d2507002e055e32040cadeaf3b38e0234"
IMPECCABLE = "e8bb44356318379e054dc61c46b1340060945d4f"


class UiReferences(unittest.TestCase):
    def test_guidelines_are_the_pinned_upstream_file(self) -> None:
        digest = hashlib.sha256((REFERENCES / "web-interface-guidelines.md").read_bytes()).hexdigest()
        self.assertEqual(digest, GUIDELINES_SHA256, "web-interface-guidelines.md must stay the upstream file unchanged")

    def test_docs_record_the_pins(self) -> None:
        tech = (ROOT / "docs/tech.md").read_text(encoding="utf-8")
        self.assertIn(GUIDELINES_SHA256, tech)
        self.assertIn(IMPECCABLE, tech)

    def test_licences_are_included(self) -> None:
        self.assertIn("MIT License", (REFERENCES / "LICENSE-web-interface-guidelines.txt").read_text(encoding="utf-8"))
        self.assertIn("Copyright (c) 2025 Vercel Labs", (REFERENCES / "LICENSE-web-interface-guidelines.txt").read_text(encoding="utf-8"))
        self.assertIn("Apache License", (REFERENCES / "LICENSE-impeccable.txt").read_text(encoding="utf-8"))

    def test_adapted_patterns_name_their_source_and_changes(self) -> None:
        text = (REFERENCES / "ui-patterns.md").read_text(encoding="utf-8")
        self.assertIn(IMPECCABLE, text)
        self.assertIn("LICENSE-impeccable.txt", text)
        self.assertIn("Modified by ai-factory-core", text)

    def test_checklist_links_its_references(self) -> None:
        text = (REFERENCES / "axis-ui.md").read_text(encoding="utf-8")
        for name in ("ui-patterns.md", "web-interface-guidelines.md", "review (ui)"):
            with self.subTest(name=name):
                self.assertIn(name, text)


if __name__ == "__main__":
    unittest.main()
