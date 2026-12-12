"""CI check `Review record` (spec 057 FR-014, SC-007; spec 091; spec 188; spec 525; FR-48, FR-64, ADR-0030, ADR-0041,
ADR-0058, ADR-0107).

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

DRIVER = Path(__file__).resolve().parents[1] / "merge_registers.py"
CHECK = Path(__file__).resolve().parents[1] / "ci" / "check_review_record.py"
ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}
TABLE = "| ID | Severity | Axis | Location | Cites | Finding | Status |\n|---|---|---|---|---|---|---|\n"
SPEC_KIT = ("specify", "clarify", "plan", "tasks", "analyze", "implement")


def usage_record(invoked: tuple[str, ...] = SPEC_KIT, tools: list[dict] | None = None, measured_at: str = "2026-12-02T12:00:00Z",
                 version: int = 2) -> str:
    """A valid execution record (spec 525 contracts/execution-record-v2.md) whose measured tool shows `invoked`."""
    steps = list(SPEC_KIT) + (["review"] if version == 2 else [])
    if tools is None:
        tools = [{"tool": "claude-code", "status": "measured", "steps": {s: "2026-12-02T09:00:00Z" for s in invoked}}]
    record = {"schema": "af-execution-record", "version": version, "feature": "002-x", "branch": "feat/2-x",
              "base": "develop", "head": "a" * 40, "measured_at": measured_at, "away_minutes": 15, "summary_version": 1,
              "tools": tools, "steps": [{"step": s, "at": None, "source": None} for s in steps], "gaps": []}
    return json.dumps(record, indent=2) + "\n"


def row(ident: str, severity: str, status: str) -> str:
    return f"| {ident} | {severity} | spec | x.py:1 | II | finding | {status} |\n"


def verdict_of(findings: str) -> str:
    if "| P0 |" in findings or "| P1 |" in findings:
        return "blocked"
    return "pass with remarks" if "| R" in findings else "pass"


def round_text(number: int, sha: str, findings: str = "No findings.\n", *, verdict: str | None = None,
               axes: str = "spec, standards", reviewers: str = "subagent, claude-opus-5-5", extra: str = "") -> str:
    verdict = verdict_of(findings) if verdict is None else verdict
    return (f"## Round {number} – 2026-12-02 – `{sha}`\n\n{extra}Axes: {axes}\n\nReviewers: {reviewers}\n\n"
            f"{findings}\nVerdict: {verdict}\n\n")


class Repo(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.git("init", "-q", "-b", "develop")
        self.write("docs/a.md", "a\n")
        self.write("specs/001-old/spec.md", "old\n")
        self.commit("seed")
        self.git("switch", "-q", "-c", "feat/2-x")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def git(self, *args: str) -> str:
        return subprocess.run(["git", *args], cwd=self.root, env=ENV, check=True, capture_output=True, text=True).stdout.strip()

    def write(self, rel: str, text: str) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def commit(self, message: str = "change") -> str:
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)
        return self.git("rev-parse", "--short", "HEAD")

    def run_check(self, *extra: str, body: str | None = None, path: Path | None = None,
                  check: Path = CHECK) -> subprocess.CompletedProcess[str]:
        env = {k: v for k, v in os.environ.items() if k != "PR_BODY"}
        if body is not None:
            env["PR_BODY"] = body
        if path is not None:
            env["PATH"] = f"{path}{os.pathsep}{env['PATH']}"
        return subprocess.run([sys.executable, str(check), "--base", "develop", *extra], cwd=self.root,
                              capture_output=True, text=True, env=env)

    def assertPasses(self, *extra: str, body: str | None = None, check: Path = CHECK) -> str:
        result = self.run_check(*extra, body=body, check=check)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result.stdout

    def assertFails(self, text: str, body: str | None = None, path: Path | None = None, check: Path = CHECK) -> str:
        result = self.run_check(body=body, path=path, check=check)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn(text, result.stderr)
        return result.stderr


class RecordRepo(Repo):
    def feature(self) -> str:
        self.write("specs/002-x/spec.md", "spec\n")
        self.write("specs/002-x/usage.json", usage_record())  # every Spec Kit step invoked (FR-64)
        self.write("scripts/x.py", "print(1)\n")
        return self.commit("feat: #2 x")

    def record(self, text: str) -> str:
        self.write("specs/002-x/review.md", f"# Review record: 002-x\n\n{text}")
        return self.commit("chore: #2 record review round")

    def two_rounds(self, first: str, second: str = "No findings.\n", **kw) -> tuple[str, str]:
        """Round 1 on the feature, a fixing commit, round 2 on it; `first` may name {fix}."""
        sha1 = self.feature()
        self.record(round_text(1, sha1, first.replace("{fix}", "0000000")))
        self.write("scripts/x.py", "print(2)\n")
        sha2 = self.commit("fix: #2 address round 1")
        self.record(round_text(1, sha1, first.replace("{fix}", sha2)) + round_text(2, sha2, second, **kw))
        return sha1, sha2


class StepGate(RecordRepo):
    """spec 525 US1, contracts/step-gate.md: the Spec Kit steps of the execution record (FR-64, ADR-0107)."""

    def gate(self, usage: str | None, steps_section: str = "") -> None:
        sha = self.feature()
        if usage is None:
            (self.root / "specs/002-x/usage.json").unlink()
        else:
            self.write("specs/002-x/usage.json", usage)
        sha = self.commit("feat: #2 record") if self.git("status", "--porcelain") else sha
        self.record(round_text(1, sha) + steps_section)

    def test_every_step_invoked_passes(self) -> None:  # US1/1
        self.gate(usage_record())
        self.assertPasses()

    def test_missing_record_fails(self) -> None:  # US1/5
        self.gate(None)
        self.assertFails("specs/002-x/usage.json: missing; write the execution record (af-pr step 6, FR-64)")

    def test_invalid_record_fails(self) -> None:
        self.gate("{}\n")
        self.assertFails("specs/002-x/usage.json: missing schema; write the execution record again")

    def test_a_record_that_is_not_json_fails(self) -> None:
        self.gate("{not json\n")
        self.assertFails("specs/002-x/usage.json: not JSON; write the execution record again (af-pr step 6, FR-64)")

    def test_a_step_from_commits_fails_with_its_remedy(self) -> None:  # US1/2
        record = json.loads(usage_record(invoked=("specify", "clarify", "tasks", "analyze", "implement")))
        record["steps"][2] = {"step": "plan", "at": "2026-12-02T09:00:00Z", "source": "commits"}
        self.gate(json.dumps(record))
        stderr = self.assertFails("specs/002-x/usage.json: step plan was not invoked (timed from commits); invoke "
                                  "/speckit-plan and write the record again, or record the maintainer's override in "
                                  "specs/002-x/review.md: '## Spec Kit steps' with '- plan: overridden: <reason>'")
        self.assertEqual(stderr.count("was not invoked"), 1)

    def test_the_override_passes_and_is_printed(self) -> None:  # US1/3
        invoked = ("specify", "clarify", "tasks", "analyze", "implement")
        self.gate(usage_record(invoked=invoked), "## Spec Kit steps\n\n- plan: overridden: zrobiony ręcznie przed T-82\n")
        self.assertIn("Review record: specs/002-x: step plan overridden: zrobiony ręcznie przed T-82", self.assertPasses())

    def test_bad_override_lines_fail(self) -> None:  # US1/4, FR-005
        section = ("## Spec Kit steps\n\n- plan: overridden:\n- review: overridden: x\n- tasks overridden\n"
                   "- analyze: overridden: a\n- analyze: overridden: b\n\n## Spec Kit steps\n")
        self.gate(usage_record(invoked=("specify", "clarify", "implement")), section)
        stderr = self.assertFails("specs/002-x/review.md ## Spec Kit steps: plan: override without a reason")
        for text in ("review is not a Spec Kit step (specify, clarify, plan, tasks, analyze, implement)",
                     "line '- tasks overridden' is not '- <step>: overridden: <reason>'",
                     "analyze is overridden twice", "specs/002-x/review.md: '## Spec Kit steps' appears 2 times",
                     "step plan was not invoked", "step tasks was not invoked"):
            self.assertIn(text, stderr)
        self.assertNotIn("step analyze was not invoked", stderr)  # the first line counts

    def test_unverified_steps_warn(self) -> None:  # US1/6, FR-004
        tools = [{"tool": "claude-code", "status": "measured", "steps": {"specify": "2026-12-02T09:00:00Z"}},
                 {"tool": "copilot", "status": "measured", "steps": None}]
        self.gate(usage_record(tools=tools))
        out = self.assertPasses()
        self.assertIn("::warning title=Review record::specs/002-x/usage.json: step clarify is unverified: the records of "
                      "copilot show no Spec Kit invocations", out)
        self.assertNotIn("step specify is unverified", out)

    def test_nothing_measured_fails_every_step(self) -> None:  # US1/7
        tools = [{"tool": "claude-code", "status": "unavailable", "steps": None},
                 {"tool": "copilot", "status": "none", "steps": None}]
        self.gate(usage_record(tools=tools))
        self.assertEqual(self.assertFails("step specify was not invoked (not timed)").count("was not invoked"), 6)

    def test_an_override_of_an_invoked_step_is_a_note(self) -> None:
        self.gate(usage_record(), "## Spec Kit steps\n\n- plan: overridden: just in case\n")
        self.assertIn("step plan is overridden but invoked; the line is not needed", self.assertPasses())

    def test_the_section_after_the_last_round_keeps_its_findings(self) -> None:
        sha = self.feature()
        self.record(round_text(1, sha, TABLE + row("R1-1", "P1", "open")) + "## Spec Kit steps\n\n- plan: overridden: x\n")
        self.assertFails("R1-1")

    def test_a_version_1_record_is_gated_too(self) -> None:  # spec 525 Edge Cases
        self.gate(usage_record(invoked=("clarify",), version=1))
        self.assertEqual(self.assertFails("step specify was not invoked").count("was not invoked"), 5)

    def test_an_override_commit_keeps_the_round(self) -> None:  # ADR-0096 point 5
        invoked = ("specify", "clarify", "tasks", "analyze", "implement")
        self.gate(usage_record(invoked=invoked))
        self.assertFails("step plan was not invoked")
        self.write("specs/002-x/review.md", self.root.joinpath("specs/002-x/review.md").read_text()
                   + "## Spec Kit steps\n\n- plan: overridden: the maintainer's words\n")
        self.commit("chore: #2 record override of step plan")
        self.assertPasses()


class HotfixDevelopBranch(Repo):
    """spec 203 US3 scenario 8, ADR-0065: fix/<N>-<slug> = the reviewed hotfix plus a merge of develop."""

    def test_fix_branch_after_a_merge_of_develop_needs_no_new_round(self) -> None:
        self.git("switch", "-q", "develop")
        self.git("branch", "main")
        self.write("docs/later.md", "develop moved on\n")
        self.commit("docs: #3 develop only")
        self.git("switch", "-q", "-c", "hotfix/9-crash", "main")
        self.write("specs/009-crash/spec.md", "spec\n")
        self.write("specs/009-crash/usage.json", usage_record())
        self.write("scripts/x.py", "print(9)\n")
        sha = self.commit("fix: #9 stop the crash")
        self.write("specs/009-crash/review.md", f"# Review record: 009-crash\n\n{round_text(1, sha)}")
        self.commit("chore: #9 record review round")
        self.git("switch", "-q", "-c", "fix/9-crash")
        self.git("merge", "-q", "--no-edit", "develop")
        self.assertIn("specs/009-crash/review.md", self.assertPasses("--head-branch", "fix/9-crash"))


class ReviewRecord(RecordRepo):
    # --- ADR-0030 rules, unchanged ---

    def test_missing_record(self) -> None:
        self.feature()
        self.assertFails("specs/002-x/review.md: missing")

    def test_clean_round_passes(self) -> None:
        self.record(round_text(1, self.feature()))
        self.assertIn("ok (specs/002-x/review.md)", self.assertPasses())

    def test_open_p1_fails(self) -> None:
        self.record(round_text(1, self.feature(), TABLE + row("R1-1", "P1", "open")))
        self.assertFails("R1-1: open P1 finding")

    def test_override_without_reason_fails(self) -> None:
        self.record(round_text(1, self.feature(), TABLE + row("R1-1", "P1", "overridden:")))
        self.assertFails("R1-1: override without a reason")

    def test_unknown_status_and_severity_fail(self) -> None:
        self.record(round_text(1, self.feature(), TABLE + "| R1-1 | P5 | spec | x.py | II | docs | open |\n"
                               + row("R1-2", "P2", "wontfix"), verdict="pass with remarks"))
        stderr = self.assertFails("severity 'P5'")
        self.assertIn("status 'wontfix'", stderr)

    def test_code_commit_after_round_fails(self) -> None:
        self.record(round_text(1, self.feature()))
        self.write("scripts/x.py", "print(2)\n")
        self.commit("fix: #2 later change")
        self.assertFails("changes scripts/x.py; review the new HEAD")

    def test_record_and_merge_commits_after_round_pass(self) -> None:
        self.record(round_text(1, self.feature()))
        self.git("switch", "-q", "develop")
        self.write("docs/b.md", "from develop\n")
        self.commit("docs: #3 other change")
        self.git("switch", "-q", "feat/2-x")
        self.git("merge", "-q", "--no-edit", "develop")
        self.write("specs/002-x/review.md", self.root.joinpath("specs/002-x/review.md").read_text() + "\n")
        self.commit("chore: #2 record override")
        self.assertPasses()

    # --- the execution record beside the review record (ADR-0096, spec 238 US1/4, SC-003) ---

    def test_execution_record_commits_after_round_pass(self) -> None:
        self.record(round_text(1, self.feature()))
        self.write("specs/002-x/usage.json", usage_record(measured_at="2026-12-02T13:00:00Z"))
        self.commit("chore: #2 record the execution record")
        self.write("specs/002-x/usage.json", usage_record(measured_at="2026-12-02T14:00:00Z"))
        self.write("specs/002-x/review.md", self.root.joinpath("specs/002-x/review.md").read_text() + "\n")
        self.commit("chore: #2 record the execution record and a note")
        self.assertPasses()

    def test_execution_record_commit_that_changes_code_fails(self) -> None:
        self.record(round_text(1, self.feature()))
        self.write("specs/002-x/usage.json", usage_record(measured_at="2026-12-02T13:00:00Z"))
        self.write("scripts/x.py", "print(2)\n")
        self.commit("chore: #2 record the execution record")
        stderr = self.assertFails("changes scripts/x.py; review the new HEAD")
        self.assertNotIn("usage.json", stderr)

    def test_usage_json_outside_the_spec_directory_needs_a_round(self) -> None:
        self.record(round_text(1, self.feature()))
        self.write("specs/001-old/usage.json", "{}\n")
        self.write("usage.json", "{}\n")
        self.commit("chore: #2 elsewhere")
        stderr = self.assertFails("review the new HEAD")
        self.assertIn("specs/001-old/usage.json", stderr)
        self.assertIn("usage.json", stderr.replace("specs/001-old/usage.json", ""))

    def test_fixed_in_an_execution_record_commit_fails(self) -> None:
        sha1 = self.feature()
        self.record(round_text(1, sha1, TABLE + row("R1-1", "P1", "open")))
        self.write("specs/002-x/usage.json", usage_record(measured_at="2026-12-02T13:00:00Z"))
        usage_only = self.commit("chore: #2 record the execution record")
        self.write("scripts/x.py", "print(2)\n")
        sha2 = self.commit("fix: #2 x")
        self.record(round_text(1, sha1, TABLE + row("R1-1", "P1", f"fixed in {usage_only}")) + round_text(2, sha2))
        self.assertFails(f"R1-1: fixed in {usage_only}: the commit changes only specs/002-x/usage.json, not the finding")

    def test_unknown_sha_fails(self) -> None:
        self.feature()
        self.record(round_text(1, "abcdef1"))
        self.assertFails("commit abcdef1 not found")

    def test_record_without_round_fails(self) -> None:
        self.feature()
        self.record("")
        self.assertFails("no round")

    def test_path_with_a_space_is_reported_whole(self) -> None:
        self.record(round_text(1, self.feature()))
        self.write("docs/my notes.md", "x\n")
        self.commit("docs: #2 notes")
        self.assertFails("changes docs/my notes.md;")

    def test_non_ascii_path_is_reported_as_written(self) -> None:  # spec 352 US1, #203 E-3
        self.git("config", "core.quotepath", "true")
        self.record(round_text(1, self.feature()))
        self.write("docs/Wymagania – wersja ł.md", "x\n")
        self.commit("docs: #2 notes")
        self.assertFails("changes docs/Wymagania – wersja ł.md;")

    def test_quoted_path_fails_closed(self) -> None:  # spec 352 US2
        self.record(round_text(1, self.feature()))
        self.write('docs/a"b.md', "x\n")
        self.commit("docs: #2 notes")
        result = self.run_check()
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn('quoted path "docs/a\\"b.md"', result.stderr)

    def test_round_not_on_the_branch_fails(self) -> None:
        self.feature()
        self.git("switch", "-q", "develop")
        self.write("docs/c.md", "elsewhere\n")
        other = self.commit("docs: #4 elsewhere")
        self.git("switch", "-q", "feat/2-x")
        self.record(round_text(1, other))
        self.assertFails(f"commit {other} is not on the branch")

    def test_row_with_wrong_cell_count_fails(self) -> None:
        self.record(round_text(1, self.feature(), TABLE + "| R1-1 | P2 | spec | x |\n", verdict="pass with remarks"))
        self.assertFails("has 4 cells, the header 7")

    def test_table_without_severity_and_status_fails(self) -> None:
        self.record(round_text(1, self.feature(), "| ID | Finding |\n|---|---|\n| R1-1 | x |\n", verdict="pass with remarks"))
        self.assertFails("needs the columns Severity and Status")

    def test_escaped_pipe_stays_in_its_cell(self) -> None:
        self.record(round_text(1, self.feature(), TABLE + "| R1-1 | P3 | spec | x.py | – | uses `a \\| b` | deferred: #12 |\n"))
        self.assertPasses()

    def test_each_new_spec_directory_is_checked(self) -> None:
        self.record(round_text(1, self.feature()))
        self.write("specs/003-y/spec.md", "spec\n")
        self.commit("feat: #2 second spec")
        self.assertFails("specs/003-y/review.md: missing")

    def test_skipped_target_and_checked_sync_branch(self) -> None:
        self.feature()
        self.assertIn("skipped (target main)", self.assertPasses("--target-branch", "main"))
        result = self.run_check("--head-branch", "sync/1-x")  # checked like any head (issue #96)
        self.assertEqual(result.returncode, 1)
        self.assertNotIn("skipped", result.stdout)

    # --- ADR-0064: the sync pull request from core ---

    def sync_commit(self, *extra: str, tag: str = "v0.2.0") -> None:
        self.git("switch", "-q", "-c", "sync/57-core-v0.2.0", "develop")
        files = {"scripts/ci/check_commits.py": "a" * 64}
        self.write(".factory/manifest.json", json.dumps({"schema": 1, "core": {"tag": tag, "commit": "0" * 40},
                                                         "files": files}) + "\n")
        self.write(".factory/factory.lock", json.dumps({"schema": 1, "core": {
            "repository": "o/ai-factory-core", "tag": tag, "commit": "0" * 40}}) + "\n")
        for rel in ("scripts/ci/check_commits.py", ".claude/skills/speckit-plan/SKILL.md", *extra):
            self.write(rel, "v2\n")
        self.commit("chore: #57 sync ai-factory-core v0.2.0")

    def test_exempt_sync_pull_request_is_skipped(self) -> None:
        self.sync_commit()
        out = self.assertPasses("--head-branch", "sync/57-core-v0.2.0")
        self.assertIn("skipped (sync pull request from core, ADR-0064)", out)

    def test_sync_pull_request_with_an_extra_file_is_checked(self) -> None:
        self.sync_commit("src/app.py")
        result = self.run_check("--head-branch", "sync/57-core-v0.2.0")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertNotIn("skipped", result.stdout)

    def test_sync_pull_request_with_another_lock_tag_is_checked(self) -> None:
        self.sync_commit(tag="v0.3.0")
        self.assertEqual(self.run_check("--head-branch", "sync/57-core-v0.2.0").returncode, 1)

    def test_copy_without_a_helper_exempts_nothing(self) -> None:
        # R2-5: product CI copies the merge base's helper next to the check; none there, none exempt
        self.sync_commit()
        with tempfile.TemporaryDirectory() as temp:
            alone = Path(temp) / CHECK.name
            alone.write_text(CHECK.read_text(encoding="utf-8"), encoding="utf-8")
            rules = CHECK.parent / "process_rules.py"  # product CI copies it from the head (ADR-0065)
            (Path(temp) / rules.name).write_text(rules.read_text(encoding="utf-8"), encoding="utf-8")
            result = subprocess.run([sys.executable, str(alone), "--base", "develop", "--head-branch",
                                     "sync/57-core-v0.2.0"], cwd=self.root, capture_output=True, text=True,
                                    env={k: v for k, v in os.environ.items() if k != "PR_BODY"})
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertNotIn("skipped", result.stdout)

    def test_exempt_change_on_another_head_is_checked(self) -> None:
        self.sync_commit()
        self.assertEqual(self.run_check("--head-branch", "sync/57-x").returncode, 1)

    # --- ADR-0041: statuses of the last round ---

    def test_open_p2_in_the_last_round_fails(self) -> None:
        self.record(round_text(1, self.feature(), TABLE + row("R1-1", "P2", "open")))
        self.assertFails("R1-1: open P2 finding (fix it, defer it")

    def test_open_p3_in_the_last_round_fails(self) -> None:
        """FR-48, ADR-0076 (spec 373): no finding stays open, a P3 included (spec 373 US2)."""
        self.record(round_text(1, self.feature(), TABLE + row("R1-1", "P2", "deferred: #12") + row("R1-2", "P3", "open")))
        self.assertFails("R1-2: open P3 finding (fix it, defer it to an issue (deferred: #<issue>) or record an "
                         "override; no finding stays open")

    def test_deferred_or_overridden_p3_and_deferred_p2_pass(self) -> None:
        self.record(round_text(1, self.feature(), TABLE + row("R1-1", "P2", "deferred: #12")
                               + row("R1-2", "P3", "deferred: #12") + row("R1-3", "P3", "overridden: nie dotyczy")))
        self.assertPasses()

    def test_open_p3_of_an_earlier_round_is_not_refused(self) -> None:
        """Only the last round decides for P2 and P3, as before (spec 373 US2 scenario 3)."""
        self.two_rounds(TABLE + row("R1-1", "P3", "open"))
        self.assertPasses()

    def test_deferred_p1_fails(self) -> None:
        self.record(round_text(1, self.feature(), TABLE + row("R1-1", "P1", "deferred: #12")))
        self.assertFails("R1-1: a P1 finding cannot be deferred")

    def test_blocked_last_round_with_every_blocking_finding_overridden_passes(self) -> None:
        self.record(round_text(1, self.feature(), TABLE + row("R1-1", "P1", "overridden: świadomie, poprawka w #9")
                               + row("R1-2", "P3", "deferred: #12")))
        self.assertPasses()

    def test_record_of_spec_061_fails(self) -> None:
        """#71: a last round blocked, its P1 `fixed in` a commit that changes only review.md (#74)."""
        sha = self.feature()
        self.record(round_text(1, sha, TABLE + row("R1-1", "P1", "open")))
        only_record = self.git("rev-parse", "--short", "HEAD")
        self.record(round_text(1, sha, TABLE + row("R1-1", "P1", f"fixed in {only_record}")))
        stderr = self.assertFails("R1-1: 'fixed in")
        self.assertIn("the last round is blocked; every P0 in it must be overridden", stderr)

    # --- ADR-0041: rounds ---

    def test_fixed_in_a_code_commit_in_an_earlier_round_passes(self) -> None:
        self.two_rounds(TABLE + row("R1-1", "P1", "fixed in {fix}"))
        self.assertPasses()

    def test_fixed_in_a_record_only_commit_fails(self) -> None:
        sha1 = self.feature()
        record_only = self.record(round_text(1, sha1, TABLE + row("R1-1", "P1", "open")))
        self.write("scripts/x.py", "print(2)\n")
        sha2 = self.commit("fix: #2 x")
        self.record(round_text(1, sha1, TABLE + row("R1-1", "P1", f"fixed in {record_only}")) + round_text(2, sha2))
        self.assertFails(f"R1-1: fixed in {record_only}: the commit changes only specs/002-x/review.md")

    def test_fixed_in_an_unknown_or_earlier_commit_fails(self) -> None:
        sha1 = self.feature()
        self.write("scripts/x.py", "print(2)\n")
        sha2 = self.commit("fix: #2 x")
        seed = self.git("rev-parse", "--short", "develop")
        self.record(round_text(1, sha1, TABLE + row("R1-1", "P1", f"fixed in {seed}") + row("R1-2", "P1", "fixed in abcdef9"))
                    + round_text(2, sha2))
        stderr = self.assertFails(f"R1-1: fixed in {seed}: commit does not come after the reviewed {sha1}")
        self.assertIn("R1-2: fixed in abcdef9: commit not found", stderr)

    def test_fixed_in_a_merge_or_a_commit_off_the_branch_fails(self) -> None:
        sha1 = self.feature()
        self.git("switch", "-q", "develop")
        self.write("docs/b.md", "from develop\n")
        off = self.commit("docs: #3 other")
        self.git("switch", "-q", "feat/2-x")
        self.git("merge", "-q", "--no-edit", "develop")
        merge = self.git("rev-parse", "--short", "HEAD")
        self.git("switch", "-q", "develop")
        self.write("docs/c.md", "never merged\n")
        unreachable = self.commit("docs: #4 elsewhere")
        self.git("switch", "-q", "feat/2-x")
        self.write("scripts/x.py", "print(2)\n")
        sha2 = self.commit("fix: #2 x")
        self.record(round_text(1, sha1, TABLE + row("R1-1", "P1", f"fixed in {merge}") + row("R1-2", "P1", f"fixed in {off}")
                               + row("R1-3", "P1", f"fixed in {unreachable}")) + round_text(2, sha2))
        stderr = self.assertFails(f"R1-1: fixed in {merge}: a merge commit fixes nothing")
        self.assertIn(f"R1-2: fixed in {off}: commit does not come after the reviewed", stderr)
        self.assertIn(f"R1-3: fixed in {unreachable}: commit is not on the branch", stderr)

    def test_unknown_or_empty_axes_fail(self) -> None:
        sha = self.feature()
        self.record(round_text(1, sha, axes="spec, standards, standrads"))
        self.assertFails("'Axes:' must list axes of spec, standards, contract, data, ui; unknown: standrads")
        self.record(round_text(1, sha, axes=""))
        self.assertFails("'Axes:' must list axes of spec, standards, contract, data, ui; it is empty")

    def test_open_p1_in_an_earlier_round_fails(self) -> None:
        """A second round that drops an open P0/P1 instead of carrying it (lens A, T3)."""
        self.two_rounds(TABLE + row("R1-1", "P0", "open"))
        self.assertFails("round 1: R1-1: open P0 in an earlier round")

    def test_carried_finding(self) -> None:
        self.two_rounds(TABLE + row("R1-1", "P2", "carried: R2-1"), TABLE + row("R2-1", "P2", "deferred: #12"))
        self.assertPasses()

    def test_carried_to_a_missing_or_lower_row_fails(self) -> None:
        self.two_rounds(TABLE + row("R1-1", "P1", "carried: R2-9") + row("R1-2", "P1", "carried: R2-1"),
                        TABLE + row("R2-1", "P2", "deferred: #12"))
        stderr = self.assertFails("R1-1: carried to R2-9, which round 2 does not have")
        self.assertIn("R1-2: carried to R2-1 with the lower severity P2", stderr)

    def test_carried_or_fixed_in_the_last_round_fails(self) -> None:
        self.record(round_text(1, self.feature(), TABLE + row("R1-1", "P2", "carried: R2-1")))
        self.assertFails("R1-1: 'carried: R2-1' in the last round")

    def test_numbering_and_repeated_sha_fail(self) -> None:
        sha = self.feature()
        self.record(round_text(1, sha) + round_text(3, sha))
        stderr = self.assertFails("rounds are numbered [1, 3], expected 1..2 in order")
        self.assertIn("two rounds review the same SHA", stderr)

    def test_round_lines(self) -> None:
        sha = self.feature()
        text = round_text(1, sha).replace("Axes: spec, standards\n", "").replace("subagent, claude-opus-5-5", "parallel")
        self.record(text.replace("Verdict: pass", "Verdict: approved"))
        stderr = self.assertFails("round 1: no 'Axes:' line")
        self.assertIn("round 1: no 'Reviewers: <subagent|sequential>, <model>' line", stderr)
        self.assertIn("'Verdict:' is 'approved'", stderr)

    def test_verdict_must_match_the_findings(self) -> None:
        self.record(round_text(1, self.feature(), TABLE + row("R1-1", "P1", "overridden: ok"), verdict="pass"))
        self.assertFails("'Verdict: pass' does not match its findings (blocked)")

    def test_a_fourth_round_needs_escalation(self) -> None:
        shas = [self.feature()]
        for n in range(2, 5):
            self.write("scripts/x.py", f"print({n})\n")
            shas.append(self.commit(f"fix: #2 round {n}"))
        text = "".join(round_text(n + 1, s) for n, s in enumerate(shas))
        self.record(text)
        self.assertFails("round 4: round 4 needs 'Escalated:")
        self.record(text.replace("## Round 4 – 2026-12-02 – " + f"`{shas[3]}`\n\n",
                                 "## Round 4 – 2026-12-02 – " + f"`{shas[3]}`\n\nEscalated: zgoda na rundę 4\n\nScope: narrow\n\n"))
        self.assertPasses()

    # --- ADR-0056: narrow rounds after the third, one escalation for rounds 4 and 5, bug: ---

    def long_review(self, count: int, last: str = "No findings.\n", *, escalated: tuple[int, ...] = (4,),
                    narrow: tuple[int, ...] | None = None, scope: str = "narrow") -> str:
        """`count` rounds on `count` commits; `escalated` and `narrow` name the rounds with those lines."""
        shas = [self.feature()]
        for n in range(2, count + 1):
            self.write("scripts/x.py", f"print({n})\n")
            shas.append(self.commit(f"fix: #2 round {n}"))
        narrow = tuple(range(4, count + 1)) if narrow is None else narrow
        text = ""
        for n, sha in enumerate(shas, start=1):
            extra = (f"Escalated: zgoda na rundy 4–5\n\n" if n in escalated else "") + (f"Scope: {scope}\n\n" if n in narrow else "")
            text += round_text(n, sha, last if n == count else "No findings.\n", extra=extra)
        self.record(text)
        return shas[-1]

    def test_round_5_passes_on_the_escalation_of_round_4(self) -> None:
        self.long_review(5)
        self.assertPasses()

    def test_round_6_needs_its_own_escalation(self) -> None:
        self.long_review(6)
        self.assertFails("round 6: round 6 needs its own 'Escalated:")

    def test_round_6_with_its_own_escalation_passes(self) -> None:
        self.long_review(6, escalated=(4, 6))
        self.assertPasses()

    def test_round_4_without_escalation_fails_even_when_round_5_has_one(self) -> None:
        self.long_review(5, escalated=(5,))
        self.assertFails("round 4: round 4 needs 'Escalated:")

    def test_a_round_after_the_third_needs_scope_narrow(self) -> None:
        self.long_review(5, narrow=(4,))
        self.assertFails("round 5: a round after the third needs 'Scope: narrow'")

    def test_scope_other_than_narrow_fails(self) -> None:
        self.long_review(4, scope="full")
        self.assertFails("round 4: a round after the third needs 'Scope: narrow'")

    def test_narrow_round_p2_must_be_deferred(self) -> None:
        self.long_review(4, TABLE + row("R4-1", "P2", "open"))
        stderr = self.assertFails("round 4: R4-1: a P2 finding after round 3 must be 'deferred: #<issue>'")
        self.assertNotIn("fix it", stderr)

    def test_narrow_round_deferred_p2_and_p3_pass(self) -> None:
        self.long_review(4, TABLE + row("R4-1", "P2", "deferred: #12") + row("R4-2", "P3", "deferred: #12"))
        self.assertPasses()

    def test_narrow_round_open_p3_fails(self) -> None:
        self.long_review(4, TABLE + row("R4-1", "P3", "open"))
        stderr = self.assertFails("round 4: R4-1: a P3 finding after round 3 must be 'deferred: #<issue>', "
                                  "not fixed in this pull request nor left open")
        self.assertNotIn("open P3 finding", stderr)

    def test_narrow_round_p2_carried_to_the_next_round_fails(self) -> None:
        shas = [self.feature()]
        for n in range(2, 6):
            self.write("scripts/x.py", f"print({n})\n")
            shas.append(self.commit(f"fix: #2 round {n}"))
        text = "".join(round_text(n, s) for n, s in enumerate(shas[:3], start=1))
        text += round_text(4, shas[3], TABLE + row("R4-1", "P2", "carried: R5-1"),
                           extra="Escalated: tak, rundy 4–5\n\nScope: narrow\n\n")
        text += round_text(5, shas[4], TABLE + row("R5-1", "P2", "deferred: #12"), extra="Scope: narrow\n\n")
        self.record(text)
        self.assertFails("round 4: R4-1: a P2 finding after round 3 must be 'deferred: #<issue>'")

    def test_narrow_round_p3_overridden_fails(self) -> None:
        self.long_review(4, TABLE + row("R4-1", "P3", "overridden: drobiazg"))
        self.assertFails("round 4: R4-1: a P3 finding after round 3 must be 'deferred: #<issue>', not fixed")

    def test_bug_on_a_p1_resolves_a_blocked_last_round(self) -> None:
        self.record(round_text(1, self.feature(), TABLE + row("R1-1", "P1", "bug: #31: naprawimy w osobnym zgłoszeniu")
                               + row("R1-2", "P0", "overridden: świadomie")))
        self.assertPasses()

    def test_bug_on_a_p2_fails(self) -> None:
        self.record(round_text(1, self.feature(), TABLE + row("R1-1", "P2", "bug: #31: osobno")))
        self.assertFails("R1-1: a bug: status is only for a P1 finding (ADR-0056)")

    def test_bug_on_a_p0_fails(self) -> None:
        self.record(round_text(1, self.feature(), TABLE + row("R1-1", "P0", "bug: #31: osobno")))
        self.assertFails("R1-1: a bug: status is only for a P1 finding (ADR-0056)")

    def test_bug_without_an_issue_fails(self) -> None:
        self.record(round_text(1, self.feature(), TABLE + row("R1-1", "P1", "bug: osobne zgłoszenie")))
        self.assertFails("R1-1: 'bug:' names no issue")

    def test_bug_without_words_fails(self) -> None:
        sha = self.feature()
        self.record(round_text(1, sha, TABLE + row("R1-1", "P1", "bug: #31:")))
        self.assertFails("R1-1: 'bug: #31' has no words after the issue number")
        self.record(round_text(1, sha, TABLE + row("R1-1", "P1", "bug: #31")))
        self.assertFails("R1-1: 'bug: #31' has no words after the issue number")

    def test_bug_in_an_earlier_round_is_not_open(self) -> None:
        self.two_rounds(TABLE + row("R1-1", "P1", "bug: #31: osobno"))
        self.assertPasses()

    # --- ADR-0041: axes by file classes ---

    def classes(self) -> None:
        self.git("switch", "-q", "develop")
        self.write(".factory/file-classes.json", json.dumps({"schema": 1, "classes": {"ui": ["web/src/**"], "contract": []}}))
        self.commit("chore: #1 classes")
        self.git("switch", "-q", "feat/2-x")
        self.git("merge", "-q", "--no-edit", "develop")

    def test_an_axis_the_changed_files_require_must_run(self) -> None:
        self.classes()
        self.write("web/src/app/page.tsx", "x\n")
        sha = self.feature()
        self.record(round_text(1, sha))
        stderr = self.assertFails("no round ran the axes ui")
        self.assertIn("'Axes:' misses ui, which its delta requires", stderr)
        self.record(round_text(1, sha, axes="spec, standards, ui"))
        self.assertPasses()

    def test_a_delta_round_ignores_files_a_merge_of_the_base_brings(self) -> None:
        self.classes()
        sha1 = self.feature()
        self.git("switch", "-q", "develop")
        self.write("web/src/p.tsx", "from develop\n")
        self.commit("feat: #3 page")
        self.git("switch", "-q", "feat/2-x")
        self.git("merge", "-q", "--no-edit", "develop")
        self.write("scripts/x.py", "print(2)\n")
        sha2 = self.commit("fix: #2 x")
        self.record(round_text(1, sha1, TABLE + row("R1-1", "P1", f"fixed in {sha2}")) + round_text(2, sha2))
        self.assertPasses()

    def test_a_delta_round_needs_only_the_axes_of_its_delta(self) -> None:
        self.classes()
        self.write("web/src/app/page.tsx", "x\n")
        sha1 = self.feature()
        self.write("scripts/x.py", "print(2)\n")
        sha2 = self.commit("fix: #2 x")
        self.record(round_text(1, sha1, TABLE + row("R1-1", "P1", f"fixed in {sha2}"), axes="spec, standards, ui")
                    + round_text(2, sha2))
        self.assertPasses()


