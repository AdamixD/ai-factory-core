"""CI check `Document IDs` (ADR-0007; change requests: spec 046 US2, FR-18, ADR-0028;
ADR links, statuses and Sources IDs: spec 354).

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


def adr(status: str = "accepted", **fields: str) -> str:
    lines = [f"status: {status}"] + [f"{key.replace('_', '-')}: {value}" for key, value in fields.items()]
    return "---\n" + "\n".join(lines) + "\n---\n# ADR\n"


HEAD4 = "| ADR | Title | Status | Refined by |\n|---|---|---|---|\n"


def row(number: str, status: str = "accepted", refined: str | None = "–") -> str:
    cell = "" if refined is None else f" {refined} |"
    return f"| [ADR-{number}](ADR-{number}-x.md) | X | {status} |{cell}\n"


SPEC = """\
# Feature Specification: Example

Body text may cite FR-99 and ADR-9999 as examples.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
{rows}
## Notes

FR-77 is not in the table.
"""


class LinksBase(unittest.TestCase):
    """Fixture helpers of spec 354; holds no tests."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.write("docs/requirements/requirements.md", REGISTER)
        self.write("docs/requirements/changes.md", CHANGES_HEAD + CR_001)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, rel: str, text: str) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def adrs(self, files: dict[str, str], index: str) -> None:
        for number, text in files.items():
            self.write(f"docs/adr/ADR-{number}-x.md", text)
        self.write("docs/adr/README.md", index)

    def check(self) -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, str(CHECK), str(self.root)], capture_output=True, text=True)

    def assert_ok(self) -> None:
        result = self.check()
        self.assertEqual(result.returncode, 0, result.stdout)

    def assert_fails(self, section: str, *fragments: str) -> None:
        result = self.check()
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn(f"[FAIL] {section}", result.stdout)
        for fragment in fragments:
            self.assertIn(fragment, result.stdout)


class AdrLinksCase(LinksBase):
    """Spec 354 US1 and US2: refines, Refined by, supersede symmetry."""

    # US1: refines and the "Refined by" column
    def test_matching_refined_by_passes(self) -> None:
        self.adrs({"0001": adr(), "0002": adr(refines="ADR-0001"), "0003": adr("proposed", refines="ADR-0002, ADR-0001")},
                  HEAD4 + row("0001", refined="ADR-0002, ADR-0003") + row("0002", refined="ADR-0003")
                  + row("0003", "proposed"))
        self.assert_ok()

    def test_hyphen_for_none_passes(self) -> None:
        self.adrs({"0001": adr()}, HEAD4 + row("0001", refined="-"))
        self.assert_ok()

    def test_missing_refiner_fails(self) -> None:
        self.adrs({"0001": adr(), "0002": adr(refines="ADR-0001")}, HEAD4 + row("0001") + row("0002"))
        self.assert_fails("adr", "index 'Refined by' for ADR-0001 is '–', expected 'ADR-0002'")

    def test_wrong_refiner_fails(self) -> None:
        self.adrs({"0001": adr(), "0002": adr()}, HEAD4 + row("0001", refined="ADR-0002") + row("0002"))
        self.assert_fails("adr", "index 'Refined by' for ADR-0001 is 'ADR-0002', expected '–'")

    def test_unsorted_or_unseparated_refiners_fail(self) -> None:
        files = {"0001": adr(), "0002": adr(refines="ADR-0001"), "0003": adr(refines="ADR-0001")}
        for cell in ("ADR-0003, ADR-0002", "ADR-0002 ADR-0003"):
            with self.subTest(cell=cell):
                self.adrs(files, HEAD4 + row("0001", refined=cell) + row("0002") + row("0003"))
                self.assert_fails("adr", f"index 'Refined by' for ADR-0001 is {cell!r}, expected 'ADR-0002, ADR-0003'")

    def test_row_without_cell_in_four_column_index_fails(self) -> None:
        self.adrs({"0001": adr()}, HEAD4 + row("0001", refined=None))
        self.assert_fails("adr", "index 'Refined by' for ADR-0001 is '', expected '–'")

    def test_unknown_refines_fails(self) -> None:
        self.adrs({"0001": adr(refines="ADR-0009")}, HEAD4 + row("0001"))
        self.assert_fails("adr", "ADR-0001: refines names ADR-0009, which does not exist")

    def test_self_refines_fails(self) -> None:
        self.adrs({"0001": adr(refines="ADR-0001")}, HEAD4 + row("0001", refined="ADR-0001"))
        self.assert_fails("adr", "ADR-0001: refines itself")

    def test_bad_refines_value_fails(self) -> None:
        self.adrs({"0001": adr(), "0002": adr(refines="0001")}, HEAD4 + row("0001") + row("0002"))
        self.assert_fails("adr", "ADR-0002: bad value '0001' in refines")

    def test_three_column_index_without_refines_passes(self) -> None:
        self.adrs({"0001": adr(), "0002": adr()}, INDEX.splitlines(True)[0] + "|---|---|---|\n"
                  + row("0001", refined=None) + row("0002", refined=None))
        self.assert_ok()

    def test_three_column_index_with_refines_fails(self) -> None:
        self.adrs({"0001": adr(), "0002": adr(refines="ADR-0001")}, "| ADR | Title | Status |\n|---|---|---|\n"
                  + row("0001", refined=None) + row("0002", refined=None))
        self.assert_fails("adr", "has no 'Refined by' column, but ADR-0002 refine other ADRs")

    # US2: supersede symmetry
    def test_consistent_supersede_passes(self) -> None:
        self.adrs({"0001": adr("superseded", superseded_by="ADR-0002"), "0002": adr(supersedes="ADR-0001")},
                  HEAD4 + row("0001", "superseded") + row("0002"))
        self.assert_ok()

    def test_proposed_supersede_passes(self) -> None:  # US2 scenario 2
        self.adrs({"0001": adr(), "0002": adr("proposed", supersedes="ADR-0001")},
                  HEAD4 + row("0001") + row("0002", "proposed"))
        self.assert_ok()

    def test_superseded_by_without_supersedes_fails(self) -> None:  # US2 scenario 1
        self.adrs({"0001": adr("superseded", superseded_by="ADR-0002"), "0002": adr()},
                  HEAD4 + row("0001", "superseded") + row("0002"))
        self.assert_fails("adr", "ADR-0001 is superseded-by ADR-0002, but ADR-0002 does not name it in supersedes")

    def test_accepted_supersedes_without_superseded_by_fails(self) -> None:  # US2 scenario 2
        self.adrs({"0001": adr(), "0002": adr(supersedes="ADR-0001")}, HEAD4 + row("0001") + row("0002"))
        self.assert_fails("adr", "accepted ADR-0002 supersedes ADR-0001, but ADR-0001 is not 'superseded' "
                                 "with superseded-by ADR-0002")

    def test_superseded_without_superseded_by_fails(self) -> None:  # US2 scenario 3
        self.adrs({"0001": adr("superseded")}, HEAD4 + row("0001", "superseded"))
        self.assert_fails("adr", "ADR-0001 is superseded, but its superseded-by is empty")

    def test_unknown_supersede_target_fails(self) -> None:  # US2 scenario 4
        self.adrs({"0001": adr("proposed", supersedes="ADR-0007")}, HEAD4 + row("0001", "proposed"))
        self.assert_fails("adr", "ADR-0001: supersedes names ADR-0007, which does not exist")


