"""CI check `Document IDs` (ADR-0006, ADR-0007; change requests: spec 046 US2, FR-17, ADR-0027).

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CHECK = Path(__file__).resolve().parents[1] / "ci" / "check_doc_ids.py"
REGISTER = """\
# Requirements register

| ID | Requirement | MoSCoW | Phase | Acceptance criterion (EARS) | Source | Status |
|---|---|---|---|---|---|---|
| FR-06 | Linear versions | Should | P3 | WHEN … | SRC-01@v1 §5 | deprecated (→ FR-09) |
| FR-09 | Variants A/B | Should | P3 | WHEN … | CR-001; replaces FR-06 | proposed |

| ID | Requirement | MoSCoW | Phase | Acceptance criterion (EARS) | Source | Status |
|---|---|---|---|---|---|---|
| NFR-01 | Polish UI | Must | P1 | WHILE … | SRC-01@v1 §1 | accepted |
"""
CHANGES_HEAD = """\
# Change requests

Rules: IDs like CR-999 are examples in prose, not rows.

| ID | Change | Type | Requirements | Origin | Impact | Issue | Status |
|---|---|---|---|---|---|---|---|
"""
CR_001 = "| CR-001 | Variants instead of versions | change | FR-06 → FR-09 | product owner 2026-11-28 | roadmap E3 | #7 | accepted |\n"
ADR = "---\nstatus: proposed\n---\n# ADR-0001 Example\n\nA change request such as CR-042 is an example here.\n"
INDEX = "| ADR | Title | Status |\n|---|---|---|\n| [ADR-0001](ADR-0001-example.md) | Example | proposed |\n"


class DocIdsCase(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.write("docs/adr/ADR-0001-example.md", ADR)
        self.write("docs/adr/README.md", INDEX)
        self.write("docs/requirements/requirements.md", REGISTER)
        self.write("docs/requirements/changes.md", CHANGES_HEAD + CR_001)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, rel: str, text: str) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def run_check(self) -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, str(CHECK), str(self.root)], capture_output=True, text=True)

    def assert_ok(self) -> None:
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("[ok] changes", result.stdout)

    def assert_fails(self, *fragments: str) -> None:
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("[FAIL] changes", result.stdout)
        for fragment in fragments:
            self.assertIn(fragment, result.stdout)

    def test_valid_repository_passes(self) -> None:
        self.write("docs/roadmap.md", "| US-07 | Version history | – | – | dropped | – | replaced by variants (CR-001) |\n")
        self.write("docs/ux/acceptance/prototype-v1.md", "## Changes requested\n- CR-001: variants instead of versions (FR-06)\n")
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stdout)
        for name in ("adr", "requirements", "changes"):
            self.assertIn(f"[ok] {name}", result.stdout)

    def test_duplicate_change_request_fails(self) -> None:  # US2 scenario 1
        self.write("docs/requirements/changes.md", CHANGES_HEAD + CR_001 + CR_001.replace("Variants", "Other"))
        self.assert_fails("duplicate change request ID CR-001")

    def test_unknown_citation_in_roadmap_fails(self) -> None:  # US2 scenario 2
        self.write("docs/roadmap.md", "# Roadmap\n\n| US-07 | History | – | – | dropped | – | replaced (CR-007) |\n")
        self.assert_fails("docs/roadmap.md:3 cites CR-007")

    def test_unknown_citation_in_register_fails(self) -> None:  # US2 scenario 2
        self.write("docs/requirements/requirements.md", REGISTER.replace("CR-001; replaces", "CR-003; replaces"))
        self.assert_fails("docs/requirements/requirements.md:6 cites CR-003")

    def test_unknown_citation_in_acceptance_record_fails(self) -> None:  # US2 scenario 2
        self.write("docs/ux/acceptance/prototype-v2.md", "## Changes requested\n- CR-002: water phase first\n")
        self.assert_fails("docs/ux/acceptance/prototype-v2.md:2 cites CR-002")

    def test_unknown_requirement_in_change_request_fails(self) -> None:  # US2 scenario 3
        self.write("docs/requirements/changes.md", CHANGES_HEAD + CR_001.replace("FR-06 → FR-09", "FR-06 → FR-42, NFR-07"))
        self.assert_fails("CR-001 names FR-42", "CR-001 names NFR-07")

    def test_examples_outside_citing_files_pass(self) -> None:  # US2 scenario 4
        self.write("specs/001-example/spec.md", "For example CR-123 and CR-456.\n")
        self.assert_ok()

    def test_no_changes_file_and_no_citation_passes(self) -> None:  # US2 scenario 5
        (self.root / "docs/requirements/changes.md").unlink()
        self.write("docs/requirements/requirements.md", REGISTER.replace("CR-001; replaces", "replaces"))
        self.assert_ok()

    def test_citation_without_changes_file_fails(self) -> None:  # US2 scenario 5
        (self.root / "docs/requirements/changes.md").unlink()
        self.assert_fails("cites CR-001, which is not in docs/requirements/changes.md (file missing)")

    def test_duplicate_requirement_still_fails(self) -> None:
        self.write("docs/requirements/requirements.md", REGISTER + "| FR-09 | Again | Must | P1 | WHEN … | – | proposed |\n")
        result = self.run_check()
        self.assertEqual(result.returncode, 1)
        self.assertIn("duplicate requirement ID FR-09", result.stdout)


if __name__ == "__main__":
    unittest.main()
