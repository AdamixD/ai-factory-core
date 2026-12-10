"""The execution record of a branch: `scripts/execution_record.py` (spec 238, spec 525, ADR-0096, ADR-0107, FR-38).

Each test builds a temporary git repository with a feature branch and writes synthetic Claude Code records for
it: every text is a SENTINEL placeholder, never real session content.

Run: python3 -m unittest discover -s scripts/tests -p 'test_execution_record.py'
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parents[1]
SCRIPT = SCRIPTS / "execution_record.py"
sys.path.insert(0, str(SCRIPTS))

import execution_record as er  # noqa: E402
from session_sources.claude_code import encode  # noqa: E402

ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid",
       "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
BRANCH = "feat/7-demo"
NOW = "2026-12-02T12:00:00Z"
SESSION = "sess-7f3a"


def usage(i: int, o: int, r: int, w: int) -> dict:
    return {"input_tokens": i, "output_tokens": o, "cache_read_input_tokens": r, "cache_creation_input_tokens": w}


class Branch(unittest.TestCase):
    """A repository on `develop`, the branch feat/7-demo with spec 007-demo, and Claude Code records."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name).resolve()
        self.root = self.tmp / "repo"
        self.root.mkdir()
        self.claude = self.tmp / "claude"
        self.none = self.tmp / "no-store"
        self.git("init", "-q", "-b", "develop")
        self.write("docs/a.md", "a\n")
        self.write("specs/001-old/spec.md", "old\n")
        self.commit("chore: #1 seed", "2026-12-01T08:00:00+00:00")
        self.git("switch", "-q", "-c", BRANCH)
        self.write("specs/007-demo/spec.md", "spec\n")
        self.commit("docs: #7 specify", "2026-12-02T10:00:00+01:00")
        self.write("specs/007-demo/plan.md", "plan\n")
        self.commit("docs: #7 plan", "2026-12-02T10:30:00+01:00")
        self.write("scripts/a.py", "print(0)\n")  # before the tasks commit: not the implement step
        self.commit("feat: #7 spike", "2026-12-02T10:45:00+01:00")
        self.write("specs/007-demo/tasks.md", "- [ ] T001\n")
        self.commit("docs: #7 tasks", "2026-12-02T11:00:00+01:00")
        self.write("scripts/a.py", "print(1)\n")
        self.commit("feat: #7 implement", "2026-12-02T11:30:00+01:00")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def git(self, *args: str, env: dict | None = None) -> str:
        return subprocess.run(["git", *args], cwd=self.root, env=env or ENV, check=True, capture_output=True,
                              text=True).stdout.strip()

    def write(self, rel: str, text: str) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def commit(self, message: str, when: str) -> None:
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message, env={**ENV, "GIT_AUTHOR_DATE": when, "GIT_COMMITTER_DATE": when})

    def sessions(self) -> None:
        """One session: specify on develop (unattributed), then plan and work on the branch."""
        cwd = str(self.root)

        def line(kind: str, time: str, branch: str, **extra) -> dict:
            return {"type": kind, "timestamp": time, "sessionId": SESSION, "cwd": cwd, "gitBranch": branch,
                    "isSidechain": False, **extra}

        def human(time: str, branch: str, text: str) -> dict:
            return line("user", time, branch, message={"role": "user", "content": text})

        def agent(time: str, branch: str, ident: str, tokens: dict) -> dict:
            return line("assistant", time, branch, requestId=f"req-{ident}",
                        message={"id": ident, "role": "assistant", "model": "claude-opus-5-5",
                                 "content": [{"type": "text", "text": "SENTINEL-ANSWER"}], "usage": tokens})

        lines = [
            {"type": "custom-title", "customTitle": "SENTINEL-TITLE", "sessionId": SESSION},
            human("2026-12-02T08:00:00Z", "develop", "<command-name>/speckit-specify</command-name> SENTINEL-PROMPT"),
            agent("2026-12-02T08:01:00Z", "develop", "m1", usage(1, 2, 3, 4)),
            human("2026-12-02T09:40:00Z", BRANCH, "<command-name>/speckit-plan</command-name> SENTINEL-PROMPT"),
            agent("2026-12-02T09:41:00Z", BRANCH, "m2", usage(10, 20, 100, 0)),
            human("2026-12-02T09:44:00Z", BRANCH, "SENTINEL-PROMPT"),
            agent("2026-12-02T09:50:00Z", BRANCH, "m3", usage(5, 5, 0, 0)),
        ]
        directory = self.claude / "projects" / encode(cwd)
        directory.mkdir(parents=True)
        (directory / f"{SESSION}.jsonl").write_text("".join(json.dumps(item) + "\n" for item in lines), encoding="utf-8")

    def run_script(self, *args: str, claude: Path | None = None) -> subprocess.CompletedProcess[str]:
        homes = [] if args[0] == "check" else ["--base", "develop", "--now", NOW,
                                               "--claude-home", str(claude or self.none), "--copilot-home", str(self.none)]
        return subprocess.run([sys.executable, str(SCRIPT), *args, *homes], cwd=self.root, env=ENV,
                              capture_output=True, text=True)

    def record(self) -> dict:
        return json.loads((self.root / "specs/007-demo/usage.json").read_text(encoding="utf-8"))