def cited(ident: str, severity: str, status: str, cites: str) -> str:
    return f"| {ident} | {severity} | standards | x.py:1 | {cites} | finding | {status} |\n"


class CitedRules(RecordRepo):
    """ADR-0058: a `GR-` ID in Cites must be a rule of the policies at the head (spec 188)."""

    def core_policies(self) -> None:
        self.write("policies/errors/POLICY.md", "# Errors\n\n### GR-ERR-001\n\n**must** – x\n\n### GR-ERR-002\n")

    def product_index(self) -> None:
        self.write(".factory/policies.md", "# Policies\n\n## errors 1.0.0\n\n### GR-ERR-001\n\n**must** – x\n")

    def cite(self, cites: str) -> None:
        self.record(round_text(1, self.feature(), TABLE + cited("R1-1", "P3", "deferred: #12", cites)))

    def test_adr_0058_unknown_core_rule_fails(self) -> None:
        self.core_policies()
        self.cite("GR-ERR-999")
        self.assertFails("round 1: R1-1: Cites GR-ERR-999, which no rule of policies/ defines (ADR-0058)")

    def test_adr_0058_known_core_rule_passes(self) -> None:
        self.core_policies()
        self.cite("GR-ERR-001")
        self.assertPasses()

    def test_several_values_in_one_cell_are_checked_per_rule(self) -> None:
        self.core_policies()
        sha = self.feature()
        self.record(round_text(1, sha, TABLE + cited("R1-1", "P3", "deferred: #12", "GR-ERR-001, ADR-0058")))
        self.assertPasses()
        self.record(round_text(1, sha, TABLE + cited("R1-1", "P3", "deferred: #12", "ADR-0058, GR-ERR-999")))
        self.assertFails("R1-1: Cites GR-ERR-999")

    def test_a_table_without_a_cites_column_has_nothing_to_check(self) -> None:
        self.core_policies()
        table = "| ID | Severity | Axis | Location | Finding | Status |\n|---|---|---|---|---|---|\n"
        self.record(round_text(1, self.feature(), table + "| R1-1 | P3 | standards | x.py:1 | breaks GR-ERR-999 | deferred: #12 |\n"))
        self.assertPasses()

    def test_unknown_rule_in_an_earlier_round_fails(self) -> None:
        self.core_policies()
        self.two_rounds(TABLE + cited("R1-1", "P1", "fixed in {fix}", "GR-ERR-999"))
        self.assertFails("round 1: R1-1: Cites GR-ERR-999, which no rule of policies/ defines")

    def test_product_index_defines_the_known_rules(self) -> None:
        self.product_index()
        sha = self.feature()
        self.record(round_text(1, sha, TABLE + cited("R1-1", "P3", "deferred: #12", "GR-ERR-003")))
        self.assertFails("R1-1: Cites GR-ERR-003, which no rule of .factory/policies.md defines (ADR-0058)")
        self.record(round_text(1, sha, TABLE + cited("R1-1", "P3", "deferred: #12", "GR-ERR-001")))
        self.assertPasses()

    def test_cited_rule_without_policies_names_factory_sync(self) -> None:
        self.cite("GR-ERR-001")
        self.assertFails("run factory sync")

    def test_no_rule_cited_without_policies_passes(self) -> None:
        self.cite("FR-30, ADR-0058")
        self.assertPasses()

    def test_malformed_rule_id_is_ignored(self) -> None:
        self.core_policies()
        self.cite("GR-ERR-1, GR-err-001")
        self.assertPasses()


