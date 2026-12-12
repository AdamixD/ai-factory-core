"""The next free document ID across parallel branches, `scripts/next_id.py` (spec 335 FR-006, SC-003; ADR-0069;
spec 692: local branches, worktrees, remote branches and clashes, ADR-0119).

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
# A `gh` stub: `pr list` prints PULLS, `api …/branches` BRANCHES ("<sha> <name>" lines; fails when None),
# `api …/compare/develop...<sha>` COMPARE[sha] (one path a line), `api …contents/<file>?ref=<sha>`
# HEADS[sha][file]; a missing entry fails.
STUB = """#!{python}
import json, sys
data = json.load(open({data!r}))
args = sys.argv[1:]
open({log!r}, "a").write(" ".join(args) + "\\n")
if data.get("fail"):
    print(data["fail"], file=sys.stderr); sys.exit(1)
if args[:2] == ["pr", "list"]:
    print(json.dumps(data["pulls"])); sys.exit(0)
if args[0] == "api" and any(a.endswith("/branches?per_page=100") for a in args):
    if data["branches"] is None:
        print("HTTP 502", file=sys.stderr); sys.exit(1)
    print("\\n".join(data["branches"])); sys.exit(0)
if args[0] == "api" and "/compare/" in args[1]:
    paths = data["compare"].get(args[1].rsplit("...", 1)[1])
    if paths is None:
        print("HTTP 404", file=sys.stderr); sys.exit(1)
    print("\\n".join(paths)); sys.exit(0)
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

    def stub(self, pulls: list[dict] | None = None, heads: dict | None = None, fail: str | None = None,
             branches: list[str] | None = None, compare: dict | None = None, branches_fail: bool = False) -> str:
        data = Path(self._tmp.name) / "gh.json"
        data.write_text(json.dumps({"pulls": pulls or [], "heads": heads or {}, "fail": fail,
                                    "branches": None if branches_fail else branches or [], "compare": compare or {}}),
                        encoding="utf-8")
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

    def branch(self, name: str, files: dict[str, str], start: str = "develop") -> str:
        """Commit files on a new branch from start; back on feat/9-work. Returns the commit."""
        self.git("switch", "-q", "-c", name, start)
        for rel, text in files.items():
            self.write(rel, text)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", name)
        sha = self.git("rev-parse", "HEAD").strip()
        self.git("switch", "-q", "feat/9-work")
        return sha

    def changes(self, *numbers: str) -> str:
        return CHANGES.format(rows="| CR-009 | d | x | – | accepted |\n" + "".join(
            f"| CR-{n} | d | x | – | proposed |\n" for n in numbers))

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
        self.assertEqual(state["ids"]["ADR"], {"highest": "ADR-0069", "next": "ADR-0070", "source": "#40",
                                               "taken": [{"id": "ADR-0069", "on": ["#40"], "clash": False}]})
        self.assertEqual(state["ids"]["FR"]["next"], "FR-43")
        self.assertTrue(state["pull_requests"])
        self.assertNotIn("contents", self.log.read_text(encoding="utf-8"))  # no register changed: none read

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
        self.assertIn("open pull requests and live remote branches not read: gh is not installed", result.stderr)

    def test_without_develop_only_the_working_tree_is_read(self) -> None:
        self.git("update-ref", "-d", "refs/remotes/origin/develop")
        self.git("branch", "-D", "develop")
        result = self.run_ids("--offline")
        self.assertEqual(result.returncode, 0, result.stderr)
        state = json.loads(result.stdout)
        self.assertIsNone(state["base"])
        self.assertEqual(state["ids"]["ADR"]["source"], "working tree")

    def test_an_unpushed_local_branch_holds_its_ids(self) -> None:
        # the 2026-12-12 case: a sibling session committed ADR-0069 and CR-010 before opening its pull request
        self.branch("feat/10-other", {"docs/adr/ADR-0069-theirs.md": "x\n", "docs/requirements/changes.md": self.changes("010")})
        state = self.ids("--offline")
        self.assertEqual((state["ids"]["ADR"]["next"], state["ids"]["CR"]["next"]), ("ADR-0070", "CR-011"))
        self.assertEqual(state["ids"]["ADR"]["source"], "feat/10-other")
        self.assertEqual(state["ids"]["CR"]["taken"], [{"id": "CR-010", "on": ["feat/10-other"], "clash": False}])
        self.assertEqual(state["ids"]["FR"]["taken"], [])

    def test_another_worktree_counts_with_its_uncommitted_files(self) -> None:
        other = Path(self._tmp.name) / "wt"
        self.git("worktree", "add", "-q", "-b", "feat/11-wt", str(other), "develop")
        (other / "docs/adr/ADR-0071-draft.md").write_text("x\n", encoding="utf-8")
        state = self.ids("--offline")
        self.assertEqual((state["ids"]["ADR"]["next"], state["ids"]["ADR"]["source"]), ("ADR-0072", "feat/11-wt"))

    def test_an_unreadable_worktree_is_named_and_skipped(self) -> None:
        other = Path(self._tmp.name) / "wt"
        self.git("worktree", "add", "-q", "-b", "feat/11-wt", str(other), "develop")
        (other / "docs/roadmap.md").write_bytes(b"| T-90 | \xff |\n")  # not UTF-8
        state = self.ids("--offline")
        self.assertEqual(state["ids"]["T"]["next"], "T-34")
        self.assertEqual(state["warnings"], [f"worktree {other.resolve()}: could not be read; skipped"])

    def test_ended_branches_and_detached_worktrees_are_skipped(self) -> None:
        self.git("remote", "add", "origin", "https://example.invalid/repo.git")
        self.branch("feat/12-gone", {"docs/adr/ADR-0080-merged-long-ago.md": "x\n"})
        self.git("config", "branch.feat/12-gone.remote", "origin")
        self.git("config", "branch.feat/12-gone.merge", "refs/heads/feat/12-gone")  # its remote branch was deleted
        gone_tree = Path(self._tmp.name) / "gone-wt"
        self.git("worktree", "add", "-q", str(gone_tree), "feat/12-gone")  # its worktree is skipped too
        detached = Path(self._tmp.name) / "review"
        self.git("worktree", "add", "-q", "--detach", str(detached), "develop")
        (detached / "docs/adr/ADR-0081-scratch.md").write_text("x\n", encoding="utf-8")
        state = self.ids("--offline")
        self.assertEqual(state["ids"]["ADR"]["next"], "ADR-0069")

    def test_a_branch_merged_into_the_base_is_skipped(self) -> None:
        sha = self.branch("feat/17-merged", {"docs/adr/ADR-0083-merged.md": "x\n"})
        self.git("update-ref", "refs/remotes/origin/develop", sha)  # merged by fast-forward, then dropped on develop
        self.git("switch", "-q", "develop")
        self.git("reset", "-q", "--hard", sha)
        self.git("rm", "-q", "docs/adr/ADR-0083-merged.md")
        self.git("commit", "-q", "-m", "drop")
        self.git("update-ref", "refs/remotes/origin/develop", "HEAD")
        self.git("switch", "-q", "feat/9-work")
        self.git("reset", "-q", "--hard", "develop")
        state = self.ids("--offline")
        # a merged branch's IDs do not count; its diff against the base is empty too, so this pins the outcome,
        # not the `--no-merged` filter itself (which only saves the reads)
        self.assertEqual(state["ids"]["ADR"]["next"], "ADR-0069")

    def test_two_pull_requests_from_one_head_are_one_place(self) -> None:
        sha = self.branch("feat/10-other", {"docs/requirements/changes.md": self.changes("010")})
        pulls = [{"number": n, "headRefName": "feat/10-other", "headRefOid": sha, "isCrossRepository": False,
                  "files": [{"path": "docs/requirements/changes.md"}]} for n in (44, 45)]
        state = self.ids(path=self.stub(pulls=pulls))
        self.assertEqual(state["ids"]["CR"]["taken"], [{"id": "CR-010", "on": ["feat/10-other (#44, #45)"], "clash": False}])

    def test_the_same_id_in_separate_work_is_a_clash(self) -> None:
        self.branch("feat/10-other", {"docs/requirements/changes.md": self.changes("010")})
        self.write("docs/requirements/changes.md", self.changes("010"))
        state = self.ids("--offline")
        self.assertEqual(state["ids"]["CR"]["taken"],
                         [{"id": "CR-010", "on": ["working tree", "feat/10-other"], "clash": True}])
        result = self.run_ids("--offline")
        self.assertIn("warning: CR-010 is taken by separate work on working tree, feat/10-other", result.stderr)
        text = subprocess.run([sys.executable, str(SCRIPT), "--offline", "--kind", "CR", "--root", str(self.root)],
                              env=ENV, capture_output=True, text=True)
        self.assertEqual(text.stdout, "clash: CR-010 is taken by separate work on working tree, feat/10-other: "
                                      "all but one renumber before merging\n"
                                      "CR-011  (highest CR-010 on working tree)\n"
                                      "  CR-010 taken on working tree, feat/10-other\n")

    def test_two_worktrees_on_one_commit_writing_the_same_id_clash(self) -> None:
        # two sessions start from the same develop tip and each write CR-010 before committing
        other = Path(self._tmp.name) / "wt"
        self.git("worktree", "add", "-q", "-b", "feat/11-wt", str(other), "develop")
        (other / "docs/requirements/changes.md").write_text(self.changes("010"), encoding="utf-8")
        self.write("docs/requirements/changes.md", self.changes("010"))
        state = self.ids("--offline")
        self.assertEqual(state["ids"]["CR"]["taken"], [{"id": "CR-010", "on": ["working tree", "feat/11-wt"], "clash": True}])

    def test_a_worktree_on_develop_counts_with_its_files(self) -> None:
        # the main checkout: whoever works there uncommitted still takes the number
        self.git("switch", "-q", "--detach")
        main = Path(self._tmp.name) / "main"
        self.git("worktree", "add", "-q", str(main), "develop")
        (main / "docs/adr/ADR-0069-main.md").write_text("x\n", encoding="utf-8")
        self.git("switch", "-q", "feat/9-work")
        state = self.ids("--offline")
        self.assertEqual((state["ids"]["ADR"]["next"], state["ids"]["ADR"]["source"]), ("ADR-0070", "develop"))

    def test_a_branch_made_from_another_or_on_the_same_commit_is_no_clash(self) -> None:
        sha = self.branch("feat/10-other", {"docs/requirements/changes.md": self.changes("010")})
        self.branch("feat/13-stacked", {"docs/adr/ADR-0069-next.md": "x\n"}, start="feat/10-other")
        self.git("branch", "claude/renamed", sha)
        state = self.ids("--offline")
        self.assertEqual(state["ids"]["CR"]["taken"],
                         [{"id": "CR-010", "on": ["claude/renamed", "feat/10-other", "feat/13-stacked"], "clash": False}])

    def test_live_remote_branches_come_from_github(self) -> None:
        pushed = self.branch("feat/14-pushed", {"docs/adr/ADR-0085-pushed.md": "x\n"})
        self.git("branch", "-D", "feat/14-pushed")  # pushed from another clone, fetched here: only the commit
        develop = self.git("rev-parse", "develop").strip()
        path = self.stub(branches=[f"{develop} develop", f"{pushed} feat/14-pushed", "far feat/15-elsewhere"],
                         compare={"far": ["docs/adr/ADR-0090-far.md", "docs/requirements/changes.md"]},
                         heads={"far": {"docs/requirements/changes.md": self.changes("015")}})
        state = self.ids(path=path)
        self.assertEqual(state["remote_branches"], "github")
        self.assertEqual((state["ids"]["ADR"]["next"], state["ids"]["ADR"]["source"]), ("ADR-0091", "feat/15-elsewhere"))
        self.assertEqual([t["on"] for t in state["ids"]["ADR"]["taken"]], [["feat/14-pushed"], ["feat/15-elsewhere"]])
        self.assertEqual(state["ids"]["CR"]["next"], "CR-016")

    def test_an_unreadable_remote_head_is_named_and_skipped(self) -> None:
        state = self.ids(path=self.stub(branches=["far feat/15-elsewhere"]))  # not in the clone, no compare answer
        self.assertEqual(state["ids"]["ADR"]["next"], "ADR-0069")
        self.assertEqual(state["warnings"], ["feat/15-elsewhere: its changes could not be read on GitHub; skipped"])

    def test_offline_the_fetched_remote_branches_count(self) -> None:
        sha = self.branch("feat/16-fetched", {"docs/adr/ADR-0077-fetched.md": "x\n"})
        self.git("update-ref", "refs/remotes/origin/feat/16-fetched", sha)
        self.git("branch", "-D", "feat/16-fetched")
        state = self.ids("--offline")
        self.assertEqual(state["remote_branches"], "fetched")
        self.assertEqual((state["ids"]["ADR"]["next"], state["ids"]["ADR"]["source"]), ("ADR-0078", "feat/16-fetched"))

    def test_a_failing_branch_list_falls_back_to_the_fetched_branches(self) -> None:
        sha = self.branch("feat/16-fetched", {"docs/adr/ADR-0077-fetched.md": "x\n"})
        self.git("update-ref", "refs/remotes/origin/feat/16-fetched", sha)
        state = self.ids(path=self.stub(branches_fail=True))
        self.assertEqual((state["remote_branches"], state["ids"]["ADR"]["next"]), ("fetched", "ADR-0078"))
        self.assertIn("remote branches could not be listed on GitHub: the fetched ones were read", state["warnings"])

    def test_a_pull_request_head_in_the_clone_is_read_without_the_api(self) -> None:
        sha = self.branch("feat/10-other", {"docs/requirements/changes.md": self.changes("010")})
        path = self.stub(pulls=[{"number": 44, "headRefName": "feat/10-other", "headRefOid": sha, "isCrossRepository": False,
                                 "files": [{"path": "docs/requirements/changes.md"}]}],
                         branches=[f"{sha} feat/10-other"])
        state = self.ids(path=path)
        self.assertEqual(state["ids"]["CR"]["taken"], [{"id": "CR-010", "on": ["feat/10-other (#44)"], "clash": False}])
        self.assertNotIn("contents", self.log.read_text(encoding="utf-8"))

    def test_outside_a_repository_exits_2(self) -> None:
        outside = Path(self._tmp.name) / "plain"
        outside.mkdir()
        result = subprocess.run([sys.executable, str(SCRIPT), "--root", str(outside), "--offline"],
                                env={**ENV, "GIT_CEILING_DIRECTORIES": self._tmp.name}, capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn("not a git repository", result.stderr)


if __name__ == "__main__":
    unittest.main()