class Write(Branch):
    """spec 238 US1/1–3, SC-001, SC-002, SC-004."""

    def test_record_from_sessions_and_commits(self) -> None:
        self.sessions()
        result = self.run_script("write", claude=self.claude)
        self.assertEqual(result.returncode, 0, result.stderr)
        record = self.record()
        self.assertEqual({k: v for k, v in record.items() if k not in ("tools", "gaps")}, {
            "schema": "af-execution-record", "version": 2, "feature": "007-demo", "branch": BRANCH,
            "base": "develop", "head": self.git("rev-parse", "HEAD"), "measured_at": NOW, "away_minutes": 15,
            "summary_version": 1,
            "steps": [
                {"step": "specify", "at": "2026-12-02T08:00:00Z", "source": "claude-code"},
                {"step": "clarify", "at": None, "source": None},
                {"step": "plan", "at": "2026-12-02T09:40:00Z", "source": "claude-code"},
                {"step": "tasks", "at": "2026-12-02T09:45:00Z", "source": "commits"},  # the commit before tasks.md
                {"step": "analyze", "at": None, "source": None},
                {"step": "implement", "at": "2026-12-02T10:00:00Z", "source": "commits"},  # where tasks ended
                {"step": "review", "at": None, "source": None},
            ]})
        self.assertEqual(record["gaps"], [
            {"tool": "copilot", "field": "records", "reason": "no session record store of this tool on this machine"},
            {"tool": "commits", "field": "steps.clarify", "reason": "no session shows the step and it leaves no file"},
            {"tool": "commits", "field": "steps.analyze", "reason": "no session shows the step and it leaves no file"},
            {"tool": "commits", "field": "steps.review", "reason": "no session shows af-code-review after implement's "
                                                                   "start and review.md names no round 1 commit on the branch"},
        ])
        notes = [line for line in result.stderr.splitlines() if "was not invoked" in line]  # spec 525 US1/10
        self.assertEqual([line.split()[2] for line in notes], ["clarify", "tasks", "analyze", "implement"])
        self.assertIn("execution_record: step tasks was not invoked (timed from commits); invoke /speckit-tasks and "
                      "write the record again, or record the maintainer's override in specs/007-demo/review.md: "
                      "'## Spec Kit steps' with '- tasks: overridden: <reason>' (FR-64, ADR-0107)", result.stderr)

        summary = subprocess.run([sys.executable, str(SCRIPTS / "session_sources"), "--branch", BRANCH, "--base", "develop",
                                  "--now", NOW, "--claude-home", str(self.claude), "--copilot-home", str(self.none)],
                                 cwd=self.root, env=ENV, capture_output=True, text=True, check=True)
        self.assertEqual(record["tools"], json.loads(summary.stdout)["tools"])  # copied unchanged (ADR-0096 point 1)
        claude = record["tools"][0]
        self.assertEqual((claude["tool"], claude["status"]), ("claude-code", "measured"))
        self.assertEqual(claude["attributed"]["totals"]["all"],
                         {"input_tokens": 15, "output_tokens": 25, "cache_read_tokens": 100, "cache_write_tokens": 0, "requests": 2,
                          "cache_write_5m_tokens": 0, "cache_write_1h_tokens": 0})  # the split of spec 524, additive
        self.assertEqual(er.problems(record), [])
        self.assertEqual(result.stdout, "Usage: claude-code claude-opus-5-5 140 tokens, 2 requests, active 0h07m, "
                                        "waiting 0h03m, unattributed 0h01m\n")
        text = (self.root / "specs/007-demo/usage.json").read_text(encoding="utf-8")
        for secret in ("SENTINEL", SESSION, str(self.tmp)):  # SC-004, FR-010
            self.assertNotIn(secret, text + result.stdout)
        self.assertTrue(text.endswith("}\n") and text.startswith('{\n  "schema"'))

    def test_an_overridden_step_is_no_stop(self) -> None:  # spec 525 FR-006, review R1-2
        self.write("specs/007-demo/review.md", "## Spec Kit steps\n\n- clarify: overridden: done by hand\n- tasks overridden\n")
        result = self.run_script("write")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("step clarify was not invoked", result.stderr)
        self.assertIn("execution_record: step clarify overridden: done by hand", result.stderr)
        self.assertIn("line '- tasks overridden' is not '- <step>: overridden: <reason>'", result.stderr)
        self.assertEqual(result.stderr.count("was not invoked"), 5)
        lines = result.stderr.splitlines()
        problem = next(i for i, line in enumerate(lines) if "is not '- <step>: overridden: <reason>'" in line)
        override = next(i for i, line in enumerate(lines) if "step clarify overridden" in line)
        self.assertLess(problem, override)  # what CI fails comes first (review R2-3)

    def test_no_store_gives_unavailable_tools_and_commit_steps(self) -> None:
        result = self.run_script("write")
        self.assertEqual(result.returncode, 0, result.stderr)
        record = self.record()
        self.assertEqual([(t["tool"], t["status"]) for t in record["tools"]], [("claude-code", "unavailable"), ("copilot", "unavailable")])
        self.assertEqual([(s["step"], s["at"], s["source"]) for s in record["steps"]], [
            ("specify", "2026-12-02T09:00:00Z", "commits"), ("clarify", None, None),
            ("plan", "2026-12-02T09:00:00Z", "commits"), ("tasks", "2026-12-02T09:45:00Z", "commits"),
            ("analyze", None, None), ("implement", "2026-12-02T10:00:00Z", "commits"), ("review", None, None)])
        self.assertEqual([g["field"] for g in record["gaps"]],
                         ["records", "records", "steps.clarify", "steps.analyze", "steps.review"])
        self.assertEqual(result.stderr.count("was not invoked"), 6)  # nothing measured: every Spec Kit step (FR-064)
        self.assertEqual(result.stdout, "Usage: unknown (claude-code unavailable, copilot unavailable)\n")

    def test_rewrite_and_check(self) -> None:
        self.assertEqual(self.run_script("write").returncode, 0)
        self.commit("chore: #7 record the execution record", "2026-12-02T12:00:00+00:00")
        self.sessions()
        self.assertEqual(self.run_script("write", claude=self.claude).returncode, 0)
        self.assertEqual(self.record()["tools"][0]["status"], "measured")
        self.assertEqual(self.record()["head"], self.git("rev-parse", "HEAD"))
        checked = self.run_script("check", "specs/007-demo/usage.json")
        self.assertEqual(checked.returncode, 0, checked.stderr)

    def test_no_tasks_commit_takes_the_first_change_outside_the_spec(self) -> None:
        self.git("reset", "-q", "--hard", "HEAD~2")  # drop the tasks and implement commits
        self.assertEqual(self.run_script("write").returncode, 0)
        steps = {s["step"]: (s["at"], s["source"]) for s in self.record()["steps"]}
        self.assertEqual(steps["tasks"], (None, None))
        self.assertEqual(steps["implement"], ("2026-12-02T09:30:00Z", "commits"))  # the spike, from the plan commit

    def test_review_starts_at_round_1(self) -> None:  # spec 525 US3/2, US3/3
        reviewed = self.git("rev-parse", "HEAD~1")  # the tasks commit, 10:00 UTC
        self.write("specs/007-demo/review.md", f"# Review\n\n## Round 1 – 2026-12-02 – `{reviewed[:7]}`\n\nAxes: spec\n")
        self.assertEqual(self.run_script("write").returncode, 0)
        steps = {s["step"]: (s["at"], s["source"]) for s in self.record()["steps"]}
        self.assertEqual(steps["review"], ("2026-12-02T10:00:00Z", "review.md"))
        self.write("specs/007-demo/review.md", "## Round 1 – 2026-12-02 – `0123456789abcdef`\n")  # not on the branch
        self.assertEqual(self.run_script("write").returncode, 0)
        self.assertEqual({s["step"]: s["at"] for s in self.record()["steps"]}["review"], None)


