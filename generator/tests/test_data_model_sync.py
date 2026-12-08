"""Product sync regenerates the data model package (core ADR-0068 point 6, FR-42, spec 312)."""

from __future__ import annotations

import shutil
import tempfile
import unittest
from dataclasses import dataclass, field
from pathlib import Path

from factory import data_model
from factory.product import subprocess_shell

CORE = Path(__file__).resolve().parents[2]
FIXTURE = CORE / "scripts/tests/fixtures/data-model/service-order"


@dataclass
class Report:
    changed: list[str] = field(default_factory=list)
    conflicts: list[tuple[str, str]] = field(default_factory=list)


class Regenerate(unittest.TestCase):
    def setUp(self) -> None:
        self.product = Path(tempfile.mkdtemp())
        (self.product / "scripts").mkdir()
        for name in ("data_model.py", "data_model_legacy.py", "data_model_package.py"):
            shutil.copy(CORE / "scripts" / name, self.product / "scripts" / name)
        (self.product / ".factory").mkdir()
        shutil.copy(FIXTURE / "factory.yaml", self.product / ".factory/factory.yaml")
        (self.product / "docs").mkdir()

    def tearDown(self) -> None:
        shutil.rmtree(self.product)

    def test_writes_the_package_and_reports_only_changes(self) -> None:
        shutil.copy(FIXTURE / "data-model.md", self.product / "docs/data-model.md")
        report = Report()
        data_model.regenerate(self.product, subprocess_shell, report)
        self.assertEqual(report.conflicts, [])
        self.assertIn("docs/generated/data-model/model.json", report.changed)
        self.assertEqual(len(report.changed), 12)
        again = Report()
        data_model.regenerate(self.product, subprocess_shell, again)
        self.assertEqual((again.changed, again.conflicts), ([], []))

    def test_a_rejected_model_is_a_conflict(self) -> None:
        text = (FIXTURE / "data-model.md").read_text(encoding="utf-8").replace("| role_code | Code |", "| role_code | enum(a, b) |")
        (self.product / "docs/data-model.md").write_text(text, encoding="utf-8")
        report = Report()
        data_model.regenerate(self.product, subprocess_shell, report)
        self.assertEqual(report.changed, [])
        self.assertEqual(report.conflicts[0][0], "docs/generated/data-model")
        self.assertIn("GR-DATA-008", report.conflicts[0][1])

    def test_nothing_without_a_model(self) -> None:
        report = Report()
        data_model.regenerate(self.product, subprocess_shell, report)
        self.assertEqual((report.changed, report.conflicts), ([], []))


if __name__ == "__main__":
    unittest.main()