class LeanPath(Repo):
    def change(self) -> str:
        self.write("docs/a.md", "b\n")
        return self.commit("docs: #2 change")

    def test_without_a_description_fails(self) -> None:
        self.change()
        self.assertFails("not given; CI passes it in the environment variable PR_BODY")

    def test_without_a_review_line_fails(self) -> None:
        self.change()
        self.assertFails("no line 'Review: round <n> at <sha>", body="Closes #2\n")

    def test_review_line_passes(self) -> None:
        sha = self.change()
        out = self.assertPasses(body=f"Closes #2\n\nReview: round 2 at {sha}, verdict pass with remarks\n")
        self.assertIn("lean path", out)

    def test_commit_after_the_reviewed_sha_fails(self) -> None:
        sha = self.change()
        self.write("docs/a.md", "c\n")
        self.commit("docs: #2 later")
        self.assertFails("changes docs/a.md; review the new HEAD", body=f"Review: round 1 at `{sha}`, verdict pass\n")

    def test_sha_not_on_the_branch_fails(self) -> None:
        self.change()
        self.assertFails("reviewed commit abcdef1 not found", body="Review: round 1 at abcdef1, verdict pass\n")

    def test_blocked_needs_every_blocking_finding_overridden(self) -> None:
        sha = self.change()
        line = f"\nReview: round 1 at {sha}, verdict blocked\n"
        self.assertFails("verdict blocked needs the findings table", body="nothing overridden: n/a" + line)
        self.assertFails("R1-2: P1 is not overridden",
                         body=TABLE + row("R1-1", "P1", "overridden: nie dotyczy") + row("R1-2", "P1", "open") + line)
        self.assertPasses(body=TABLE + row("R1-1", "P1", "overridden: nie dotyczy") + row("R1-2", "P3", "open") + line)
        self.assertFails("has 6 cells, the header 7",
                         body=TABLE + row("R1-1", "P1", "overridden: ok") + "| R1-2 | P1 | spec | x | a | open |\n" + line)

    def test_sha_off_the_branch_fails_and_a_merge_after_it_passes(self) -> None:
        sha = self.change()
        self.git("switch", "-q", "develop")
        self.write("docs/b.md", "from develop\n")
        other = self.commit("docs: #3 other")
        self.git("switch", "-q", "feat/2-x")
        self.assertFails(f"reviewed commit {other} is not on the branch", body=f"Review: round 1 at {other}, verdict pass\n")
        self.git("merge", "-q", "--no-edit", "develop")
        self.assertPasses(body=f"Review: round 1 at {sha}, verdict pass\n")

    def test_a_fourth_round_needs_escalation(self) -> None:
        sha = self.change()
        self.assertFails("round 4 needs 'Escalated:", body=f"Scope: narrow\n\nReview: round 4 at {sha}, verdict pass\n")
        self.assertFails("round 4 after the third needs 'Scope: narrow'",
                         body=f"Escalated: runda 4 za zgodą\n\nReview: round 4 at {sha}, verdict pass\n")
        self.assertPasses(body=f"Escalated: runda 4 za zgodą\n\nScope: narrow\n\nReview: round 4 at {sha}, verdict pass\n")

    def test_round_5_needs_no_new_escalation_and_round_6_does(self) -> None:
        sha = self.change()
        self.assertPasses(body=f"Scope: narrow\n\nReview: round 5 at {sha}, verdict pass\n")
        self.assertFails("round 6 needs its own 'Escalated:", body=f"Scope: narrow\n\nReview: round 6 at {sha}, verdict pass\n")

    def test_blocked_passes_with_a_p1_moved_to_a_bug(self) -> None:
        sha = self.change()
        line = f"\nReview: round 1 at {sha}, verdict blocked\n"
        self.assertPasses(body=TABLE + row("R1-1", "P1", "bug: #31: osobno") + line)
        self.assertFails("R1-1: a bug: status is only for a P1 finding", body=TABLE + row("R1-1", "P0", "bug: #31: osobno") + line)

    def test_unknown_rule_in_the_description_table_fails_whatever_the_verdict(self) -> None:
        self.write("policies/errors/POLICY.md", "### GR-ERR-001\n")
        sha = self.change()
        for verdict in ("pass", "pass with remarks", "blocked"):
            with self.subTest(verdict=verdict):
                line = f"\nReview: round 1 at {sha}, verdict {verdict}\n"
                self.assertFails("pull request description: R1-1: Cites GR-ERR-999, which no rule of policies/ defines",
                                 body=TABLE + cited("R1-1", "P1", "overridden: tak", "GR-ERR-999") + line)
                self.assertPasses(body=TABLE + cited("R1-1", "P1", "overridden: tak", "GR-ERR-001") + line)


