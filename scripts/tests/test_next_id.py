"""The next free document ID across parallel branches, `scripts/next_id.py` (spec 335 FR-006, SC-003; ADR-0069).

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "next_id.py"
ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}
REGISTER = ("# Requirements register\n\n| ID | Requirement | Status |\n|---|---|---|\n{fr}\n"
            "## Non-functional\n\n| ID | Requirement | Status |\n|---|---|---|\n{nfr}\n")
ROADMAP = "## Now\n\n| ID | Item | FR | After | State | Issue | Notes |\n|---|---|---|---|---|---|---|\n{rows}\n"
CHANGES = "| ID | Date | Change | Requirements | Status |\n|---|---|---|---|---|\n{rows}\n"
# A `gh` stub: `pr list` prints PULLS, `api …contents/<file>?ref=<sha>` prints HEADS[sha][file] or fails.
STUB = """#!{python}
import json, sys
data = json.load(open({data!r}))
args = sys.argv[1:]
open({log!r}, "a").write(" ".join(args) + "\\n")
if data.get("fail"):
    print(data["fail"], file=sys.stderr); sys.exit(1)
if args[:2] == ["pr", "list"]:
    print(json.dumps(data["pulls"])); sys.exit(0)
if args[0] == "api":
    path = args[-1].split("/contents/", 1)[1]
    file, sha = path.split("?ref=")
    text = data["heads"].get(sha, {{}}).get(file)
    if text is None:
        print("HTTP 404", file=sys.stderr); sys.exit(1)
    sys.stdout.write(text); sys.exit(0)
