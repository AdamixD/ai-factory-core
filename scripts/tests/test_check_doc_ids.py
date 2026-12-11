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
sys.path.insert(0, str(CHECK.parent))
import check_doc_ids  # noqa: E402  (cells() and the register rules, #574)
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

    def test_core_suffix_passes(self) -> None:  # spec 388 US2 scenario 1 (formula-maker spec 038, line 76)
        rows = "| ADR-0037 (ai-factory-core) | e2e state helper | why `e2e/state.ts` is not changed |\n"
        self.write("specs/038-example/spec.md", SPEC.format(rows=rows))
        self.assert_ok()

    def test_other_suffix_fails(self) -> None:  # spec 388 US2 scenario 2
        self.write("specs/388-example/spec.md", SPEC.format(rows="| ADR-0099 (draft) | – | x |\n"))
        self.assert_fails("specs", "specs/388-example/spec.md:9 cites ADR-0099 in Sources")


GIT = ("git", "-c", "user.name=Test", "-c", "user.email=test@example.com", "-c", "commit.gpgsign=false",
       "-c", "core.hooksPath=/dev/null")


class BaseCase(LinksBase):
    """Spec 388 US1: with --base, only the specs new or changed against the merge base are judged."""

    def setUp(self) -> None:
        super().setUp()
        self.adrs({"0001": adr()}, HEAD4 + row("0001"))
        self.write("specs/038-merged/spec.md", SPEC.format(rows="| ADR-0037 | e2e state helper | x |\n"))
        self.git("init", "-q", "-b", "develop")
        self.commit("base")
        self.base = self.git("rev-parse", "HEAD").strip()
        self.git("switch", "-q", "-c", "fix/1-x")

    def git(self, *args: str) -> str:
        return subprocess.run([*GIT, *args], cwd=self.root, check=True, capture_output=True, text=True).stdout

    def commit(self, message: str) -> None:
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", message)

    def check(self, *args: str) -> subprocess.CompletedProcess[str]:  # type: ignore[override]
        return subprocess.run([sys.executable, str(CHECK), str(self.root), *args], capture_output=True, text=True)

    def assert_base_ok(self, base: str) -> None:
        result = self.check("--base", base)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def assert_base_fails(self, base: str, *fragments: str) -> None:
        result = self.check("--base", base)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("[FAIL] specs", result.stdout)
        for fragment in fragments:
            self.assertIn(fragment, result.stdout)

    def test_merged_spec_with_unknown_id_passes(self) -> None:  # scenario 1
        self.write("docs/notes.md", "A change outside specs.\n")
        self.commit("head")
        self.assert_base_ok("develop")
        self.assert_base_ok(self.base)

    def test_new_spec_with_unknown_id_fails(self) -> None:  # scenario 2, committed
        self.write("specs/388-new/spec.md", SPEC.format(rows="| ADR-0099 | – | x |\n"))
        self.commit("head")
        self.assert_base_fails("develop", "specs/388-new/spec.md:9 cites ADR-0099 in Sources")
        self.assertNotIn("038-merged", self.check("--base", "develop").stdout)

    def test_untracked_spec_is_judged(self) -> None:  # scenario 2, local
        self.write("specs/388-new/spec.md", SPEC.format(rows="| FR-99 | – | x |\n"))
        self.assert_base_fails("develop", "specs/388-new/spec.md:9 cites FR-99")

    def test_staged_spec_is_judged(self) -> None:  # scenario 2, local
        self.write("specs/388-new/spec.md", SPEC.format(rows="| NFR-42 | – | x |\n"))
        self.git("add", "specs/388-new/spec.md")
        self.assert_base_fails("develop", "specs/388-new/spec.md:9 cites NFR-42")

    def test_uncommitted_edit_of_merged_spec_is_judged(self) -> None:  # scenario 3, local
        self.write("specs/038-merged/spec.md", SPEC.format(rows="| ADR-0037 | e2e state helper | y |\n"))
        self.assert_base_fails("develop", "specs/038-merged/spec.md:9 cites ADR-0037")

    def test_renamed_spec_is_judged_at_its_new_path(self) -> None:  # edge case
        self.git("mv", "specs/038-merged", "specs/039-renamed")
        self.commit("head")
        self.assert_base_fails("develop", "specs/039-renamed/spec.md:9 cites ADR-0037")

    def test_base_head_judges_no_spec(self) -> None:  # FR-005: the release pull request, pushes, a dispatch
        self.write("specs/388-new/spec.md", SPEC.format(rows="| ADR-0099 | – | x |\n"))
        self.commit("head")
        self.assert_base_ok("HEAD")

    def test_changed_merged_spec_is_judged(self) -> None:  # scenario 3
        self.write("specs/038-merged/spec.md", SPEC.format(rows="| ADR-0037 | e2e state helper | y |\n"))
        self.commit("head")
        self.assert_base_fails("develop", "specs/038-merged/spec.md:9 cites ADR-0037")

    def test_new_spec_with_known_ids_passes(self) -> None:
        self.write("specs/388-new/spec.md", SPEC.format(rows="| ADR-0001 | accepted | x |\n"))
        self.commit("head")
        self.assert_base_ok("develop")

    def test_deleted_spec_passes(self) -> None:  # edge case
        (self.root / "specs/038-merged/spec.md").unlink()
        self.commit("head")
        self.assert_base_ok("develop")

    def test_without_empty_or_zero_base_every_spec_is_judged(self) -> None:  # scenario 4
        result = self.check()
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("specs/038-merged/spec.md:9 cites ADR-0037", result.stdout)
        self.assert_base_fails("", "specs/038-merged/spec.md:9 cites ADR-0037")
        self.assert_base_fails("0" * 40, "specs/038-merged/spec.md:9 cites ADR-0037")

    def test_unknown_base_exits_2(self) -> None:  # scenario 5
        result = self.check("--base", "origin/nowhere")
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("merge-base origin/nowhere HEAD failed", result.stderr)

    def test_merge_ref_of_a_pull_request(self) -> None:  # CI: the merge ref against origin/<base>
        self.write("docs/notes.md", "A change outside specs.\n")
        self.commit("head")
        self.git("switch", "-q", "develop")
        self.write("specs/100-other/spec.md", SPEC.format(rows="| ADR-0098 | merged before | x |\n"))
        self.commit("develop moves on")
        self.git("merge", "-q", "--no-ff", "-m", "merge ref", "fix/1-x")
        self.git("update-ref", "refs/remotes/origin/develop", "develop~1")
        self.assert_base_ok("origin/develop")