class OpenBlocking(unittest.TestCase):
    def setUp(self) -> None:
        sys.path.insert(0, str(CHECK.parent))
        self.addCleanup(sys.path.remove, str(CHECK.parent))
        import check_review_record
        self.rules = check_review_record

    def test_with_ids(self) -> None:
        body = (TABLE + "| R1-1 | P1 | spec | a | FR-01 | x | open |\n| R1-2 | P3 | spec | b | – | y | open |\n").splitlines()
        self.assertEqual(self.rules.open_blocking(body), ["R1-1"])

    def test_without_an_id_column(self) -> None:
        body = ["| Severity | Location | Status |", "|---|---|---|", "| P0 | a.py:1 | open |", "| P1 | b.py:2 | fixed in abc1234 |"]
        self.assertEqual(self.rules.open_blocking(body), ["P0 | a.py:1 | open"])

    def test_no_table(self) -> None:
        self.assertEqual(self.rules.open_blocking(["No findings."]), [])

    def test_globs(self) -> None:
        match = self.rules.glob_regex
        self.assertTrue(match("web/src/**").match("web/src/a/b.tsx"))
        self.assertTrue(match("contracts/**").match("contracts/openapi.yaml"))
        self.assertTrue(match("docs/data-model.md").match("docs/data-model.md"))
        self.assertFalse(match("design/*").match("design/a/b.md"))
        self.assertTrue(match("**/e2e/*.ts").match("e2e/a.ts"))


