"""Template smoke runner (spec 037 US4; ADR-0024)."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from factory.smoke import smoke

from .helpers import RepoCase

SMOKE = Path(__file__).resolve().parents[1] / "stack_smoke.py"


class SmokeCase(RepoCase):
    def setUp(self) -> None:
        super().setUp()
        self.write("stacks/ui/stack.yaml", "schema: 1\ndirectory: web\nprovides: [ui]\nsmoke:\n  - first\n  - second\n  - third\n")
        self._out = tempfile.TemporaryDirectory()
        self.product = Path(self._out.name)
        (self.product / "web").mkdir()

    def tearDown(self) -> None:
        self._out.cleanup()
        super().tearDown()

    def run_smoke(self, failing: str | None = None) -> tuple[list[str], list[tuple[str, Path]]]:
        calls: list[tuple[str, Path]] = []

        def shell(command: str, cwd: Path) -> int:
            calls.append((command, cwd))
            return 3 if command == failing else 0

        return smoke(self.root, "ui", self.product, shell, log=lambda _: None), calls

    def test_runs_in_order_in_the_stack_directory(self) -> None:
        errors, calls = self.run_smoke()
        self.assertEqual(errors, [])
        self.assertEqual([c for c, _ in calls], ["first", "second", "third"])
        self.assertTrue(all(cwd == self.product / "web" for _, cwd in calls))

    def test_stops_at_first_failure(self) -> None:
        errors, calls = self.run_smoke(failing="second")
        self.assertEqual([c for c, _ in calls], ["first", "second"])
        self.assertEqual(errors, ["'second' failed with exit code 3"])

    def test_no_commands(self) -> None:
        self.write("stacks/ui/stack.yaml", "schema: 1\ndirectory: web\n")
        errors, calls = self.run_smoke()
        self.assertEqual(calls, [])
        self.assertTrue(any("no smoke commands" in e for e in errors), errors)

    def test_product_without_stack_directory(self) -> None:
        (self.product / "web").rmdir()
        errors, _ = self.run_smoke()
        self.assertTrue(any("is missing: create the product" in e for e in errors), errors)

    def test_unknown_stack(self) -> None:
        errors = smoke(self.root, "go", self.product, lambda c, p: 0, log=lambda _: None)
        self.assertTrue(any("unknown stack 'go'" in e for e in errors), errors)


class Cli(SmokeCase):
    def test_real_commands_and_exit_codes(self) -> None:
        self.write("stacks/ui/stack.yaml", "schema: 1\ndirectory: web\nsmoke:\n  - touch ran\n  - exit 5\n  - touch never\n")
        run = subprocess.run(
            [sys.executable, str(SMOKE), "--root", str(self.root), "--stack", "ui", str(self.product)], capture_output=True, text=True
        )
        self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
        self.assertTrue((self.product / "web/ran").is_file())
        self.assertFalse((self.product / "web/never").exists())
        self.assertIn("'exit 5' failed with exit code 5", run.stderr)

    def test_usage(self) -> None:
        run = subprocess.run([sys.executable, str(SMOKE)], capture_output=True, text=True)
        self.assertEqual(run.returncode, 64)


if __name__ == "__main__":
    unittest.main()