CODE_SPAN_PIPE = "| FR-10 | Review | Must | F1 | WHEN `Kind: technical – <ci|base merge>: x` THE SYSTEM SHALL y | CR-001 | implemented |\n"
ESCAPED_PIPE = "| FR-10 | Review | Must | F1 | WHEN `Kind: technical – <ci\\|base merge>: x` THE SYSTEM SHALL y | CR-001 | implemented |\n"


class CellsCase(unittest.TestCase):
    """#574: one splitter of the register rows, on unescaped `|` only."""

    def test_unescaped_pipe_in_a_code_span_is_a_boundary(self) -> None:
        self.assertEqual(len(check_doc_ids.cells(CODE_SPAN_PIPE)), 8)

    def test_escaped_pipe_stays_in_its_cell(self) -> None:
        row = check_doc_ids.cells(ESCAPED_PIPE)
        self.assertEqual(len(row), 7)
        self.assertEqual(row[4], "WHEN `Kind: technical – <ci\\|base merge>: x` THE SYSTEM SHALL y")
        self.assertEqual(check_doc_ids.unescape(row[4]), "WHEN `Kind: technical – <ci|base merge>: x` THE SYSTEM SHALL y")
        self.assertEqual(row[-1], "implemented")

    def test_outer_pipes_and_spaces(self) -> None:
        self.assertEqual(check_doc_ids.cells("  | a |  b | |  "), ["a", "b", ""])
        self.assertEqual(check_doc_ids.cells("|a|b|"), ["a", "b"])
        self.assertEqual(check_doc_ids.cells("| a | b"), ["a", "b"])

    def test_register_rows_take_the_status_of_an_escaped_row(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "docs/requirements/requirements.md"
            path.parent.mkdir(parents=True)
            path.write_text(REGISTER.replace("| proposed |\n", "| proposed |\n" + ESCAPED_PIPE, 1), encoding="utf-8")
            self.assertIn((7, "FR-10", "implemented"), check_doc_ids.register_rows(Path(tmp)))


class CellCountCase(DocIdsCase):
    """#574: a register row has as many cells as its table's header (GitHub renders it, every reader reads it)."""

    def register(self, row: str, table: int = 0) -> None:
        """`row` after the last row of the FR table (line 7) or of the NFR table (line 11)."""
        marker = "| proposed |\n" if table == 0 else "| accepted |\n"
        self.write("docs/requirements/requirements.md", REGISTER.replace(marker, marker + row, 1))

    def requirements_fail(self, *fragments: str) -> None:
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("[FAIL] requirements", result.stdout)
        for fragment in fragments:
            self.assertIn(fragment, result.stdout)

    def test_extra_cell_fails(self) -> None:
        self.register(CODE_SPAN_PIPE)
        self.requirements_fail("docs/requirements/requirements.md:7 FR-10 has 8 cells, the header has 7")

    def test_missing_cell_fails(self) -> None:
        self.register("| FR-10 | Review | Must | F1 | CR-001 | implemented |\n")
        self.requirements_fail("docs/requirements/requirements.md:7 FR-10 has 6 cells, the header has 7")

    def test_escaped_pipe_passes(self) -> None:
        self.register(ESCAPED_PIPE)
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("[ok] requirements", result.stdout)

    def test_nfr_table_has_its_own_header(self) -> None:
        self.register("| NFR-02 | Fast | Must | P1 | WHILE … | accepted |\n", table=1)
        self.requirements_fail("docs/requirements/requirements.md:11 NFR-02 has 6 cells, the header has 7")

    def test_change_request_with_an_extra_cell_fails(self) -> None:
        self.write("docs/requirements/changes.md", CHANGES_HEAD + CR_001.replace("Variants instead", "Variants `a|b` instead"))
        self.assert_fails("docs/requirements/changes.md:7 CR-001 has 9 cells, the header has 8")

    def test_change_request_with_an_escaped_pipe_reads_its_requirements(self) -> None:
        self.write("docs/requirements/changes.md", CHANGES_HEAD + CR_001.replace("Variants instead", "Variants `a\\|b` instead")
                   .replace("FR-06 → FR-09", "FR-06 → FR-77"))
        self.assert_fails("CR-001 names FR-77, which is not in docs/requirements/requirements.md")
        self.write("docs/requirements/changes.md", CHANGES_HEAD + CR_001.replace("Variants instead", "Variants `a\\|b` instead"))
        self.assert_ok()


if __name__ == "__main__":
    unittest.main()