class ResolvedMerges(RecordRepo):
    """ADR-0071: a merge of the base after the last round needs a round only when it is not git's own merge."""

    def reviewed_then_develop_moves(self, develop_text: str) -> str:
        sha = self.feature()
        self.record(round_text(1, sha))
        self.git("switch", "-q", "develop")
        self.write("scripts/x.py", develop_text)
        self.commit("chore: #3 develop changes x.py")
        self.git("switch", "-q", "feat/2-x")
        return sha

    def test_clean_merge_passes(self) -> None:
        self.reviewed_then_develop_moves("print(1)\n")  # the same content: no conflict
        self.git("merge", "-q", "--no-edit", "develop")
        self.assertPasses()

    def test_merge_with_a_resolved_conflict_fails(self) -> None:
        self.reviewed_then_develop_moves("print(3)\n")
        subprocess.run(["git", "merge", "-q", "--no-edit", "develop"], cwd=self.root, env=ENV, capture_output=True)
        self.write("scripts/x.py", "print(1)\nprint(3)\n")
        merge = self.commit("Merge develop into feat/2-x")
        self.assertFails(f"merge {merge} after the reviewed")
        self.assertIn("resolves conflicts", self.run_check().stderr)

    def test_clean_merge_with_an_edit_fails(self) -> None:
        self.reviewed_then_develop_moves("print(1)\n")
        self.git("merge", "-q", "--no-commit", "develop")
        self.write("docs/a.md", "edited in the merge\n")
        self.git("add", "-A")
        self.git("commit", "-q", "--no-edit")
        self.assertFails("changes content beyond git's own merge")

    def test_octopus_merge_fails(self) -> None:
        self.reviewed_then_develop_moves("print(1)\n")
        tip = self.git("rev-parse", "develop")
        self.git("switch", "-q", "-c", "other", "develop~1")
        self.write("docs/c.md", "other\n")
        self.commit("docs: #4 other")
        self.git("switch", "-q", "develop")
        self.git("merge", "-q", "--no-edit", "other")  # both heads end up on the base
        self.git("switch", "-q", "feat/2-x")
        self.git("merge", "-q", "--no-edit", tip, "other")
        self.assertFails("merges 3 parents")

    def test_a_merge_that_cannot_be_re_merged_fails(self) -> None:
        self.reviewed_then_develop_moves("print(1)\n")
        self.git("merge", "-q", "--no-edit", "develop")
        fake_dir = tempfile.TemporaryDirectory()
        self.addCleanup(fake_dir.cleanup)
        fake = Path(fake_dir.name)
        real = shutil.which("git")
        (fake / "git").write_text(f'#!/bin/sh\ncase " $* " in *" merge-tree "*) exit 128;; esac\nexec "{real}" "$@"\n',
                                 encoding="utf-8")
        (fake / "git").chmod(0o755)
        self.assertFails("cannot be re-merged to verify it", path=fake)

    def test_a_register_merge_the_driver_resolves_passes(self) -> None:  # #360
        self.register_merge()
        self.assertPasses()

    def test_a_register_merge_passes_with_the_check_run_from_a_copy(self) -> None:  # #554
        """The managed review.yml runs the check from a copy in $RUNNER_TEMP; the driver is the checked repository's."""
        self.register_merge()
        copy_dir = tempfile.TemporaryDirectory()
        self.addCleanup(copy_dir.cleanup)
        checks = Path(copy_dir.name) / "checks"
        checks.mkdir()
        for name in ("check_review_record.py", "record_rules.py", "process_rules.py"):  # as review.yml copies them
            shutil.copy(CHECK.parent / name, checks / name)
        self.assertPasses(check=checks / "check_review_record.py")

    def test_a_register_merge_without_the_driver_in_the_repository_fails(self) -> None:  # #554
        self.register_merge(driver=False)
        self.assertIn("resolves conflicts", self.assertFails("after the reviewed"))

    def test_an_id_list_union_the_driver_resolves_passes(self) -> None:  # spec 693 AC US1/4, ADR-0120
        self.register_merge(lists=True)
        self.assertIn("| T-01 | planned | E1, E2, E3 |", (self.root / "docs/roadmap.md").read_text(encoding="utf-8"))
        self.assertPasses()

    def register_merge(self, *, driver: bool = True, lists: bool = False) -> None:
        """A merge of develop after the reviewed commit that is clean only with the register driver; the
        repository carries the driver at scripts/merge_registers.py, as core and every product do. With
        `lists`, both sides add an ID to the same ID-list cell instead of adding rows (ADR-0120)."""
        table = "# Roadmap\n\n| ID | State | After |\n|---|---|---|\n| T-01 | planned | E1 |\n"
        ours, theirs = (table.replace("| E1 |", "| E1, E2 |"), table.replace("| E1 |", "| E1, E3 |")) if lists \
            else (table + "| T-02 | planned | – |\n", table + "| T-03 | planned | – |\n")
        self.git("switch", "-q", "develop")
        self.write(".gitattributes", "docs/roadmap.md merge=register\n")
        self.write("docs/roadmap.md", table)
        if driver:
            self.write("scripts/merge_registers.py", DRIVER.read_text(encoding="utf-8"))
        self.commit("chore: #3 roadmap")
        self.git("switch", "-q", "feat/2-x")
        self.git("merge", "-q", "--ff-only", "develop")
        self.write("docs/roadmap.md", ours)
        sha = self.feature()
        self.record(round_text(1, sha))
        self.git("switch", "-q", "develop")
        self.write("docs/roadmap.md", theirs)
        self.commit("chore: #3 another row")
        self.git("switch", "-q", "feat/2-x")
        self.git("-c", f"merge.register.driver={sys.executable} '{DRIVER}' %O %A %B %P", "merge", "-q", "--no-edit", "develop")

    def test_a_base_merge_round_after_the_resolution_passes(self) -> None:
        sha = self.reviewed_then_develop_moves("print(3)\n")
        subprocess.run(["git", "merge", "-q", "--no-edit", "develop"], cwd=self.root, env=ENV, capture_output=True)
        self.write("scripts/x.py", "print(1)\nprint(3)\n")
        merge = self.commit("Merge develop into feat/2-x")
        self.record(round_text(1, sha) + round_text(2, merge, extra="Kind: technical – base merge: conflict in x.py\n\nScope: narrow\n\n"))
        self.assertPasses()


