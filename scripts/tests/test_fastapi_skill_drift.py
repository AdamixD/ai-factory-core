"""Upstream skill drift of the stack `fastapi` (spec 195; ADR-0052). Offline: no bump, no fetch."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import fastapi_skill_drift as drift  # noqa: E402

LOCK = '[[package]]\nname = "fastapi"\nversion = "{fastapi}"\n\n[[package]]\nname = "pydantic"\nversion = "2.14.4"\n'
GIT_ENV = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@x.invalid", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@x.invalid"}


class Drift(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.cwd = Path.cwd()
        os.chdir(self.root)
        self.git("init", "-q")

    def tearDown(self) -> None:
        os.chdir(self.cwd)
        self._tmp.cleanup()

    def git(self, *args: str) -> None:
        subprocess.run(["git", *args], check=True, capture_output=True, env={**os.environ, **GIT_ENV})

    def commit(self, fastapi: str, extra: str = "") -> None:
        path = self.root / drift.LOCK
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(LOCK.format(fastapi=fastapi) + extra, encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "x")

    def test_versions_are_read_from_the_lock(self) -> None:
        self.commit("0.165.2")
        self.assertEqual(drift.locked("HEAD"), {"fastapi": "0.165.2", "pydantic": "2.14.4"})

    def test_no_bump_needs_no_report(self) -> None:
        self.commit("0.165.2")
        self.commit("0.165.2", "\n# another change\n")
        self.assertIsNone(drift.report("HEAD~1", "HEAD"))

    def test_a_bump_fetches_both_tags(self) -> None:
        self.commit("0.165.1")
        self.commit("0.165.2")
        fetched: list[tuple[str, str]] = []
        original = drift.fetch
        drift.fetch = lambda repository, tag, path: fetched.append((repository, tag)) or f"skill {tag}\n"  # type: ignore[assignment]
        try:
            result = drift.report("HEAD~1", "HEAD")
        finally:
            drift.fetch = original
        assert result is not None
        body, bumped = result
        self.assertEqual(bumped, ["fastapi"])
        self.assertEqual(fetched, [("fastapi/fastapi", "0.165.1"), ("fastapi/fastapi", "0.165.2")])
        self.assertIn("-skill 0.165.1", body)


if __name__ == "__main__":
    unittest.main()