sys.exit(2)
"""


def rows(prefix: str, *numbers: str) -> str:
    return "".join(f"| {prefix}{n} | x | accepted |\n" for n in numbers)


class NextId(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name) / "repo"
        self.root.mkdir()
        self.bin = Path(self._tmp.name) / "bin"
        self.bin.mkdir()
        self.log = Path(self._tmp.name) / "gh.log"
        self.git("init", "-q", "-b", "develop")
        self.write("docs/adr/README.md", "# ADRs\n")
        self.write("docs/adr/ADR-0001-first.md", "x\n")
        self.write("docs/adr/ADR-0068-latest.md", "x\n")
        self.write("docs/requirements/requirements.md", REGISTER.format(fr=rows("FR-", "01", "42"), nfr=rows("NFR-", "11")))
        self.write("docs/requirements/changes.md", CHANGES.format(rows="| CR-009 | 2026-12-08 | x | FR-42 | accepted |\n"))
        self.write("docs/roadmap.md", ROADMAP.format(rows="| E4 | x | – | – | in-progress | #1 | – |\n"
                                                         "| US-15b | x | – | – | done | #2 | – |\n"
                                                         "| US-31 | x | – | – | planned | – | – |\n"
                                                         "| T-33 | x | – | – | done | #3 | – |\n"))
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "seed")
        self.git("update-ref", "refs/remotes/origin/develop", "HEAD")  # as after a fetch
        self.git("switch", "-q", "-c", "feat/9-work")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def git(self, *args: str) -> str:
        return subprocess.run(["git", *args], cwd=self.root, env=ENV, check=True, capture_output=True, text=True).stdout

    def write(self, rel: str, text: str) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def stub(self, pulls: list[dict] | None = None, heads: dict | None = None, fail: str | None = None) -> str:
        data = Path(self._tmp.name) / "gh.json"
        data.write_text(json.dumps({"pulls": pulls or [], "heads": heads or {}, "fail": fail}), encoding="utf-8")
        gh = self.bin / "gh"
        gh.write_text(STUB.format(python=sys.executable, data=str(data), log=str(self.log)), encoding="utf-8")
        gh.chmod(0o755)
        return f"{self.bin}{os.pathsep}{os.environ['PATH']}"

    def run_ids(self, *extra: str, path: str | None = None) -> subprocess.CompletedProcess[str]:
        env = {**ENV, "PATH": path if path is not None else os.environ["PATH"]}
        return subprocess.run([sys.executable, str(SCRIPT), "--json", "--root", str(self.root), *extra],
                              cwd=self.root, env=env, capture_output=True, text=True)

    def ids(self, *extra: str, **kwargs) -> dict:
        result = self.run_ids(*extra, **kwargs)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def nexts(self, state: dict) -> dict[str, str]:
        return {kind: entry["next"] for kind, entry in state["ids"].items()}

    def test_offline_reads_develop_and_the_working_tree(self) -> None:
        state = self.ids("--offline")
        self.assertEqual(self.nexts(state), {"ADR": "ADR-0069", "FR": "FR-43", "NFR": "NFR-12", "CR": "CR-010",
                                             "E": "E5", "US": "US-32", "T": "T-34"})
        self.assertEqual((state["base"], state["pull_requests"], state["unread"]), ("origin/develop", False, "offline"))
        self.assertEqual(state["ids"]["ADR"]["source"], "origin/develop")

    def test_an_open_pull_request_holding_the_next_adr_moves_it_on(self) -> None:
        # SC-003: a second session is offered a different number on its first try
        path = self.stub(pulls=[{"number": 40, "headRefOid": "abc", "files": [
            {"path": "docs/adr/ADR-0069-pending.md"}, {"path": "docs/adr/README.md"}]}])
        state = self.ids(path=path)
        self.assertEqual(state["ids"]["ADR"], {"highest": "ADR-0069", "next": "ADR-0070", "source": "#40"})
        self.assertEqual(state["ids"]["FR"]["next"], "FR-43")
        self.assertTrue(state["pull_requests"])
        self.assertNotIn("api", self.log.read_text(encoding="utf-8"))  # no register changed: none read

    def test_registers_are_read_at_the_head_of_the_pull_requests_that_change_them(self) -> None:
        register = REGISTER.format(fr=rows("FR-", "01", "42", "43"), nfr=rows("NFR-", "11", "12"))
        roadmap = ROADMAP.format(rows="| T-34 | x | – | – | planned | – | – |\n| E5 | x | – | – | planned | – | – |\n")
        path = self.stub(pulls=[
            {"number": 41, "headRefOid": "s41", "files": [{"path": "docs/requirements/requirements.md"}]},
            {"number": 42, "headRefOid": "s42", "files": [{"path": "docs/roadmap.md"}, {"path": "docs/requirements/changes.md"}]}],
            heads={"s41": {"docs/requirements/requirements.md": register},
                   "s42": {"docs/roadmap.md": roadmap, "docs/requirements/changes.md": CHANGES.format(rows="| CR-010 | d | x | – | proposed |")}})
        state = self.ids(path=path)
        self.assertEqual(self.nexts(state), {"ADR": "ADR-0069", "FR": "FR-44", "NFR": "NFR-13", "CR": "CR-011",
                                             "E": "E6", "US": "US-32", "T": "T-35"})
        self.assertEqual((state["ids"]["FR"]["source"], state["ids"]["T"]["source"]), ("#41", "#42"))

    def test_an_unreadable_head_is_named_and_skipped(self) -> None:
        path = self.stub(pulls=[{"number": 43, "headRefOid": "gone", "files": [{"path": "docs/requirements/requirements.md"}]}])
        state = self.ids(path=path)
        self.assertEqual(state["ids"]["FR"]["next"], "FR-43")
        self.assertEqual(state["warnings"], ["#43: docs/requirements/requirements.md at its head could not be read; skipped"])

    def test_the_list_limit_is_named(self) -> None:
        pulls = [{"number": n, "headRefOid": f"s{n}", "files": []} for n in range(1, 201)]
        state = self.ids(path=self.stub(pulls=pulls))
        self.assertEqual(state["warnings"], ["200 open pull requests listed, the limit: later ones were not read"])

    def test_a_non_ascii_adr_name_on_develop_counts(self) -> None:  # spec 352 US1, #203 E-3
        self.git("config", "core.quotepath", "true")
        self.git("switch", "-q", "develop")
        self.write("docs/adr/ADR-0075-zażółć-gęślą.md", "x\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "adr")
        self.git("update-ref", "refs/remotes/origin/develop", "HEAD")
        self.git("switch", "-q", "feat/9-work")
        state = self.ids("--offline")
        self.assertEqual((state["ids"]["ADR"]["next"], state["ids"]["ADR"]["source"]), ("ADR-0076", "origin/develop"))

    def test_a_quoted_adr_name_fails_closed(self) -> None:  # spec 352 US2
        self.git("switch", "-q", "develop")
        self.write('docs/adr/ADR-0075-a"b.md', "x\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "adr")
        self.git("update-ref", "refs/remotes/origin/develop", "HEAD")
        self.git("switch", "-q", "feat/9-work")
        result = self.run_ids("--offline")
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("quoted path", result.stderr)

    def test_the_working_tree_counts_for_the_current_branch(self) -> None:
        self.write("docs/adr/ADR-0070-mine.md", "x\n")
        self.write("docs/requirements/changes.md", CHANGES.format(rows="| CR-009 | d | x | – | accepted |\n| CR-012 | d | x | – | proposed |\n"))
        state = self.ids("--offline")
        self.assertEqual((state["ids"]["ADR"]["next"], state["ids"]["CR"]["next"]), ("ADR-0071", "CR-013"))
        self.assertEqual(state["ids"]["ADR"]["source"], "working tree")

    def test_a_failing_gh_falls_back_to_the_local_result(self) -> None:
        state = self.ids(path=self.stub(fail="authentication required"))
        self.assertFalse(state["pull_requests"])
        self.assertIn("authentication required", state["unread"])
        self.assertEqual(state["ids"]["ADR"]["next"], "ADR-0069")

    def test_without_gh_it_says_open_pull_requests_were_not_read(self) -> None:
        only_git = Path(self._tmp.name) / "only-git"
        only_git.mkdir()
        (only_git / "git").symlink_to(shutil.which("git"))
        result = subprocess.run([sys.executable, str(SCRIPT), "--kind", "FR", "--root", str(self.root)], cwd=self.root,
                                env={**ENV, "PATH": str(only_git)}, capture_output=True, text=True)  # no gh on PATH
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "FR-43  (highest FR-42 on origin/develop)\n")
        self.assertIn("open pull requests not read: gh is not installed", result.stderr)

    def test_without_develop_only_the_working_tree_is_read(self) -> None:
        self.git("update-ref", "-d", "refs/remotes/origin/develop")
        self.git("branch", "-D", "develop")
        result = self.run_ids("--offline")
        self.assertEqual(result.returncode, 0, result.stderr)
        state = json.loads(result.stdout)
        self.assertIsNone(state["base"])
        self.assertEqual(state["ids"]["ADR"]["source"], "working tree")

    def test_outside_a_repository_exits_2(self) -> None:
        outside = Path(self._tmp.name) / "plain"
        outside.mkdir()
        result = subprocess.run([sys.executable, str(SCRIPT), "--root", str(outside), "--offline"],
                                env={**ENV, "GIT_CEILING_DIRECTORIES": self._tmp.name}, capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn("not a git repository", result.stderr)


if __name__ == "__main__":
    unittest.main()
