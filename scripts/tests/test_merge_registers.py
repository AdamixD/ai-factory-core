"""The register merge driver, `scripts/merge_registers.py` (spec 360 FR-001 to FR-005, SC-001, SC-002).

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "merge_registers.py"
ROOT = Path(__file__).resolve().parents[2]

INDEX = """# Architecture Decision Records

Intro.

## Index
| ADR | Title | Status |
|---|---|---|
| [ADR-0001](ADR-0001-a.md) | A | accepted |
| [ADR-0002](ADR-0002-b.md) | B | proposed |
"""

ROADMAP = """# Roadmap

## Now
| ID | Item | State | Notes |
|---|---|---|---|
| E4 | Epic | in-progress | – |
| T-01 | One | in-progress | – |
| T-02 | Two | planned | – |

## Done
| ID | Item | State | Notes |
|---|---|---|---|
| E1 | Old | done | – |
"""


def merge(base: str, ours: str, theirs: str, path: str = "docs/x.md") -> tuple[int, str, str]:
    with tempfile.TemporaryDirectory() as tmp:
        files = []
        for name, text in (("base", base), ("ours", ours), ("theirs", theirs)):
            file = Path(tmp) / name
            file.write_bytes(text.encode("utf-8"))
            files.append(str(file))
        proc = subprocess.run([sys.executable, str(SCRIPT), *files, path], capture_output=True, text=True)
        return proc.returncode, Path(files[1]).read_bytes().decode("utf-8"), proc.stderr


def ids(text: str) -> list[str]:
    out = []
    for line in text.splitlines():
        if line.startswith("| ") and not line.startswith("| ID") and not line.startswith("| ADR |"):
            first = line.split("|")[1].strip()
            out.append(first.split("]")[0].lstrip("[") if first.startswith("[") else first)
    return out


class CleanMerges(unittest.TestCase):
    def test_identical_versions_are_unchanged(self):
        for name in ("docs/requirements/requirements.md", "docs/requirements/changes.md",
                     "docs/adr/README.md", "docs/roadmap.md"):
            text = (ROOT / name).read_text(encoding="utf-8")
            rc, out, err = merge(text, text, text, name)
            self.assertEqual((rc, out), (0, text), f"{name}: {err}")

    def test_changed_row_next_to_appended_row_keeps_one_version(self):  # #349
        ours = INDEX.replace("B | proposed", "B | accepted")
        theirs = INDEX + "| [ADR-0003](ADR-0003-c.md) | C | proposed |\n"
        rc, out, err = merge(INDEX, ours, theirs)
        self.assertEqual(rc, 0, err)
        self.assertEqual(ids(out), ["ADR-0001", "ADR-0002", "ADR-0003"])
        self.assertIn("B | accepted", out)
        self.assertNotIn("B | proposed", out)

    def test_both_sides_append_base_side_first(self):
        ours = INDEX + "| [ADR-0003](ADR-0003-c.md) | C | proposed |\n"
        theirs = INDEX + "| [ADR-0004](ADR-0004-d.md) | D | proposed |\n"
        rc, out, err = merge(INDEX, ours, theirs)
        self.assertEqual(rc, 0, err)
        self.assertEqual(ids(out), ["ADR-0001", "ADR-0002", "ADR-0003", "ADR-0004"])

    def test_identical_addition_is_kept_once(self):
        row = "| [ADR-0003](ADR-0003-c.md) | C | proposed |\n"
        rc, out, _ = merge(INDEX, INDEX + row, INDEX + row)
        self.assertEqual((rc, ids(out).count("ADR-0003")), (0, 1))

    def test_different_cells_of_one_row_merge(self):
        ours = ROADMAP.replace("| T-01 | One | in-progress | – |", "| T-01 | One | done | – |")
        theirs = ROADMAP.replace("| T-01 | One | in-progress | – |", "| T-01 | One | in-progress | merged in #9 |")
        rc, out, err = merge(ROADMAP, ours, theirs)
        self.assertEqual(rc, 0, err)
        self.assertIn("| T-01 | One | done | merged in #9 |", out)

    def test_roadmap_rows_changed_and_appended_on_both_sides(self):  # #357, #358
        ours = ROADMAP.replace("T-01 | One | in-progress", "T-01 | One | done").replace(
            "| T-02 | Two | planned | – |\n", "| T-02 | Two | planned | – |\n| T-03 | Three | planned | – |\n")
        theirs = ROADMAP.replace(
            "| T-02 | Two | planned | – |\n", "| T-02 | Two | in-progress | – |\n| T-04 | Four | planned | – |\n")
        rc, out, err = merge(ROADMAP, ours, theirs)
        self.assertEqual(rc, 0, err)
        self.assertEqual(ids(out), ["E4", "T-01", "T-02", "T-03", "T-04", "E1"])
        self.assertIn("T-01 | One | done", out)
        self.assertIn("T-02 | Two | in-progress", out)

    def test_row_moved_to_another_table_follows_the_mover(self):
        moved = ROADMAP.replace("| T-01 | One | in-progress | – |\n", "").replace(
            "| E1 | Old | done | – |\n", "| E1 | Old | done | – |\n| T-01 | One | done | – |\n")
        ours = ROADMAP.replace("T-02 | Two | planned", "T-02 | Two | ready")
        rc, out, err = merge(ROADMAP, ours, moved)
        self.assertEqual(rc, 0, err)
        self.assertEqual(ids(out), ["E4", "T-02", "E1", "T-01"])

    def test_row_deleted_on_one_side_is_deleted(self):
        theirs = ROADMAP.replace("| T-02 | Two | planned | – |\n", "")
        rc, out, _ = merge(ROADMAP, ROADMAP + "\nMore prose.\n", theirs)
        self.assertEqual(rc, 0)
        self.assertNotIn("T-02", out)
        self.assertIn("More prose.", out)

    def test_inserted_row_keeps_its_place(self):
        theirs = ROADMAP.replace("| T-01 | One", "| T-09 | Nine | planned | – |\n| T-01 | One")
        ours = ROADMAP.replace("| T-02 | Two | planned | – |\n", "| T-02 | Two | planned | – |\n| T-03 | Three | planned | – |\n")
        rc, out, err = merge(ROADMAP, ours, theirs)
        self.assertEqual(rc, 0, err)
        self.assertEqual(ids(out)[:5], ["E4", "T-09", "T-01", "T-02", "T-03"])

    def test_header_change_with_rows_rewritten_on_the_same_side(self):
        ours = INDEX.replace("| ADR | Title | Status |\n|---|---|---|", "| ADR | Title | Status | Refined by |\n|---|---|---|---|")
        ours = ours.replace("| accepted |\n", "| accepted | – |\n").replace("| proposed |\n", "| proposed | – |\n")
        theirs = INDEX.replace("B | proposed", "B | accepted")
        rc, out, err = merge(INDEX, ours, theirs)
        self.assertEqual(rc, 0, err)
        self.assertIn("| [ADR-0002](ADR-0002-b.md) | B | accepted | – |", out)
        self.assertEqual(out.count("| ADR | Title"), 1)

    def test_prose_changes_on_both_sides_merge(self):
        ours = INDEX.replace("Intro.", "Intro, longer.")
        theirs = INDEX + "| [ADR-0003](ADR-0003-c.md) | C | proposed |\n\nFooter.\n"
        rc, out, err = merge(INDEX, ours, theirs)
        self.assertEqual(rc, 0, err)
        self.assertIn("Intro, longer.", out)
        self.assertIn("Footer.", out)

    def test_crlf_line_ends_are_kept(self):
        base = INDEX.replace("\n", "\r\n")
        theirs = (INDEX + "| [ADR-0003](ADR-0003-c.md) | C | proposed |\n").replace("\n", "\r\n")
        rc, out, _ = merge(base, base, theirs)
        self.assertEqual(rc, 0)
        self.assertEqual(out, theirs)

    def test_id_collision_keeps_both_rows_and_warns(self):
        ours = INDEX + "| [ADR-0003](ADR-0003-c.md) | C | proposed |\n"
        theirs = INDEX + "| [ADR-0003](ADR-0003-x.md) | X | proposed |\n"
        rc, out, err = merge(INDEX, ours, theirs)
        self.assertEqual(rc, 0, err)
        self.assertEqual(ids(out), ["ADR-0001", "ADR-0002", "ADR-0003", "ADR-0003"])
        self.assertLess(out.index("ADR-0003-c.md"), out.index("ADR-0003-x.md"))
        self.assertIn("ADR-0003 was added on both sides", err)


REFINED = """# Architecture Decision Records

