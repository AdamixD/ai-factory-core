"""Pins shared by backend stack packages and core (spec 195, plan decisions 5 and 16).

- One PostgreSQL image digest (ADR-0055 rule 2) in every package's managed files, core's
  CI and docs/tech.md.
- The template's copy of `policies/logging/log-entry.schema.json` (GR-LOG-001) equals the policy's.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DIGEST = re.compile(r"postgres:(16\.\d+)@sha256:([0-9a-f]{64})")


def backend_packages() -> list[Path]:
    return [
        p for p in sorted((ROOT / "stacks").iterdir())
        if (p / "stack.yaml").is_file() and re.search(r"(?m)^provides: \[[^\]]*\bapi\b", (p / "stack.yaml").read_text())
    ]


class PostgresPin(unittest.TestCase):
    def test_one_digest_everywhere(self) -> None:
        files = [ROOT / ".github/workflows/ci.yml", ROOT / "docs/tech.md"]
        for package in backend_packages():
            files += sorted((package / "managed").glob("*.y*ml"))
        pins: dict[tuple[str, str], list[str]] = {}
        for path in files:
            for match in DIGEST.finditer(path.read_text(encoding="utf-8")):
                pins.setdefault(match.groups(), []).append(str(path.relative_to(ROOT)))
        self.assertTrue(backend_packages(), "no backend package found")
        self.assertEqual(len(pins), 1, f"PostgreSQL pinned differently: {pins}")
        named = set(next(iter(pins.values())))
        for path in files:
            with self.subTest(path=str(path.relative_to(ROOT))):
                if path.name in {"compose.yaml", "tech.md", "ci.yml"} or path.parent.name == "managed":
                    self.assertIn(str(path.relative_to(ROOT)), named, "the file must carry the pin")


class LogSchemaCopy(unittest.TestCase):
    def test_template_copy_equals_the_policy(self) -> None:
        policy = (ROOT / "policies/logging/log-entry.schema.json").read_bytes()
        for package in backend_packages():
            for copy in (package / "template").rglob("log-entry.schema.json"):
                with self.subTest(copy=str(copy.relative_to(ROOT))):
                    self.assertEqual(copy.read_bytes(), policy, "copy policies/logging/log-entry.schema.json again")



class GoldenSlice(unittest.TestCase):
    """The golden slice's schema.sql is generated from its data model (spec 195, plan decision 8)."""

    def test_schema_sql_is_current(self) -> None:
        import subprocess
        import sys

        for package in backend_packages():
            golden = package / "golden" / "docs"
            if not golden.is_dir():
                continue
            with self.subTest(package=package.name):
                result = subprocess.run(
                    [sys.executable, str(ROOT / "scripts/data_model_ddl.py"), "--check"],
                    cwd=golden.parent, capture_output=True, text=True, check=False,
                )
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