class Refusals(Branch):
    """spec 238 US1/5: develop, main, a detached head, no or two spec directories."""

    def assertRefused(self, command: str, text: str) -> None:
        result = self.run_script(command)
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn(text, result.stderr)
        self.assertFalse((self.root / "specs/007-demo/usage.json").exists())

    def test_protected_and_detached(self) -> None:
        self.git("switch", "-q", "develop")
        self.assertRefused("write", "on develop")
        self.assertRefused("line", "on develop")
        self.git("switch", "-q", "-c", "main", BRANCH)
        self.assertRefused("write", "on main")
        self.git("switch", "-q", "--detach", BRANCH)
        self.assertRefused("write", "HEAD is detached")

    def test_no_spec_directory_is_the_lean_path(self) -> None:
        self.git("switch", "-q", "-c", "docs/8-note", "develop")
        self.write("docs/b.md", "b\n")
        self.commit("docs: #8 note", "2026-12-02T12:00:00+00:00")
        self.assertRefused("write", "adds no spec directory (lean path: use `line`)")
        result = self.run_script("line")
        self.assertEqual((result.returncode, result.stdout), (0, "Usage: unknown (claude-code unavailable, copilot unavailable)\n"))

    def test_two_spec_directories(self) -> None:
        self.write("specs/009-more/spec.md", "more\n")
        self.commit("docs: #7 more", "2026-12-02T12:00:00+00:00")
        self.assertRefused("write", "adds 2: specs/007-demo, specs/009-more")

    def test_unknown_base(self) -> None:
        result = subprocess.run([sys.executable, str(SCRIPT), "line", "--base", "origin/nope"], cwd=self.root, env=ENV,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn("base origin/nope not found", result.stderr)

    def test_bad_options(self) -> None:
        for args, text in ((("--away-minutes", "0"), "--away-minutes must be positive"),
                           (("--now", "yesterday"), "--now is not an ISO 8601 time: yesterday")):
            result = subprocess.run([sys.executable, str(SCRIPT), "write", *args], cwd=self.root, env=ENV,
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertIn(text, result.stderr)

    def test_unknown_summary_version(self) -> None:  # spec 238 Edge Cases
        with mock.patch.object(er, "measure", return_value={"version": 2, "tools": []}), \
                mock.patch.object(er, "from_git", return_value=None):
            with self.assertRaisesRegex(er.Refused, "summary of version 2; this record knows 1"):
                er.summary_of(self.root, BRANCH, "develop", {}, None, er.AWAY)


class Steps(unittest.TestCase):
    """ADR-0096 point 2: the step rules on tool objects (spec 238 data-model.md)."""

    def test_two_tools_show_a_step_the_earliest_wins(self) -> None:
        tools = [{"tool": "claude-code", "status": "measured",
                  "steps": {"plan": "2026-12-02T10:00:00Z", "specify": "2026-12-02T09:00:00Z", "checklist": "2026-12-02T08:00:00Z"}},
                 {"tool": "copilot", "status": "measured", "steps": {"plan": "2026-12-02T09:30:00Z", "specify": "2026-12-02T09:00:00Z"}},
                 {"tool": "other", "status": "measured", "steps": None}]
        steps, gaps = er.timeline(tools, {"plan": (T("08:00"), T("08:00"))})
        found = {s["step"]: (s["at"], s["source"]) for s in steps}
        self.assertEqual(found["plan"], ("2026-12-02T09:30:00Z", "copilot"))  # sessions before commits, earliest tool
        self.assertEqual(found["specify"], ("2026-12-02T09:00:00Z", "claude-code"))  # a tie: the first tool listed
        self.assertEqual(list(found), list(er.STEPS))  # a step outside the record's seven (checklist) is not listed
        self.assertEqual([g["field"] for g in gaps],
                         ["steps.clarify", "steps.tasks", "steps.analyze", "steps.implement", "steps.review"])

    def test_a_tool_without_sessions_on_the_branch_shows_nothing(self) -> None:  # spec 525 FR-001
        tools = [{"tool": "claude-code", "status": "none", "steps": {"plan": "2026-12-02T10:00:00Z"}}]
        steps, _ = er.timeline(tools, {})
        self.assertEqual(steps[2], {"step": "plan", "at": None, "source": None})


def T(clock: str):  # noqa: N802 - a time of 2026-12-02 UTC
    return er.parse_time(f"2026-12-02T{clock}:00Z")


class Starts(unittest.TestCase):
    """spec 525 US2 and US3: starts from commits, the feature hook, the review step (data-model.md)."""

    def test_a_step_starts_at_the_commit_before_its_artefact(self) -> None:  # US2/1
        commits = [(T("09:00"), [("A", "specs/007-x/spec.md")]), (T("09:20"), [("M", "specs/007-x/spec.md")]),
                   (T("09:50"), [("A", "specs/007-x/plan.md")]), (T("10:10"), [("A", "specs/007-x/tasks.md")]),
                   (T("10:40"), [("M", "scripts/a.py")])]
        windows = er.commit_windows(commits, "specs/007-x")
        self.assertEqual(windows, {"specify": (T("09:00"), T("09:00")), "plan": (T("09:20"), T("09:50")),
                                   "tasks": (T("09:50"), T("10:10")), "implement": (T("10:10"), T("10:40"))})
        steps, _ = er.timeline([], windows)
        self.assertEqual([(s["step"], s["at"]) for s in steps if s["at"]],
                         [("specify", "2026-12-02T09:00:00Z"), ("plan", "2026-12-02T09:20:00Z"),
                          ("tasks", "2026-12-02T09:50:00Z"), ("implement", "2026-12-02T10:10:00Z")])

    def test_raised_to_an_earlier_start_and_capped_at_the_artefact(self) -> None:  # US2/2, SC-003
        clarify = {"tool": "claude-code", "status": "measured", "steps": {"clarify": "2026-12-02T09:30:00Z"}}
        steps, _ = er.timeline([clarify], {"plan": (T("09:20"), T("09:50"))})
        self.assertEqual(steps[2], {"step": "plan", "at": "2026-12-02T09:30:00Z", "source": "commits"})
        clarify["steps"]["clarify"] = "2026-12-02T11:00:00Z"  # clarify invoked after plan.md was committed
        steps, _ = er.timeline([clarify], {"plan": (T("09:20"), T("09:50"))})
        self.assertEqual(steps[2]["at"], "2026-12-02T09:50:00Z")

    def test_specify_from_the_feature_hook(self) -> None:  # US2/3
        tool = {"tool": "claude-code", "status": "measured", "steps": {"ai-factory-feature": "2026-12-02T08:55:00Z"}}
        steps, _ = er.timeline([tool], {"specify": (T("09:00"), T("09:00"))})
        self.assertEqual(steps[0], {"step": "specify", "at": "2026-12-02T08:55:00Z", "source": "hook"})
        record = {"tools": [tool], "steps": steps}
        self.assertIn("step specify was not invoked (timed from hook)", er.step_notes(record)[0])

    def test_session_starts_are_not_moved(self) -> None:  # US2/5
        tool = {"tool": "claude-code", "status": "measured",
                "steps": {"clarify": "2026-12-02T11:00:00Z", "plan": "2026-12-02T09:00:00Z"}}
        steps, _ = er.timeline([tool], {"plan": (T("09:20"), T("09:50"))})
        self.assertEqual(steps[2], {"step": "plan", "at": "2026-12-02T09:00:00Z", "source": "claude-code"})

    def test_review_step(self) -> None:  # US3/1–3
        implement = {"implement": (T("10:00"), T("10:30"))}
        late = {"tool": "claude-code", "status": "measured", "steps": {"review": "2026-12-02T12:00:00Z"}}
        steps, gaps = er.timeline([late], implement, T("11:00"))
        self.assertEqual(steps[6], {"step": "review", "at": "2026-12-02T12:00:00Z", "source": "claude-code"})
        early = {"tool": "claude-code", "status": "measured", "steps": {"review": "2026-12-02T08:00:00Z"}}
        steps, _ = er.timeline([early], implement, T("11:00"))  # a review of the spec, before implement
        self.assertEqual(steps[6], {"step": "review", "at": "2026-12-02T11:00:00Z", "source": "review.md"})
        steps, gaps = er.timeline([early], implement)
        self.assertEqual((steps[6]["at"], gaps[-1]["field"]), (None, "steps.review"))

    def test_unverified_steps_are_named(self) -> None:  # FR-004
        record = {"tools": [{"tool": "copilot", "status": "measured", "steps": None}], "steps": []}
        notes = er.step_notes(record)
        self.assertEqual(len(notes), 6)
        self.assertEqual(notes[0], "step specify is unverified: the records of copilot show no Spec Kit invocations")


class Line(unittest.TestCase):
    """spec 238 US2/1–3 and contracts/usage-line.md."""

    def tool(self, name: str, status: str = "measured", **attributed) -> dict:
        part = {"sessions": 1, "models": {"m-b": {}, "m-a": {}},
                "totals": {"all": {"input_tokens": 1, "output_tokens": 2, "cache_read_tokens": 3, "cache_write_tokens": 4, "requests": 5}},
                "active_seconds": 3725, "waiting_seconds": 59}
        part.update(attributed)
        return {"tool": name, "status": status, "steps": None, "attributed": part,
                "unattributed": {"sessions": 0, "models": None, "totals": None, "active_seconds": None, "waiting_seconds": None}}

    def test_measured_tools(self) -> None:
        line = er.usage_line([self.tool("claude-code"), self.tool("copilot", "unavailable")])
        self.assertEqual(line, "Usage: claude-code m-a,m-b 10 tokens, 5 requests, active 1h02m, waiting 0h00m, unattributed 0h00m")

    def test_unknown_is_never_zero(self) -> None:
        totals = {"all": {"input_tokens": 1, "output_tokens": None, "cache_read_tokens": 3, "cache_write_tokens": 4, "requests": None}}
        tool = self.tool("copilot", totals=totals, active_seconds=None, waiting_seconds=None, models={})
        tool["unattributed"] = {"sessions": 2, "models": {}, "totals": {}, "active_seconds": None, "waiting_seconds": None}
        self.assertEqual(er.usage_line([tool]), "Usage: copilot unknown unknown tokens, unknown requests, active unknown, "
                                                "waiting unknown, unattributed unknown")

    def test_fast_mode_is_a_model_of_its_own(self) -> None:  # spec 524: `<id>:fast` fits the line's models field
        line = er.usage_line([self.tool("claude-code", models={"claude-opus-5-5": {}, "claude-opus-5-5:fast": {}})])
        self.assertTrue(line.startswith("Usage: claude-code claude-opus-5-5,claude-opus-5-5:fast 10 tokens"), line)

    def test_two_measured_tools_and_none(self) -> None:
        line = er.usage_line([self.tool("claude-code"), self.tool("copilot")])
        self.assertEqual(line.count("; "), 1)
        self.assertEqual(er.usage_line([self.tool("claude-code", "none"), self.tool("copilot", "unavailable")]),
                         "Usage: unknown (claude-code none, copilot unavailable)")


class Check(unittest.TestCase):
    """spec 238 FR-006."""

    RECORD = {"schema": "af-execution-record", "version": 2, "feature": "007-demo", "branch": BRANCH, "base": "develop",
              "head": "a" * 40, "measured_at": NOW, "away_minutes": 15, "summary_version": 1, "tools": [],
              "steps": [{"step": s, "at": None, "source": None} for s in er.STEPS], "gaps": []}

    def test_valid_record(self) -> None:
        self.assertEqual(er.problems(self.RECORD), [])
        version_1 = {**self.RECORD, "version": 1, "steps": self.RECORD["steps"][:6]}  # spec 525 FR-011
        self.assertEqual(er.problems(version_1), [])
        self.assertEqual(er.problems({**self.RECORD, "version": 1}),
                         ["steps does not list specify, clarify, plan, tasks, analyze, implement in order"])

    def test_records_with_and_without_the_split_stay_valid(self) -> None:  # spec 524 US3/4: version 1 either way
        old = {"input_tokens": 1, "output_tokens": 2, "cache_read_tokens": 3, "cache_write_tokens": 4, "requests": 5}
        new = {**old, "cache_write_5m_tokens": 1, "cache_write_1h_tokens": 3}
        for usage in (old, new):
            tool = {"tool": "claude-code", "status": "measured", "steps": None,
                    "attributed": {"sessions": 1, "models": {"claude-opus-5-5": {"main": usage, "subagent": usage}},
                                   "totals": {"all": usage}, "active_seconds": 1, "waiting_seconds": 0}}
            self.assertEqual(er.problems({**self.RECORD, "tools": [tool]}), [])

    def test_invalid_records(self) -> None:
        self.assertEqual(er.problems({**self.RECORD, "version": 3}),
                         ["schema 'af-execution-record' version 3, expected 'af-execution-record' version 1 or 2"])
        self.assertEqual(er.problems({k: v for k, v in self.RECORD.items() if k != "gaps"}), ["missing gaps"])
        bad = {**self.RECORD, "head": "abc", "steps": self.RECORD["steps"][::-1]}
        self.assertEqual(er.problems(bad), ["head is not a full SHA",
                                            "steps does not list specify, clarify, plan, tasks, analyze, implement, review in order"])
        half = {**self.RECORD, "steps": [{"step": s, "at": NOW, "source": None} for s in er.STEPS]}
        self.assertIn("step specify: at and source must both be set or both null", er.problems(half))
        wrong = {**self.RECORD, "measured_at": 1733130000000,
                 "steps": [{"step": s, "at": "2026-12-02T10:00:00+01:00", "source": 7} for s in er.STEPS]}
        found = er.problems(wrong)
        self.assertIn("measured_at is not a UTC time ending in Z", found)
        self.assertIn("step plan: at is not a UTC time ending in Z", found)
        self.assertIn("step plan: source is not a non-empty string", found)
        self.assertNotIn("step plan: at and source must both be set or both null", found)

    def test_unreadable_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "usage.json"
            path.write_text("{", encoding="utf-8")
            result = subprocess.run([sys.executable, str(SCRIPT), "check", str(path)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertIn("cannot be read as JSON", result.stderr)


if __name__ == "__main__":
    unittest.main()