class RegisterAndSourcesCase(LinksBase):
    """Spec 354 US2: requirement statuses, deprecation targets, Sources IDs."""

    def setUp(self) -> None:
        super().setUp()
        self.adrs({"0001": adr()}, HEAD4 + row("0001"))

    def test_unknown_status_fails(self) -> None:  # US2 scenario 5
        self.write("docs/requirements/requirements.md", REGISTER.replace("| accepted |", "| done |"))
        self.assert_fails("requirements", "NFR-01 has status 'done'")

    def test_withdrawn_and_every_known_status_pass(self) -> None:
        extra = "".join(f"| FR-{n} | R | Must | P1 | WHEN … | – | {s} |\n"
                        for n, s in (("10", "implemented"), ("11", "verified"), ("12", "deprecated")))
        self.write("docs/requirements/requirements.md", REGISTER.replace("\n\n| ID", "\n" + extra + "\n| ID", 1))
        self.assert_ok()

    def test_missing_deprecation_target_fails(self) -> None:  # US2 scenario 6
        self.write("docs/requirements/requirements.md", REGISTER.replace("(→ FR-09)", "(→ FR-99)"))
        self.assert_fails("requirements", "FR-06 is deprecated in favour of FR-99, which has no row")

    def test_known_sources_pass(self) -> None:  # US2 scenario 7
        rows = ("| #7 | 2026-12-08 | the item |\n| FR-09, NFR-01 | register | scope |\n"
                "| ADR-0001 | accepted | the format (CR-001) |\n| Spec 091 | R3-1 (FR-003) | spec-local |\n"
                "| core ADR-0044 | accepted | another repository |\n| vault:ADR-0003 | – | the vault |\n")
        self.write("specs/354-example/spec.md", SPEC.format(rows=rows))
        self.write("specs/001-old/spec.md", "# Old spec without Sources\n\nFR-99, ADR-9999.\n")
        self.assert_ok()

    def test_unknown_sources_fail(self) -> None:  # US2 scenario 7
        rows = "| FR-99 | register | x |\n| ADR-0002 | – | y |\n| CR-007 | – | z, NFR-42 |\n"
        self.write("specs/354-example/spec.md", SPEC.format(rows=rows))
        self.assert_fails("specs", "specs/354-example/spec.md:9 cites FR-99 in Sources",
                          "specs/354-example/spec.md:10 cites ADR-0002 in Sources",
                          "specs/354-example/spec.md:11 cites CR-007 in Sources",
                          "specs/354-example/spec.md:11 cites NFR-42 in Sources")
        self.assertNotIn("FR-77", self.check().stdout)


if __name__ == "__main__":
    unittest.main()