class TechnicalRounds(RecordRepo):
    """ADR-0071: technical rounds are narrow, follow a round that did not block and stay outside the limit."""

    KIND = "Kind: technical – ci: the lint fix\n\nScope: narrow\n\n"

    def review(self, kinds: dict[int, str], *, count: int, last: str = "No findings.\n",
               verdicts: dict[int, str] | None = None, escalated: tuple[int, ...] = ()) -> None:
        """`count` rounds on `count` commits; `kinds` gives the extra lines of the technical rounds."""
        shas = [self.feature()]
        for n in range(2, count + 1):
            self.write("scripts/x.py", f"print({n})\n")
            shas.append(self.commit(f"fix: #2 round {n}"))
        text = ""
        for n, sha in enumerate(shas, start=1):
            extra = ("Escalated: zgoda na kolejną rundę techniczną\n\n" if n in escalated else "") + kinds.get(n, "")
            findings = last if n == count else "No findings.\n"
            text += round_text(n, sha, findings, verdict=(verdicts or {}).get(n), extra=extra)
        self.record(text)

    def test_technical_round_4_needs_no_escalation(self) -> None:
        self.review({4: self.KIND}, count=4)
        self.assertPasses()

    def test_two_technical_rounds_pass_and_a_third_needs_escalation(self) -> None:
        kinds = {4: self.KIND, 5: self.KIND, 6: self.KIND}
        self.review(kinds, count=6)
        self.assertFails("round 6: technical round 3 needs its own 'Escalated:")
        self.review(kinds, count=6, escalated=(6,))
        self.assertPasses()

    def test_technical_round_after_a_blocked_round_fails(self) -> None:
        self.review({2: self.KIND}, count=2, verdicts={1: "blocked"})
        self.assertFails("round 2: a technical round cannot follow a blocked round")

    def test_technical_round_1_fails(self) -> None:
        self.review({1: self.KIND}, count=1)
        self.assertFails("round 1: a technical round cannot be round 1")

    def test_technical_round_needs_scope_narrow(self) -> None:
        self.review({2: "Kind: technical – ci: the lint fix\n\n"}, count=2)
        self.assertFails("round 2: a technical round needs 'Scope: narrow'")

    def test_malformed_kind_fails(self) -> None:
        self.review({2: "Kind: technical – flaky: retry\n\nScope: narrow\n\n"}, count=2)
        self.assertFails("round 2: 'Kind:' must read 'Kind: technical – <ci|base merge>: <one sentence>'")
        self.review({2: "Kind: technical – ci:\n\nScope: narrow\n\n"}, count=2)
        self.assertFails("round 2: 'Kind:' must read 'Kind: technical – <ci|base merge>: <one sentence>'")

    def test_base_merge_round_with_an_own_commit_fails(self) -> None:
        self.review({2: "Kind: technical – base merge: conflict in x.py\n\nScope: narrow\n\n"}, count=2)
        self.assertFails("round 2: a base merge round has commit")

    def test_technical_rounds_do_not_count_toward_the_limit(self) -> None:
        # review rounds 1, 2, technical 3 and 4, review round 5 is the third review round: no escalation, not narrow
        self.review({3: self.KIND, 4: self.KIND}, count=5)
        self.assertPasses()

    def test_review_round_after_a_technical_one_is_counted_apart(self) -> None:
        # rounds 1-3 review, 4 technical, 5 review = the fourth review round: needs Escalated and Scope: narrow
        self.review({4: self.KIND, 5: "Scope: narrow\n\n"}, count=5)
        self.assertFails("round 5: review round 4 needs 'Escalated:")
        self.review({4: self.KIND, 5: "Scope: narrow\n\n"}, count=5, escalated=(5,))
        self.assertPasses()

    def test_technical_round_p2_must_be_deferred(self) -> None:
        self.review({2: self.KIND}, count=2, last=TABLE + row("R2-1", "P2", "open"))
        self.assertFails("round 2: R2-1: a P2 finding in a technical round must be 'deferred: #<issue>'")


class LeanResolvedMerge(Repo):
    """ADR-0071 on the lean path: a resolved merge after the reviewed SHA needs a new review."""

    def test_resolved_merge_after_the_review_line_fails(self) -> None:
        self.write("docs/a.md", "b\n")
        sha = self.commit("docs: #2 change")
        self.git("switch", "-q", "develop")
        self.write("docs/a.md", "c\n")
        self.commit("docs: #3 other")
        self.git("switch", "-q", "feat/2-x")
        subprocess.run(["git", "merge", "-q", "--no-edit", "develop"], cwd=self.root, env=ENV, capture_output=True)
        self.write("docs/a.md", "b\nc\n")
        merge = self.commit("Merge develop into feat/2-x")
        self.assertFails(f"merge {merge} after the reviewed {sha} resolves conflicts",
                         body=f"Review: round 1 at {sha}, verdict pass\n")
        self.assertPasses(body=f"Review: round 2 at {merge}, verdict pass\n")


if __name__ == "__main__":
    unittest.main()
