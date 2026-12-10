"""Session sources of the execution record: adapters per agent tool and the branch summary (spec 468, ADR-0095).

The fixtures in fixtures/session_sources/ are synthetic: every text is a SENTINEL placeholder, and the Copilot
records follow an ASSUMED format (spec 468 research R2).

Run: python3 -m unittest discover -s scripts/tests -p 'test_session_sources.py'
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

import session_sources as ss  # noqa: E402
from session_sources import repo as repo_module  # noqa: E402
from session_sources.claude_code import ClaudeCode, encode  # noqa: E402
from session_sources.copilot import Copilot  # noqa: E402

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "session_sources"
BRANCH = "feat/9-demo"
NOW = datetime(2026, 12, 4, tzinfo=timezone.utc)
REPO = repo_module.from_map(FIXTURES / "repo.json")
ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid",
       "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}


def usage(i, o, r, w, n):
    return {"input_tokens": i, "output_tokens": o, "cache_read_tokens": r, "cache_write_tokens": w, "requests": n}


NULL = usage(None, None, None, None, None)


def summary(*sources, branch=BRANCH, repo=REPO):
    return ss.measure(list(sources), repo, branch, now=NOW)


def tool(result, name):
    return next(t for t in result["tools"] if t["tool"] == name)


class Model(unittest.TestCase):
    def test_unknown_propagates_through_sums(self):
        self.assertIsNone((ss.Usage(1, 1, 1, 1, 1) + ss.Usage(None, 1, 1, 1, 1)).input_tokens)
        self.assertEqual((ss.Usage(1, 2, 3, 4, 5) + ss.Usage(1, 2, 3, 4, 5)).as_dict(), usage(2, 4, 6, 8, 10))

    def test_worktree_holds_and_branch_of_longest_path(self):
        self.assertTrue(REPO.holds("/work/demo/sub/dir"))
        self.assertFalse(REPO.holds("/work/demo-other"))
        self.assertEqual(REPO.branch_of("/work/demo/.claude/worktrees/w1/x"), BRANCH)
        self.assertEqual(REPO.branch_of("/work/demo/x"), "develop")

    def test_claude_project_directory_name(self):
        self.assertEqual(encode("/work/demo/.claude/worktrees/w1"), "-work-demo--claude-worktrees-w1")


class ClaudeCodeAdapter(unittest.TestCase):
    """US1/1–5 on the synthetic Claude Code records."""

    @classmethod
    def setUpClass(cls):
        cls.result = tool(summary(ClaudeCode(FIXTURES / "claude")), "claude-code")

    def test_tokens_per_model_each_api_message_once(self):  # US1/1
        models = self.result["attributed"]["models"]
        self.assertEqual(models["claude-opus-5-5"]["main"], usage(26, 260, 2000, 0, 3))
        self.assertEqual(models["claude-sonnet-5-5"]["main"], usage(100, 1000, 0, 0, 1))
        self.assertNotIn("<synthetic>", models)
        self.assertEqual(self.result["status"], "measured")
        self.assertEqual(self.result["attributed"]["sessions"], 2)  # not the other clone, not worktree w2

    def test_work_before_the_branch_is_unattributed(self):  # US1/2
        part = self.result["unattributed"]
        self.assertEqual(part["sessions"], 1)
        self.assertEqual(part["totals"]["all"], usage(10, 100, 1000, 50, 1))
        self.assertEqual((part["active_seconds"], part["waiting_seconds"]), (65, 0))

    def test_subagent_tokens_added_and_marked(self):  # US1/3
        totals = self.result["attributed"]["totals"]
        self.assertEqual(totals["subagent"], usage(3, 30, 300, 30, 1))
        self.assertEqual(totals["all"], usage(129, 1290, 2300, 30, 5))
        self.assertEqual(self.result["attributed"]["models"]["claude-haiku-5-5"]["subagent"],
                         usage(3, 30, 300, 30, 1))

    def test_first_invocation_of_each_step(self):  # US1/4
        self.assertEqual(self.result["steps"], {"specify": "2026-12-02T09:00:00Z",
                                                "tasks": "2026-12-02T09:08:00Z",
                                                "plan": "2026-12-02T09:13:00Z"})

    def test_active_waiting_and_away(self):  # US1/5
        part = self.result["attributed"]
        # 55 + 240 + 60 + 60 + 360 s in s1 (the 40-minute pause is away, the subagent adds none) + 120 s in s2
        self.assertEqual(part["active_seconds"], 895)
        self.assertEqual(part["waiting_seconds"], 360)

    def test_untimed_usage_line_makes_tokens_unknown(self):  # R1-3
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "claude"
            shutil.copytree(FIXTURES / "claude", home)
            with (home / "projects" / "-work-demo" / "s2.jsonl").open("a") as handle:
                handle.write(json.dumps({"type": "assistant", "cwd": "/work/demo", "gitBranch": BRANCH,
                                         "message": {"id": "n2", "model": "claude-sonnet-5-5",
                                                     "usage": {"input_tokens": 1, "output_tokens": 1}}}) + "\n")
            result = summary(ClaudeCode(home))
        self.assertEqual(tool(result, "claude-code")["attributed"]["totals"]["all"], NULL)
        self.assertIn({"tool": "claude-code", "field": "attributed.tokens",
                       "reason": "1 API message line(s) without a readable timestamp (1 session(s))"}, result["gaps"])

    def test_unreadable_and_untimed_records_are_gaps(self):  # R2-1, R2-3
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "claude"
            shutil.copytree(FIXTURES / "claude", home)
            projects = home / "projects"
            (projects / "-work-demo" / "s8.jsonl").mkdir()  # cannot be opened
            (projects / "-work-demo" / "s9.jsonl").write_text(json.dumps(
                {"type": "assistant", "cwd": "/work/demo", "gitBranch": BRANCH,
                 "message": {"id": "q1", "model": "claude-opus-5-5", "usage": {"input_tokens": 1}}}) + "\n")
            (projects / "-work-demo" / "s10.jsonl").write_text("{not json\n")
            result = summary(ClaudeCode(home))
        records = [gap for gap in result["gaps"] if gap["field"] == "records"]
        self.assertEqual(len(records), 1)
        self.assertIn("(3 session(s) of the repository not read)", records[0]["reason"])

    def test_events_after_leaving_the_branch_are_not_counted(self):
        self.assertNotIn(7, [m["main"]["input_tokens"] for m in self.result["attributed"]["models"].values()])

    def test_unreadable_line_is_a_gap(self):
        result = summary(ClaudeCode(FIXTURES / "claude"))
        self.assertIn({"tool": "claude-code", "field": "attributed.skipped",
                       "reason": "1 unreadable and 0 untimed record line(s) skipped (1 session(s))"},
                      result["gaps"])


class CopilotAdapter(unittest.TestCase):
    """US2/1–3 on the synthetic Copilot records (assumed format)."""

    @classmethod
    def setUpClass(cls):
        cls.full = summary(Copilot(FIXTURES / "copilot"))
        cls.result = tool(cls.full, "copilot")

    def test_usage_and_requests_by_worktree(self):  # US2/1
        part = self.result["attributed"]
        self.assertEqual(part["sessions"], 2)
        # per-call records win over the shutdown totals; inputTokens hold both caches
        self.assertEqual(part["models"]["gpt-5"]["main"], usage(800, 400, 1000, 200, 2))
        # a session with only shutdown totals
        self.assertEqual(part["models"]["claude-sonnet-5-5"]["main"], usage(400, 90, 400, 100, 3))
        self.assertEqual(part["totals"]["all"], usage(1200, 490, 1400, 300, 5))
        self.assertEqual((part["active_seconds"], part["waiting_seconds"]), (530, 300))

    def test_steps_and_subagents_unknown_with_gaps(self):  # US2/1
        self.assertIsNone(self.result["steps"])
        self.assertEqual(self.result["attributed"]["totals"]["subagent"], NULL)
        fields = {gap["field"] for gap in self.full["gaps"] if gap["tool"] == "copilot"}
        self.assertTrue({"steps", "attributed.subagents"} <= fields)

    def test_no_usage_events_is_null_not_zero(self):  # US2/2
        part = self.result["unattributed"]  # c3: main checkout, no branch recorded, within the branch's life
        self.assertEqual(part["sessions"], 1)
        self.assertEqual(part["totals"]["all"], NULL)
        fields = {gap["field"] for gap in self.full["gaps"]}
        self.assertTrue({"unattributed.tokens", "unattributed.requests"} <= fields)

    def test_no_store_is_unavailable(self):  # US2/3
        with tempfile.TemporaryDirectory() as empty:
            result = tool(summary(Copilot(Path(empty))), "copilot")
        self.assertEqual(result["status"], "unavailable")
        self.assertEqual(result["attributed"], {"sessions": 0, "models": None, "totals": None,
                                                "active_seconds": None, "waiting_seconds": None})

    def test_recorded_branch_wins_and_foreign_directories_are_ignored(self):
        # c5 records feat/10-other, c4 is outside the repository
        other = tool(summary(Copilot(FIXTURES / "copilot"), branch="feat/10-other"), "copilot")
        self.assertEqual(other["attributed"]["sessions"], 1)
        self.assertEqual(other["attributed"]["models"]["gpt-5"]["main"]["requests"], 1)

    def test_missing_cache_counts_are_null_not_zero(self):  # R1-1
        full = summary(Copilot(FIXTURES / "copilot"), branch="feat/10-other")
        other = tool(full, "copilot")["attributed"]  # c5's usage records hold no cache counts
        self.assertEqual(other["models"]["gpt-5"]["main"], usage(None, None, None, None, 1))
        self.assertIn("attributed.tokens", {gap["field"] for gap in full["gaps"]})

    def test_untimed_events_and_unreadable_files_are_gaps(self):  # R1-3, R1-5
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "copilot"
            shutil.copytree(FIXTURES / "copilot", home)
            untimed = home / "session-state" / "c6"
            untimed.mkdir()
            (untimed / "workspace.yaml").write_text("cwd: /work/demo/.claude/worktrees/w1\n")
            (untimed / "events.jsonl").write_text(
                '{"type": "user.message", "data": {}}\n{"type": "session.usage_record", "data": '
                '{"model": "gpt-5", "inputTokens": 1, "outputTokens": 1}}\n')
            broken = home / "session-state" / "c7"
            (broken / "events.jsonl").mkdir(parents=True)  # a directory: the record cannot be opened
            (broken / "workspace.yaml").write_text("cwd: /work/demo\n")
            partly = home / "session-state" / "c1" / "events.jsonl"
            with partly.open("a") as handle:
                handle.write('{"type": "session.usage_record", "data": {"model": "gpt-5", "inputTokens": 5}}\n')
            result = summary(Copilot(home))
        records = [gap for gap in result["gaps"] if gap["field"] == "records"]
        self.assertEqual(len(records), 1)
        self.assertIn("2 session(s) of the repository not read", records[0]["reason"])
        part = tool(result, "copilot")["attributed"]
        self.assertEqual(part["totals"]["all"], NULL)  # c1 has a usage record without a time
        self.assertIn("attributed.tokens", {gap["field"] for gap in result["gaps"]})

    def test_only_unattributed_sessions_is_none(self):  # R1-2
        full = summary(Copilot(FIXTURES / "copilot"), branch="feat/77-none")
        result = tool(full, "copilot")
        self.assertEqual(result["status"], "none")
        self.assertEqual(result["attributed"], {"sessions": 0, "models": None, "totals": None,
                                                "active_seconds": None, "waiting_seconds": None})
        self.assertEqual(result["unattributed"]["sessions"], 1)  # c3 only (R1-4: c1, c2 are in w1)
        self.assertIn("sessions", {gap["field"] for gap in full["gaps"] if gap["tool"] == "copilot"})

    def test_session_in_a_worktree_of_another_branch_is_not_unattributed(self):  # R1-4
        other = tool(summary(Copilot(FIXTURES / "copilot"), branch="feat/10-other"), "copilot")
        self.assertEqual(other["unattributed"]["sessions"], 1)  # c3 in the main worktree, not c1 or c2


class Attribution(unittest.TestCase):
    def test_no_session_for_the_branch(self):
        result = tool(summary(ClaudeCode(FIXTURES / "claude"), branch="feat/77-none"), "claude-code")
        self.assertEqual(result["status"], "none")
        self.assertIsNone(result["attributed"]["models"])

    def test_session_without_branch_outside_the_branch_life_is_ignored(self):
        late = ss.Repo(REPO.root, REPO.worktrees, fork_time=NOW)
        result = tool(summary(Copilot(FIXTURES / "copilot"), repo=late), "copilot")
        self.assertEqual(result["unattributed"]["sessions"], 0)

    def test_unknown_fork_point_names_a_gap(self):
        loose = ss.Repo(REPO.root, REPO.worktrees, fork_time=None)
        result = summary(Copilot(FIXTURES / "copilot"), repo=loose)
        self.assertIn("unattributed", {gap["field"] for gap in result["gaps"]})


class ThirdAdapter(unittest.TestCase):
    """US3/1, SC-003: a new tool needs only an adapter."""

    class Fake:
        tool = "fake"

        def __init__(self, home=None):
            pass

        def available(self):
            return True

        def sessions(self, repo):
            t0 = datetime(2026, 12, 2, 9, tzinfo=timezone.utc)
            return [ss.Session("fake", "f1", "/work/demo", [
                ss.Event(t0, "human", branch=BRANCH),
                ss.Event(t0 + timedelta(minutes=2), "agent", branch=BRANCH, model="m",
                         usage=ss.Usage(1, 2, 3, 4, 1), step="implement"),
            ])]

    def test_registered_adapter_is_measured(self):
        ss.register("fake", self.Fake)
        try:
            self.assertIn("fake", ss.adapters())
            result = tool(summary(ss.adapters()["fake"](None)), "fake")
        finally:
            ss.unregister("fake")
        self.assertEqual(result["attributed"]["totals"]["all"], usage(1, 2, 3, 4, 1))
        self.assertEqual(result["attributed"]["active_seconds"], 120)
        self.assertEqual(result["steps"], {"implement": "2026-12-02T09:02:00Z"})


class Command(unittest.TestCase):
    """FR-007 and SC-004: the command on the fixtures prints JSON and no text of a session."""

    def run_command(self, *args):
        return subprocess.run([sys.executable, str(SCRIPTS / "session_sources"), *args],
                              capture_output=True, text=True, check=False)

    def test_prints_the_summary_and_no_content(self):
        done = self.run_command("--branch", BRANCH, "--repo-map", str(FIXTURES / "repo.json"),
                                "--claude-home", str(FIXTURES / "claude"),
                                "--copilot-home", str(FIXTURES / "copilot"), "--now", "2026-12-04T00:00:00Z")
        self.assertEqual(done.returncode, 0, done.stderr)
        result = json.loads(done.stdout)
        self.assertEqual([t["tool"] for t in result["tools"]], ["claude-code", "copilot"])
        self.assertEqual(result["version"], 1)
        self.assertNotIn("SENTINEL", done.stdout + done.stderr)

    def test_one_tool_and_usage_errors(self):
        done = self.run_command("--branch", BRANCH, "--repo-map", str(FIXTURES / "repo.json"),
                                "--tool", "claude-code", "--claude-home", str(FIXTURES / "claude"))
        self.assertEqual([t["tool"] for t in json.loads(done.stdout)["tools"]], ["claude-code"])
        self.assertEqual(self.run_command("--repo-map", str(FIXTURES / "repo.json")).returncode, 2)
        self.assertEqual(self.run_command("--away-minutes", "0").returncode, 2)

    def test_git_error_and_bad_time_exit_2(self):  # R1-7
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(["git", "init", "-q", tmp], env=ENV, check=True)
            subprocess.run(["git", "-C", tmp, "commit", "-q", "--allow-empty", "-m", "x"], env=ENV, check=True)
            subprocess.run(["git", "-C", tmp, "checkout", "-q", "--detach"], env=ENV, check=True)
            done = self.run_command("--repo", tmp)
        self.assertEqual(done.returncode, 2)
        self.assertIn("detached", done.stderr)
        self.assertEqual(self.run_command("--now", "yesterday").returncode, 2)

    def test_adapters_keep_no_text(self):
        sessions = ClaudeCode(FIXTURES / "claude").sessions(REPO) + Copilot(FIXTURES / "copilot").sessions(REPO)
        self.assertNotIn("SENTINEL", repr(sessions))


class GitRepository(unittest.TestCase):
    def test_worktrees_and_fork_point(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "repo"
            root.mkdir()

            def git(*args, cwd=root):
                subprocess.run(["git", *args], cwd=cwd, env=ENV, check=True, capture_output=True)

            git("init", "-q", "-b", "develop")
            git("commit", "-q", "--allow-empty", "-m", "base")
            git("worktree", "add", "-q", "-b", BRANCH, str(Path(tmp) / "wt"))
            git("commit", "-q", "--allow-empty", "-m", "work", cwd=Path(tmp) / "wt")
            repo = repo_module.from_git(str(Path(tmp) / "wt"), BRANCH)
            self.assertEqual(sorted(repo.worktrees.values()), sorted(["develop", BRANCH]))
            self.assertIsNotNone(repo.fork_time)
            self.assertEqual(repo_module.current_branch(str(Path(tmp) / "wt")), BRANCH)


if __name__ == "__main__":
    unittest.main()
