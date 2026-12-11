"""Session sources of the execution record: adapters per agent tool and the branch summary (spec 468, ADR-0095).

The fixtures in fixtures/session_sources/ are synthetic: every text is a SENTINEL placeholder, and the Copilot
records have the format verified on a real Copilot-harness session (spec 495).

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

sys.path.insert(0, str(SCRIPTS / "ci"))
import record_rules  # noqa: E402  (the managed rules of the execution record, spec 525)

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "session_sources"
BRANCH = "feat/9-demo"
NOW = datetime(2026, 12, 4, tzinfo=timezone.utc)
REPO = repo_module.from_map(FIXTURES / "repo.json")
ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid",
       "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}


def usage(i, o, r, w, n, five=None, hour=None):
    """A usage block; the cache-write split (spec 524) is 0/0 without cache writes, else unknown unless given."""
    if five is None and hour is None and w == 0:
        five = hour = 0
    return {"input_tokens": i, "output_tokens": o, "cache_read_tokens": r, "cache_write_tokens": w, "requests": n,
            "cache_write_5m_tokens": five, "cache_write_1h_tokens": hour}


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

    def test_review_skill_is_the_review_step(self):  # spec 525 FR-010, ADR-0107
        from session_sources import claude_code

        def skill(name):
            return {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Skill", "input": {"skill": name}}]}}

        command = {"type": "user", "message": {"content": "<command-name>/af-code-review</command-name> SENTINEL-PROMPT"}}
        self.assertEqual(claude_code._step(skill("af-code-review")), "review")
        self.assertEqual(claude_code._step(command), "review")
        self.assertEqual(claude_code._step(skill("speckit-analyze")), "analyze")
        self.assertIsNone(claude_code._step(skill("af-pr")))  # other skills mark no step
        self.assertIsNone(claude_code._step(skill("af-code-review-extra")))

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
    """US2/1–3 of spec 468 and spec 495 on synthetic Copilot records of the verified format."""

    OPUS, LUNA = "claude-opus-5.5", "gpt-6-luna"

    @classmethod
    def setUpClass(cls):
        cls.full = summary(Copilot(FIXTURES / "copilot"))
        cls.result = tool(cls.full, "copilot")

    def test_usage_and_requests_by_worktree(self):  # spec 495 US1/1
        part = self.result["attributed"]
        self.assertEqual(part["sessions"], 2)  # c1 and c2 in w1; c6 (an empty chat) is not counted
        # per-call records win over the shutdown totals; inputTokens hold both caches; a repeated usageId counts once
        # c1: 500+300+100 fresh, 3 calls; c2 (totals only): 400 fresh, 3 requests
        self.assertEqual(part["models"][self.OPUS]["main"], usage(1300, 590, 3400, 400, 6))
        self.assertEqual(part["totals"]["all"], usage(1400, 640, 3400, 1200, 7))
        self.assertEqual((part["active_seconds"], part["waiting_seconds"]), (570, 300))

    def test_subagent_calls_are_apart_and_add_no_time(self):  # spec 495 US3/1
        part = self.result["attributed"]
        self.assertEqual(part["models"][self.LUNA]["subagent"], usage(100, 50, 0, 800, 1))
        self.assertEqual(part["models"][self.LUNA]["main"], usage(0, 0, 0, 0, 0))
        self.assertEqual(part["totals"]["subagent"], usage(100, 50, 0, 800, 1))
        fields = {gap["field"] for gap in self.full["gaps"] if gap["tool"] == "copilot"}
        self.assertFalse({"steps", "attributed.subagents", "unattributed.subagents"} & fields)

    def test_steps_by_slash_command_and_by_the_model(self):  # spec 495 US2/1–2
        # plan by slash command (user-invoked), tasks by the model (agent-invoked), review by a subagent;
        # af-factory and a file read give none
        self.assertEqual(self.result["steps"], {"plan": "2026-12-03T12:00:10Z", "tasks": "2026-12-03T12:01:21Z",
                                                "review": "2026-12-03T12:09:15Z"})

    def test_copilot_steps_count_for_the_gate(self):  # spec 495 SC-004, FR-64
        states = record_rules.step_states({"tools": [self.result], "steps": []})
        self.assertEqual(states["plan"], "invoked")
        self.assertEqual(states["tasks"], "invoked")
        self.assertEqual(states["specify"], "not invoked")  # no longer unverified

    def test_the_feature_hook_is_no_spec_kit_step(self):  # spec 495 FR-004, ADR-0107
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "copilot"
            shutil.copytree(FIXTURES / "copilot", home)
            hook = {"type": "skill.invoked", "timestamp": "2026-12-03T12:00:05Z",
                    "data": {"name": "speckit-ai-factory-feature", "trigger": "agent-invoked"}}
            with (home / "session-state" / "c1" / "events.jsonl").open("a") as handle:
                handle.write(json.dumps(hook) + "\n")
            result = tool(summary(Copilot(home)), "copilot")
        self.assertEqual(result["steps"]["ai-factory-feature"], "2026-12-03T12:00:05Z")  # the hook, as for Claude Code
        self.assertEqual(record_rules.step_states({"tools": [result], "steps": []})["specify"], "not invoked")

    def test_no_usage_events_is_null_not_zero(self):  # US2/2
        part = self.result["unattributed"]  # c3: main checkout, no branch recorded, within the branch's life
        self.assertEqual(part["sessions"], 1)
        self.assertEqual(part["totals"]["all"], NULL)
        fields = {gap["field"] for gap in self.full["gaps"]}
        self.assertTrue({"unattributed.tokens", "unattributed.requests"} <= fields)

    def test_an_empty_chat_is_not_counted(self):  # spec 495 edge case
        self.assertNotIn("c6", [s.id for s in Copilot(FIXTURES / "copilot").sessions(REPO)])
        self.assertNotIn("records", {gap["field"] for gap in self.full["gaps"] if gap["tool"] == "copilot"})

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
        self.assertEqual(other["attributed"]["models"][self.LUNA]["main"]["requests"], 1)

    def test_missing_cache_counts_are_null_not_zero(self):  # R1-1
        full = summary(Copilot(FIXTURES / "copilot"), branch="feat/10-other")
        other = tool(full, "copilot")["attributed"]  # c5's usage record holds no cache counts
        self.assertEqual(other["models"][self.LUNA]["main"], usage(None, None, None, None, 1))
        self.assertIn("attributed.tokens", {gap["field"] for gap in full["gaps"]})

    def test_untimed_events_and_unreadable_files_are_gaps(self):  # R1-3, R1-5
        line = {"type": "session.usage_record", "data": {"usage": {
            "accounting": {"usageId": "msg-x"}, "model": self.OPUS, "inputTokens": 1, "outputTokens": 1}}}
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "copilot"
            shutil.copytree(FIXTURES / "copilot", home)
            untimed = home / "session-state" / "c8"
            untimed.mkdir()
            (untimed / "workspace.yaml").write_text("cwd: /work/demo/.claude/worktrees/w1\n")
            (untimed / "events.jsonl").write_text(
                json.dumps({"type": "user.message", "data": {}}) + "\n" + json.dumps(line) + "\n")
            broken = home / "session-state" / "c9"
            (broken / "events.jsonl").mkdir(parents=True)  # a directory: the record cannot be opened
            (broken / "workspace.yaml").write_text("cwd: /work/demo\n")
            partly = home / "session-state" / "c1" / "events.jsonl"
            with partly.open("a") as handle:
                handle.write(json.dumps(line) + "\n")
            result = summary(Copilot(home))
        records = [gap for gap in result["gaps"] if gap["field"] == "records"]
        self.assertEqual(len(records), 1)
        self.assertIn("2 session(s) of the repository not read", records[0]["reason"])
        part = tool(result, "copilot")["attributed"]
        self.assertEqual(part["totals"]["all"], NULL)  # c1 has a usage record without a time
        self.assertIn("attributed.tokens", {gap["field"] for gap in result["gaps"]})

    def test_unreadable_lines_are_skipped_and_named(self):  # spec 495 Q10: the unreadable-line case
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "copilot"
            shutil.copytree(FIXTURES / "copilot", home)
            only = home / "session-state" / "c8"
            only.mkdir()
            (only / "workspace.yaml").write_text("cwd: /work/demo/.claude/worktrees/w1\n")
            (only / "events.jsonl").write_text("{SENTINEL not json\n")
            with (home / "session-state" / "c1" / "events.jsonl").open("a") as handle:
                handle.write("{SENTINEL not json\n")
            sessions = {s.id: s for s in Copilot(home).sessions(REPO)}
            result = summary(Copilot(home))
        self.assertEqual(sessions["c8"].unknown["records"], "1 unreadable Copilot record line(s), no event")
        self.assertEqual(sessions["c1"].unknown["skipped"], "1 unreadable and 0 untimed record line(s) skipped")
        self.assertIn("attributed.skipped", {gap["field"] for gap in result["gaps"]})
        self.assertNotIn("SENTINEL", json.dumps(result))

    def test_a_call_repeated_in_another_session_counts_once(self):  # spec 495 research R3
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "copilot"
            shutil.copytree(FIXTURES / "copilot", home)
            shutil.copytree(home / "session-state" / "c1", home / "session-state" / "c1-fork")
            part = tool(summary(Copilot(home)), "copilot")["attributed"]
        self.assertEqual(part["sessions"], 3)
        self.assertEqual(part["totals"]["all"], usage(1400, 640, 3400, 1200, 7))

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


class CacheSplitAndFastMode(unittest.TestCase):
    """Spec 524 US3: the 5-minute / 1-hour split of cache writes and fast-mode calls (synthetic lines)."""

    CWD = "/work/demo/.claude/worktrees/w1"

    def line(self, minute, ident, usage, model="claude-opus-5-5"):
        return {"type": "assistant", "timestamp": f"2026-12-02T09:{minute:02d}:00Z", "sessionId": "s",
                "cwd": self.CWD, "gitBranch": BRANCH, "isSidechain": False, "requestId": f"req-{ident}",
                "message": {"id": ident, "role": "assistant", "model": model, "content": [], "usage": usage}}

    def measure(self, *lines):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "projects" / encode(self.CWD)
            folder.mkdir(parents=True)
            prompt = {"type": "user", "timestamp": "2026-12-02T09:00:00Z", "sessionId": "s", "cwd": self.CWD,
                      "gitBranch": BRANCH, "isSidechain": False, "message": {"role": "user", "content": "SENTINEL-PROMPT"}}
            (folder / "s9.jsonl").write_text("\n".join(json.dumps(x) for x in (prompt, *lines)) + "\n", encoding="utf-8")
            return tool(summary(ClaudeCode(Path(tmp))), "claude-code")["attributed"]

    @staticmethod
    def call(write, five=None, hour=None, speed=None):
        usage = {"input_tokens": 1, "output_tokens": 2, "cache_read_input_tokens": 3, "cache_creation_input_tokens": write}
        if five is not None:
            usage["cache_creation"] = {"ephemeral_5m_input_tokens": five, "ephemeral_1h_input_tokens": hour}
        if speed:
            usage["speed"] = speed
        return usage

    def test_the_split_is_summed(self):
        part = self.measure(self.line(1, "a", self.call(40, 10, 30)), self.line(2, "b", self.call(0)))
        self.assertEqual(part["totals"]["all"], usage(2, 4, 6, 40, 2, five=10, hour=30))

    def test_a_call_without_the_split_makes_it_unknown(self):
        part = self.measure(self.line(1, "a", self.call(40, 10, 30)), self.line(2, "b", self.call(5)))
        self.assertEqual(part["totals"]["all"], usage(2, 4, 6, 45, 2))  # the other counts stay known
        self.assertEqual(part["models"]["claude-opus-5-5"]["main"]["cache_write_1h_tokens"], None)

    def test_a_split_that_does_not_add_up_is_unknown(self):
        part = self.measure(self.line(1, "a", self.call(40, 10, 10)))
        self.assertEqual(part["totals"]["all"]["cache_write_5m_tokens"], None)

    def test_a_fast_call_is_priced_apart(self):
        part = self.measure(self.line(1, "a", self.call(0, speed="fast")), self.line(2, "b", self.call(0, speed="standard")))
        self.assertEqual(sorted(part["models"]), ["claude-opus-5-5", "claude-opus-5-5:fast"])
        self.assertEqual(part["models"]["claude-opus-5-5:fast"]["main"], usage(1, 2, 3, 0, 1))

    def test_unknown_tokens_hide_the_split(self):
        source = ThirdAdapter.Fake()
        session = source.sessions(REPO)[0]
        event = session.events[1]
        session.events[1] = ss.Event(event.time, event.kind, branch=BRANCH, model="m",
                                     usage=ss.Usage(1, 2, 3, 4, 1, 4, 0))
        session.unknown["tokens"] = "a test reason"
        source.sessions = lambda repo: [session]
        result = tool(summary(source), "fake")
        self.assertEqual(result["attributed"]["totals"]["all"], usage(None, None, None, None, 1))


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
