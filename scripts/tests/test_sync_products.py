"""Product list of the core workflow `Product sync` (spec 266 US3, FR-004, FR-005; plan D1; ADR-0021).

Runs scripts/ci/sync_products.py on fixture lists and installation answers.

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts/ci/sync_products.py"
FM = "AdamixD/ai-factory-formula-maker"
RS = "AdamixD/ai-factory-report-service"


def listing(*repositories: str, **extra: object) -> dict:
    return {"schema": 1, "products": [{"repository": r} for r in repositories], **extra}


class SyncProducts(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, name: str, data: object) -> Path:
        path = self.dir / name
        path.write_text(data if isinstance(data, str) else json.dumps(data), encoding="utf-8")
        return path

    def run_script(self, *args: str, data: object = None) -> subprocess.CompletedProcess[str]:
        extra = ["--file", str(self.write("list.json", data))] if data is not None else []
        return subprocess.run([sys.executable, str(SCRIPT), args[0], *extra, *args[1:]],
                              capture_output=True, text=True)

    def assert_problem(self, data: object, *words: str) -> None:
        done = self.run_script("check", data=data)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        for word in words:
            self.assertIn(word, done.stdout + done.stderr)

    # check

    def test_valid_list_passes(self) -> None:
        done = self.run_script("check", data=listing(FM, RS))
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def test_repository_list_passes(self) -> None:
        done = subprocess.run([sys.executable, str(SCRIPT), "check"], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn(FM, [p["repository"] for p in json.loads((ROOT / ".github/sync-products.json").read_text())["products"]])

    def test_duplicate_is_a_problem(self) -> None:
        self.assert_problem(listing(FM, FM.lower()), "duplicate")

    def test_two_owners_are_a_problem(self) -> None:
        self.assert_problem(listing(FM, "someone/ai-factory-other"), "one owner")

    def test_core_itself_is_a_problem(self) -> None:
        self.assert_problem(listing("AdamixD/ai-factory-core"), "ai-factory-core")

    def test_bad_names_are_problems(self) -> None:
        for name in ("AdamixD/formula-maker", "AdamixD/ai-factory-", "ai-factory-x", "AdamixD/ai-factory-X",
                     "-x/ai-factory-a", "AdamixD/ai-factory-a/b", 5):
            with self.subTest(name=name):
                self.assert_problem({"schema": 1, "products": [{"repository": name}]}, "repository")

    def test_unknown_keys_and_schema_are_problems(self) -> None:
        self.assert_problem(listing(FM, extra=1), "unknown key")
        self.assert_problem({"schema": 1, "products": [{"repository": FM, "branch": "main"}]}, "unknown key")
        self.assert_problem({"schema": 2, "products": [{"repository": FM}]}, "schema")
        self.assert_problem({"products": [{"repository": FM}]}, "schema")

    def test_empty_or_malformed_list_is_a_problem(self) -> None:
        self.assert_problem({"schema": 1, "products": []}, "no products")
        self.assert_problem({"schema": 1, "products": "x"}, "products")
        self.assert_problem({"schema": 1, "products": ["x"]}, "products[0]")
        self.assert_problem([], "object")

    def test_unreadable_file_is_exit_2(self) -> None:
        done = self.run_script("check", data="{not json")
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        done = subprocess.run([sys.executable, str(SCRIPT), "check", "--file", str(self.dir / "none.json")],
                              capture_output=True, text=True)
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)

    # matrix

    def outputs(self, done: subprocess.CompletedProcess[str]) -> dict[str, str]:
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        return dict(line.split("=", 1) for line in done.stdout.splitlines())

    def test_matrix_lists_every_product(self) -> None:
        out = self.outputs(self.run_script("matrix", data=listing(FM, RS)))
        self.assertEqual(out["owner"], "AdamixD")
        self.assertEqual(json.loads(out["matrix"]), {"include": [
            {"repository": FM, "name": "ai-factory-formula-maker"},
            {"repository": RS, "name": "ai-factory-report-service"}]})

    def test_matrix_keeps_one_product(self) -> None:
        out = self.outputs(self.run_script("matrix", "--product", RS.lower(), data=listing(FM, RS)))
        self.assertEqual(json.loads(out["matrix"]), {"include": [{"repository": RS, "name": "ai-factory-report-service"}]})

    def test_matrix_empty_product_means_all(self) -> None:
        out = self.outputs(self.run_script("matrix", "--product", "", data=listing(FM, RS)))
        self.assertEqual(len(json.loads(out["matrix"])["include"]), 2)

    def test_matrix_unknown_product_fails(self) -> None:
        done = self.run_script("matrix", "--product", "AdamixD/ai-factory-blade-maker", data=listing(FM))
        self.assertEqual(done.returncode, 1)
        self.assertIn("AdamixD/ai-factory-blade-maker", done.stdout + done.stderr)

    def test_matrix_of_an_invalid_list_fails(self) -> None:
        self.assertEqual(self.run_script("matrix", data=listing(FM, FM)).returncode, 1)

    # preflight

    def preflight(self, installed: object, data: object) -> subprocess.CompletedProcess[str]:
        return self.run_script("preflight", "--installed", str(self.write("installed.json", installed)), data=data)

    @staticmethod
    def page(*names: str) -> dict:
        return {"total_count": len(names), "repositories": [{"full_name": n} for n in names]}

    def test_preflight_ok_with_pages(self) -> None:
        done = self.preflight([self.page(FM), self.page(RS.lower(), "AdamixD/other")], listing(FM, RS))
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def test_preflight_ok_with_one_page_or_names(self) -> None:
        self.assertEqual(self.preflight(self.page(FM), listing(FM)).returncode, 0)
        self.assertEqual(self.preflight([FM], listing(FM)).returncode, 0)

    def test_preflight_names_every_missing_product(self) -> None:
        done = self.preflight([self.page("AdamixD/other")], listing(FM, RS))
        self.assertEqual(done.returncode, 1)
        self.assertIn(FM, done.stdout)
        self.assertIn(RS, done.stdout)
        self.assertIn("not installed", done.stdout)

    def test_preflight_unreadable_installation_is_exit_2(self) -> None:
        self.assertEqual(self.preflight("nope", listing(FM)).returncode, 2)
        self.assertEqual(self.preflight({"x": 1}, listing(FM)).returncode, 2)

    def test_usage(self) -> None:
        done = subprocess.run([sys.executable, str(SCRIPT)], capture_output=True, text=True)
        self.assertEqual(done.returncode, 2)


if __name__ == "__main__":
    unittest.main()
