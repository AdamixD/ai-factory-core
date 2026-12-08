"""Upstream skill drift of the stack `fastapi` (spec 195; ADR-0052). Offline: no bump, no fetch."""

from __future__ import annotations

import contextlib
import io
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
        self.assertNotRegex(body, r"\b(ADR|FR|NFR)-\d")  # plain bot text (spec 355)

    def test_open_issue_title_is_plain(self) -> None:
        opened: list[tuple[str, str]] = []
        report, open_issue = drift.report, drift.open_issue
        drift.report = lambda base, head: ("body", ["fastapi", "pydantic"])  # type: ignore[assignment]
        drift.open_issue = lambda title, body: opened.append((title, body))  # type: ignore[assignment]
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(drift.main(["--base", "HEAD~1", "--open-issue"]), 0)
        finally:
            drift.report, drift.open_issue = report, open_issue
        self.assertEqual(opened, [("Review af-fastapi after the fastapi and pydantic bump", "body")])


class OpenIssue(unittest.TestCase):
    def run_with(self, results: list[subprocess.CompletedProcess[str]]) -> list[list[str]]:
        calls: list[list[str]] = []
        original = drift.subprocess.run

        def fake(argv: list[str], **_: object) -> subprocess.CompletedProcess[str]:
            calls.append(argv)
            return results.pop(0)

        drift.subprocess.run = fake  # type: ignore[assignment]
        try:
            drift.open_issue("title", "body")
        finally:
            drift.subprocess.run = original
        return calls

    def test_the_issue_is_a_task(self) -> None:
        calls = self.run_with([subprocess.CompletedProcess([], 0, "https://x/1\n", "")])
        self.assertEqual(calls, [["gh", "issue", "create", "--title", "title", "--body", "body", "--type", "Task"]])

    def test_without_the_type_on_the_owner_the_issue_has_none(self) -> None:
        calls = self.run_with([
            subprocess.CompletedProcess([], 1, "", "could not find issue type 'Task'"),
            subprocess.CompletedProcess([], 0, "", ""),
        ])
        self.assertEqual(calls[1], ["gh", "issue", "create", "--title", "title", "--body", "body"])

    def test_another_failure_stops_without_an_untyped_issue(self) -> None:
        with self.assertRaises(SystemExit):
            self.run_with([subprocess.CompletedProcess([], 1, "", "HTTP 401: Bad credentials")])


if __name__ == "__main__":
    unittest.main()
