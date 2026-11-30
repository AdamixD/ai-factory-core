"""Eval fixture of af-code-review fails loudly on a missing patch anchor (spec 057, review R4-1/R5-4).

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path

FIXTURE = Path(__file__).resolve().parents[2] / "skills" / "af-code-review" / "evals" / "fixture.py"
_spec = importlib.util.spec_from_file_location("af_code_review_fixture", FIXTURE)
fixture = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(fixture)


class Patch(unittest.TestCase):
    def test_replaces_the_single_anchor(self) -> None:
        self.assertEqual(fixture.patch("a X b", "X", "Y", "t"), "a Y b")

    def test_missing_anchor_raises(self) -> None:
        with self.assertRaisesRegex(fixture.FixtureError, "found 0"):
            fixture.patch("a b", "X", "Y", "t")

    def test_ambiguous_anchor_raises(self) -> None:
        with self.assertRaisesRegex(fixture.FixtureError, "found 2"):
            fixture.patch("X X", "X", "Y", "t")

    def test_patch_file_leaves_the_file_unchanged_on_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "f.ts"
            path.write_text("export const a = 1;\n", encoding="utf-8")
            with self.assertRaises(fixture.FixtureError):
                fixture.patch_file(path, "missing", "x")
            self.assertEqual(path.read_text(encoding="utf-8"), "export const a = 1;\n")


if __name__ == "__main__":
    unittest.main()