## Index
| ADR | Title | Status | Refined by |
|---|---|---|---|
| [ADR-0062](ADR-0062-a.md) | A | accepted | ADR-0084, ADR-0097 |
| [ADR-0073](ADR-0073-b.md) | B | accepted | – |
"""

SOURCES = """# Requirements

| ID | Requirement | Source |
|---|---|---|
| FR-01 | One | FR-14 → FR-26 |
| FR-02 | Two | grilling of #200; ADR-0062; CR-031 (US-55, T-90) |
| FR-03 | Three | ADR-0002, ADR-0066 |
| FR-04 | Four | T-9, T-2 |
| FR-05 | Five | [ADR-0001](a.md) |
"""


def cell(text: str, key: str, column: int) -> str:
    for line in text.splitlines():
        parts = line.split("|")
        if line.startswith("|") and key in parts[1]:
            return parts[column]
    raise AssertionError(f"no row {key}")


class IdListUnion(unittest.TestCase):  # spec 693 FR-001, FR-003, ADR-0120
    def test_refined_by_additions_on_both_sides_merge_sorted(self):  # #680 merge 9c946632
        ours = REFINED.replace("ADR-0084, ADR-0097 |", "ADR-0084, ADR-0097, ADR-0117 |")
        theirs = REFINED.replace("ADR-0084, ADR-0097 |", "ADR-0084, ADR-0097, ADR-0116 |")
        rc, out, err = merge(REFINED, ours, theirs, "docs/adr/README.md")
        self.assertEqual(rc, 0, err)
        self.assertEqual(cell(out, "ADR-0062", 4), " ADR-0084, ADR-0097, ADR-0116, ADR-0117 ")
        self.assertNotIn("<<<<<<<", out)

    def test_empty_base_takes_both_additions(self):
        ours = REFINED.replace("| accepted | – |", "| accepted | ADR-0121 |")
        theirs = REFINED.replace("| accepted | – |", "| accepted | ADR-0120 |")
        rc, out, err = merge(REFINED, ours, theirs)
        self.assertEqual(rc, 0, err)
        self.assertEqual(cell(out, "ADR-0073", 4), " ADR-0120, ADR-0121 ")

    def test_an_id_added_on_both_sides_is_kept_once(self):
        ours = REFINED.replace("ADR-0084, ADR-0097 |", "ADR-0084, ADR-0097, ADR-0116, ADR-0118 |")
        theirs = REFINED.replace("ADR-0084, ADR-0097 |", "ADR-0084, ADR-0097, ADR-0116 |").replace("| B | accepted", "| B | rejected")
        rc, out, err = merge(REFINED, ours, theirs)
        self.assertEqual(rc, 0, err)
        self.assertEqual(cell(out, "ADR-0062", 4), " ADR-0084, ADR-0097, ADR-0116, ADR-0118 ")

    def test_a_list_not_in_ascending_order_keeps_ours_then_theirs(self):
        ours = SOURCES.replace("| T-9, T-2 |", "| T-9, T-2, T-4 |")
        theirs = SOURCES.replace("| T-9, T-2 |", "| T-9, T-2, T-1 |")
        rc, out, err = merge(SOURCES, ours, theirs)
        self.assertEqual(rc, 0, err)
        self.assertEqual(cell(out, "FR-04", 3), " T-9, T-2, T-4, T-1 ")

    def test_numbers_sort_by_value(self):
        ours = SOURCES.replace("| ADR-0002, ADR-0066 |", "| ADR-0002, ADR-0066, T-10 |")
        theirs = SOURCES.replace("| ADR-0002, ADR-0066 |", "| ADR-0002, ADR-0066, T-9 |")
        rc, out, err = merge(SOURCES, ours, theirs)
        self.assertEqual(rc, 0, err)
        self.assertEqual(cell(out, "FR-03", 3), " ADR-0002, ADR-0066, T-9, T-10 ")


class IdListConflicts(unittest.TestCase):  # spec 693 FR-002: anything but pure additions stays a conflict
    def assert_conflict(self, base: str, ours: str, theirs: str, key: str, column: str) -> None:
        rc, out, err = merge(base, ours, theirs)
        self.assertEqual(rc, 1, out)
        self.assertIn(f"conflict on {key}", err)
        self.assertIn(f"both sides changed {column}", err)

    def test_a_removal_against_an_addition(self):
        self.assert_conflict(SOURCES, SOURCES.replace("| ADR-0002, ADR-0066 |", "| ADR-0002 |"),
                             SOURCES.replace("| ADR-0002, ADR-0066 |", "| ADR-0002, ADR-0066, ADR-0120 |"), "FR-03", "Source")

    def test_a_reorder_against_an_addition(self):
        self.assert_conflict(SOURCES, SOURCES.replace("| ADR-0002, ADR-0066 |", "| ADR-0066, ADR-0002, ADR-0119 |"),
                             SOURCES.replace("| ADR-0002, ADR-0066 |", "| ADR-0002, ADR-0066, ADR-0120 |"), "FR-03", "Source")

    def test_a_mapping_is_not_a_list(self):
        self.assert_conflict(SOURCES, SOURCES.replace("| FR-14 → FR-26 |", "| FR-14 → FR-26, FR-30 |"),
                             SOURCES.replace("| FR-14 → FR-26 |", "| FR-14 → FR-26, FR-31 |"), "FR-01", "Source")

    def test_a_source_with_prose_is_not_a_list(self):  # the coordinator's case, 2026-12-12
        self.assert_conflict(SOURCES, SOURCES.replace("CR-031 (US-55, T-90) |", "CR-031 (US-55, T-90), ADR-0120 |"),
                             SOURCES.replace("CR-031 (US-55, T-90) |", "CR-031 (US-55, T-90), CR-033 |"), "FR-02", "Source")

    def test_links_are_not_bare_ids(self):
        self.assert_conflict(SOURCES, SOURCES.replace("| [ADR-0001](a.md) |", "| [ADR-0001](a.md), ADR-0120 |"),
                             SOURCES.replace("| [ADR-0001](a.md) |", "| [ADR-0001](a.md), ADR-0121 |"), "FR-05", "Source")

    def test_a_repeated_id_is_not_a_list(self):
        self.assert_conflict(SOURCES, SOURCES.replace("| T-9, T-2 |", "| T-9, T-2, T-2 |"),
                             SOURCES.replace("| T-9, T-2 |", "| T-9, T-2, T-3 |"), "FR-04", "Source")


class Conflicts(unittest.TestCase):
    def test_same_cell_changed_differently_names_the_id(self):
        ours = ROADMAP.replace("T-02 | Two | planned", "T-02 | Two | ready")
        theirs = ROADMAP.replace("T-02 | Two | planned", "T-02 | Two | dropped")
        rc, out, err = merge(ROADMAP, ours, theirs, "docs/roadmap.md")
        self.assertEqual(rc, 1)
        self.assertIn("docs/roadmap.md: conflict on T-02", err)
        self.assertIn("both sides changed State", err)
        self.assertIn("<<<<<<< ours (T-02)\n| T-02 | Two | ready | – |\n=======\n| T-02 | Two | dropped | – |\n>>>>>>> theirs (T-02)", out)
        self.assertIn("| T-01 | One | in-progress | – |", out)

    def test_change_against_deletion(self):
        ours = ROADMAP.replace("T-02 | Two | planned", "T-02 | Two | ready")
        theirs = ROADMAP.replace("| T-02 | Two | planned | – |\n", "")
        rc, out, err = merge(ROADMAP, ours, theirs)
        self.assertEqual(rc, 1)
        self.assertIn("conflict on T-02", err)
        self.assertIn("deleted on one side", err)

    def test_old_layout_row_after_a_header_change_is_a_conflict(self):  # #359
        ours = INDEX.replace("| ADR | Title | Status |\n|---|---|---|", "| ADR | Title | Status | Refined by |\n|---|---|---|---|")
        ours = ours.replace("| accepted |\n", "| accepted | – |\n").replace("| proposed |\n", "| proposed | – |\n")
        theirs = INDEX + "| [ADR-0003](ADR-0003-c.md) | C | proposed |\n"
        rc, out, err = merge(INDEX, ours, theirs)
        self.assertEqual(rc, 1)
        self.assertIn("conflict on ADR-0003", err)
        self.assertIn("3 cells, but the table header has 4", err)
        self.assertEqual(out.count("| ADR | Title"), 1)
        self.assertEqual(ids(out).count("ADR-0001"), 1)

    def test_prose_conflict_is_a_text_conflict(self):
        ours = INDEX.replace("Intro.", "Intro one.")
        theirs = INDEX.replace("Intro.", "Intro two.")
        rc, out, err = merge(INDEX, ours, theirs)
        self.assertEqual(rc, 1)
        self.assertIn("conflicting text outside the tables", err)
        self.assertIn("<<<<<<< ours\nIntro one.\n=======\nIntro two.\n>>>>>>> theirs", out)
        self.assertEqual(ids(out), ["ADR-0001", "ADR-0002"])

    def test_duplicate_id_across_tables_falls_back_to_text(self):
        dup = ROADMAP.replace("| E1 | Old | done | – |", "| T-01 | Old | done | – |")
        rc, out, err = merge(dup, dup.replace("Old", "Older"), dup)
        self.assertEqual(rc, 0, err)
        self.assertIn("merged as text", err)
        self.assertIn("Older", out)


class MoreConflicts(unittest.TestCase):  # R1-5
    LATER = ROADMAP + "\n## Later\n| ID | Item | State | Notes |\n|---|---|---|---|\n| E9 | Later | planned | – |\n"

    def move(self, text: str, to: str) -> str:
        text = text.replace("| T-01 | One | in-progress | – |\n", "")
        anchor = "| E1 | Old | done | – |\n" if to == "Done" else "| E9 | Later | planned | – |\n"
        return text.replace(anchor, anchor + "| T-01 | One | in-progress | – |\n")

    def test_row_moved_to_different_tables_on_both_sides(self):
        rc, out, err = merge(self.LATER, self.move(self.LATER, "Done"), self.move(self.LATER, "Later"))
        self.assertEqual(rc, 1)
        self.assertIn("conflict on T-01", err)
        self.assertIn("moved to different tables", err)

    def test_cell_count_changed_without_appended_columns(self):
        ours = ROADMAP.replace("| T-01 | One | in-progress | – |", "| T-01 | One | extra | in-progress | – |")
        theirs = ROADMAP.replace("| T-01 | One | in-progress | – |", "| T-01 | One | done | – |")
        rc, out, err = merge(ROADMAP, ours, theirs)
        self.assertEqual(rc, 1)
        self.assertIn("conflict on T-01", err)
        self.assertIn("the number of cells changed", err)

    def test_rows_of_a_table_the_text_merge_removed_fall_back_to_text(self):
        ours = ROADMAP.replace("| E1 | Old | done | – |\n", "| E1 | Old | done | – |\n| E2 | New | done | – |\n")
        theirs = ROADMAP[:ROADMAP.index("## Done")]
        rc, out, err = merge(ROADMAP, ours, theirs)
        self.assertIn("merged as text", err)
        self.assertIn("which the merge removed", err)
        self.assertEqual(rc, 1)


class Usage(unittest.TestCase):
    def test_wrong_arguments(self):
        proc = subprocess.run([sys.executable, str(SCRIPT)], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 2)


if __name__ == "__main__":
    unittest.main()
