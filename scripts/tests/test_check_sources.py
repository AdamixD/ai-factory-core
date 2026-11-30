"""CI check `Sources` (spec 033 US3; FR-12, ADR-0023).

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import hashlib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CHECK = Path(__file__).resolve().parents[1] / "ci" / "check_sources.py"
HEADER = """\
# Source materials

| ID | Version | Title | File | Lang | SHA-256 | Status | Supersedes | Received |
|---|---|---|---|---|---|---|---|---|
"""


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class SourcesCase(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.rows: list[str] = []
        self.add("SRC-01", "v1", "formula-sheet", b"version one", "superseded", "–")
        self.add("SRC-01", "v2", "formula-sheet", b"version two", "current", "SRC-01@v1")
        self.add("SRC-02", "v1", "pricing-api", b"{}", "current", "–", ext="json", content=False)
        self.write("docs/requirements/requirements.md", "| FR-01 | Mix | Must | F1 | WHEN … | SRC-01@v2 §2 | proposed |\n")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, rel: str, data: str | bytes) -> Path:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data.encode() if isinstance(data, str) else data)
        return path

    def add(self, sid, version, slug, data, status, supersedes, *, ext="docx", content=True, lang="pl"):
        rel = f"{sid}-{slug}/{version}/original.{ext}"
        self.write(f"docs/sources/{rel}", data)
        if content:
            self.write(f"docs/sources/{sid}-{slug}/{version}/content.md", "# Treść\n")
        self.rows.append(f"| {sid} | {version} | T | {rel} | {lang} | {sha(data)} | {status} | {supersedes} | 2026-11-30 |")

    def run_check(self, *extra: str) -> subprocess.CompletedProcess:
        self.write("docs/sources/README.md", HEADER + "\n".join(self.rows) + "\n")
        return subprocess.run([sys.executable, str(CHECK), str(self.root), *extra], capture_output=True, text=True)

    def assertFails(self, text: str, *extra: str) -> None:
        run = self.run_check(*extra)
        self.assertEqual(run.returncode, 1, run.stdout)
        self.assertIn(text, run.stdout)


class Passes(SourcesCase):
    def test_valid_sources(self) -> None:
        run = self.run_check()
        self.assertEqual(run.returncode, 0, run.stdout)
        self.assertIn("[ok] Sources", run.stdout)

    def test_no_sources_directory(self) -> None:
        empty = tempfile.TemporaryDirectory()
        self.addCleanup(empty.cleanup)
        run = subprocess.run([sys.executable, str(CHECK), empty.name], capture_output=True, text=True)
        self.assertEqual(run.returncode, 0)
        self.assertIn("[ok] Sources: none", run.stdout)

    def test_incoming_is_ignored(self) -> None:
        self.write("docs/sources/incoming/new.pdf", b"x" * 5000)
        self.assertEqual(self.run_check("--max-bytes", "4000").returncode, 0)

    def test_superseded_version_may_be_cited(self) -> None:
        self.write("specs/001-x/spec.md", "Source: SRC-01@v1 §3\n")
        self.assertEqual(self.run_check().returncode, 0)


class Fails(SourcesCase):
    def test_edited_original(self) -> None:
        self.write("docs/sources/SRC-01-formula-sheet/v2/original.docx", b"edited")
        self.assertFails("SHA-256 differs from the register (SRC-01@v2)")

    def test_missing_original(self) -> None:
        (self.root / "docs/sources/SRC-02-pricing-api/v1/original.json").unlink()
        self.assertFails("expected exactly original.json, found none")

    def test_second_original(self) -> None:
        self.write("docs/sources/SRC-02-pricing-api/v1/original.txt", b"x")
        self.assertFails("expected exactly original.json")

    def test_unregistered_file(self) -> None:
        self.write("docs/sources/SRC-02-pricing-api/v1/notes.md", "x")
        self.assertFails("SRC-02-pricing-api/v1/notes.md: not in the register")

    def test_unknown_citation(self) -> None:
        self.write("specs/001-x/spec.md", "See SRC-07@v2.\n")
        self.assertFails("specs/001-x/spec.md:1: cites SRC-07@v2")

    def test_file_over_limit(self) -> None:
        self.assertFails("over the limit of 5", "--max-bytes", "5")

    def test_supersedes_unknown_row(self) -> None:
        self.rows[1] = self.rows[1].replace("SRC-01@v1", "SRC-01@v9")
        self.assertFails("supersedes SRC-01@v9, which is not a row of SRC-01")

    def test_repeated_row(self) -> None:
        self.rows.append(self.rows[2])
        self.assertFails("SRC-02@v1 has 2 rows")

    def test_one_id_two_slugs(self) -> None:
        self.add("SRC-02", "v2", "other-name", b"[]", "current", "SRC-02@v1", ext="json", content=False)
        self.assertFails("SRC-02 uses several directories")

    def test_two_current_rows(self) -> None:
        self.rows[0] = self.rows[0].replace("superseded", "current")
        self.assertFails("SRC-01 has 2 current rows")

    def test_malformed_row(self) -> None:
        self.rows[2] = self.rows[2].replace("| pl |", "| de |").replace("current", "draft")
        run = self.run_check()
        self.assertIn("lang must be one of pl, en, mixed", run.stdout)
        self.assertIn("status must be one of current, superseded, withdrawn", run.stdout)


if __name__ == "__main__":
    unittest.main()
