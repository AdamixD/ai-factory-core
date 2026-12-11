"""The managed workflow tracker-sync and "no Jira from CI and the merge train" (spec 424 FR-014 to FR-016; ADR-0078).

Reads stacks/common/managed/tracker-sync.yml as text (no YAML package in the standard library),
runs its mode step in a shell with a stub bot, and greps CI, the merge train and the other managed
workflows for any call to Jira. Core runs a copy of the managed workflow (spec 480) that `factory sync`
generates from the profile key `managed-copies:` and `factory sync --check` keeps equal to its source
(spec 507, ADR-0098): the copy is the one file of core's workflows that the guard skips, by its path.

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

from test_core_sync_job import job, run_block, steps

ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = ROOT / "stacks/common/managed/tracker-sync.yml"
CORE_COPY = ROOT / ".github/workflows/tracker-sync.yml"  # core's own run of the bot (spec 480)
STACK = ROOT / "stacks/common/stack.yaml"
PROFILE = ROOT / ".factory/factory.yaml"
CHECKOUT = "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1"


class Workflow(unittest.TestCase):
    text = WORKFLOW.read_text(encoding="utf-8")

    def test_triggers(self) -> None:
        on = self.text[self.text.index("\non:\n"):self.text.index("\npermissions:")]
        self.assertIn("  push:\n    branches: [develop, main]\n", on)
        self.assertIn('    - cron: "17 6-16 * * 1-5"', on)
        # ADR-0109: the claim and the pull request reach Jira within a run of the event
        self.assertIn("  issues:\n    types: [opened, assigned, unassigned, closed, reopened]\n", on)
        self.assertIn("  pull_request:\n    types: [opened, reopened, ready_for_review, closed]\n", on)
        self.assertNotIn("pull_request_target", on)
        dispatch = on[on.index("  workflow_dispatch:"):]
        self.assertIn("options: [bootstrap, project, full]", dispatch)
        self.assertIn("default: bootstrap", dispatch)
        self.assertRegex(dispatch, r"dry-run:\n(?:        .*\n)*        type: boolean\n        default: false")

    def test_least_permissions_and_one_concurrency_group(self) -> None:
        self.assertIn("\npermissions:\n  contents: read\n", self.text)
        # the one writer is job Jira (ADR-0109): the profile and the relay never wait behind a bot run, and a
        # relay never takes the place of a pending bot run in the group
        self.assertIn("    concurrency:\n      group: tracker-sync\n      cancel-in-progress: false\n", job(WORKFLOW, "jira"))
        self.assertEqual(self.text.count("concurrency:"), 1)
        self.assertNotIn("\nconcurrency:", self.text)
        self.assertNotIn("permissions:", job(WORKFLOW, "profile"))
        # the Jira job reads pull requests (spec 429) and writes issues, the intake gate's only write to GitHub
        # (spec 435); the relay may only dispatch (ADR-0109); never contents, so nothing can commit
        self.assertIn("    permissions:\n      contents: read\n      issues: write   # the intake gate (core spec 435)\n"
                      "      pull-requests: read\n", job(WORKFLOW, "jira"))
        self.assertIn("    permissions:\n      contents: read\n      actions: write   ", job(WORKFLOW, "relay"))
        self.assertEqual(self.text.count("permissions:"), 3)
        self.assertEqual(re.findall(r"(?m)^ *([a-z-]+): write\b", self.text), ["issues", "actions"])
        self.assertNotIn("pull_request_target", self.text.split("\non:\n", 1)[1])  # ADR-0080, ADR-0109

    def test_profile_job_has_no_secret_and_no_environment(self) -> None:
        profile = job(WORKFLOW, "profile")
        self.assertNotIn("secrets.", profile)
        self.assertNotIn("vars.", profile)
        self.assertNotIn("environment:", profile)
        self.assertIn("python3 scripts/tracker_sync.py --print-tracker", profile)
        self.assertIn("tracker: ${{ steps.read.outputs.tracker }}", profile)
        # a pull request's checkout never runs here: on pull_request only the relay runs (ADR-0109)
        self.assertIn("    if: github.event_name != 'pull_request'\n", profile)

    def test_profile_step_output_and_message(self) -> None:
        run = run_block(steps(job(WORKFLOW, "profile"))[1])
        for tracker, message in (("none", "the overlay is off, job Jira is skipped and nothing calls Jira"),
                                 ("jira", "job Jira runs")):
            with self.subTest(tracker=tracker), tempfile.TemporaryDirectory() as tmp:
                stub = Path(tmp, "scripts")
                stub.mkdir()
                (stub / "tracker_sync.py").write_text(f"print({tracker!r})\n", encoding="utf-8")
                output = Path(tmp, "output")
                env = {**os.environ, "GITHUB_OUTPUT": str(output)}
                result = subprocess.run(["bash", "-c", run], cwd=tmp, env=env, capture_output=True, text=True, check=False)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(output.read_text(encoding="utf-8"), f"tracker={tracker}\n")
                self.assertIn(f"external-tracker: {tracker} – {message}", result.stdout)

    def test_jira_job_only_with_the_overlay(self) -> None:
        jira = job(WORKFLOW, "jira")
        self.assertIn("    needs: profile\n", jira)
        # never on a pull request's event: the token runs only develop's and main's code (ADR-0109)
        self.assertIn("    if: needs.profile.outputs.tracker == 'jira' && github.event_name != 'pull_request'\n", jira)
        self.assertIn("    environment: jira\n", jira)
        self.assertIn("JIRA_TOKEN: ${{ secrets.JIRA_TOKEN }}", jira)
        self.assertIn("JIRA_USER: ${{ vars.JIRA_USER }}", jira)
        self.assertIn("GITHUB_TOKEN: ${{ github.token }}", jira)
        self.assertEqual(self.text.count("secrets."), 1)
        self.assertEqual(self.text.count("environment:"), 1)

    def test_full_history_and_the_report_artifact(self) -> None:
        jira = steps(job(WORKFLOW, "jira"))
        self.assertIn("fetch-depth: 0", jira[0])
        self.assertNotIn("fetch-depth", job(WORKFLOW, "profile"))
        upload = jira[2]
        self.assertIn("if: always()", upload)
        self.assertIn("actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9", upload)
        self.assertIn("name: tracker-sync-report", upload)
        self.assertIn("path: tracker-sync-report.json", upload)

    def test_checkouts_are_pinned_and_keep_no_credentials(self) -> None:
        for name in ("profile", "jira", "relay"):
            first = steps(job(WORKFLOW, name))[0]
            self.assertIn(CHECKOUT, first)
            self.assertIn("persist-credentials: false", first)

    def test_inputs_reach_the_script_only_through_env(self) -> None:
        run = run_block(steps(job(WORKFLOW, "jira"))[1])
        self.assertNotIn("${{", run)

    def mode_args(self, event: str, mode: str = "", dry_run: str = "") -> tuple[int, str]:
        run = run_block(steps(job(WORKFLOW, "jira"))[1])
        with tempfile.TemporaryDirectory() as tmp:
            stub = Path(tmp, "scripts")
            stub.mkdir()
            (stub / "tracker_sync.py").write_text("import sys\nprint(' '.join(sys.argv[1:]))\n", encoding="utf-8")
            env = {**os.environ, "EVENT": event, "INPUT_MODE": mode, "INPUT_DRY_RUN": dry_run}
            result = subprocess.run(["bash", "-c", run], cwd=tmp, env=env, capture_output=True, text=True, check=False)
        return result.returncode, result.stdout.strip()

    def test_mode_per_event(self) -> None:
        report = "--report tracker-sync-report.json"
        self.assertEqual(self.mode_args("push"), (0, f"--mode project {report}"))
        self.assertEqual(self.mode_args("issues"), (0, f"--mode project {report}"))  # ADR-0109
        self.assertEqual(self.mode_args("schedule"), (0, f"--mode full {report}"))
        self.assertEqual(self.mode_args("workflow_dispatch", "bootstrap", "true"),
                         (0, f"--mode bootstrap {report} --dry-run"))
        self.assertEqual(self.mode_args("workflow_dispatch", "full", "false"), (0, f"--mode full {report}"))
        self.assertEqual(self.mode_args("pull_request")[0], 1)

    def test_relay_runs_only_for_a_pull_request_of_the_repository(self) -> None:
        relay = job(WORKFLOW, "relay")
        self.assertIn("    if: github.event_name == 'pull_request' && github.event.pull_request.head.repo.full_name == "
                      "github.repository && github.actor != 'dependabot[bot]'\n", relay)
        self.assertNotIn("needs:", relay)  # it reads develop's profile itself, never the pull request's

    def test_relay_holds_no_secret_and_runs_only_develop(self) -> None:
        relay = job(WORKFLOW, "relay")
        self.assertNotIn("secrets.", relay)
        self.assertNotIn("vars.", relay)
        self.assertNotIn("environment:", relay)
        self.assertNotIn("JIRA", relay)
        checkout = steps(relay)[0]
        self.assertIn("          ref: develop\n", checkout + "\n")
        self.assertIn("persist-credentials: false", checkout)
        self.assertNotIn("github.event.pull_request.head", checkout)
        self.assertNotIn("${{", run_block(steps(relay)[1]))  # values reach the shell only through env
        self.assertIn("GH_TOKEN: ${{ github.token }}", steps(relay)[1])
        self.assertIn("REPOSITORY: ${{ github.repository }}", steps(relay)[1])

    def relay(self, tracker: str, gh_exit: int = 0) -> tuple[int, str, list[str]]:
        run = run_block(steps(job(WORKFLOW, "relay"))[1])
        with tempfile.TemporaryDirectory() as tmp:
            stub = Path(tmp, "scripts")
            stub.mkdir()
            (stub / "tracker_sync.py").write_text(f"import sys\nassert sys.argv[1:] == ['--print-tracker']\nprint({tracker!r})\n",
                                                  encoding="utf-8")
            bin_dir = Path(tmp, "bin")
            bin_dir.mkdir()
            calls = Path(tmp, "calls")
            gh = bin_dir / "gh"
            gh.write_text(f'#!/bin/sh\nprintf "%s\\n" "$*" >> "{calls}"\nexit {gh_exit}\n', encoding="utf-8")
            gh.chmod(0o755)
            env = {**os.environ, "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}", "GH_TOKEN": "t",
                   "REPOSITORY": "demo/app"}
            result = subprocess.run(["bash", "-c", run], cwd=tmp, env=env, capture_output=True, text=True, check=False)
            made = calls.read_text(encoding="utf-8").splitlines() if calls.exists() else []
        return result.returncode, result.stdout, made

    def test_relay_dispatches_project_on_develop_only_with_the_overlay(self) -> None:
        code, out, calls = self.relay("jira")
        self.assertEqual(code, 0, out)
        self.assertEqual(calls, ["workflow run tracker-sync.yml --repo demo/app --ref develop -f mode=project -f dry-run=false"])
        self.assertIn("dispatched tracker-sync in mode project on develop", out)
        code, out, calls = self.relay("none")
        self.assertEqual((code, calls), (0, []))
        self.assertIn("external-tracker: none on develop – the overlay is off, nothing is dispatched", out)

    def test_a_failed_dispatch_fails_the_relay(self) -> None:
        code, _, calls = self.relay("jira", gh_exit=1)
        self.assertNotEqual(code, 0)
        self.assertEqual(len(calls), 1)

    def test_managed_into_every_product(self) -> None:
        stack = STACK.read_text(encoding="utf-8")
        self.assertIn("  - {from: stacks/common/managed/tracker-sync.yml, to: .github/workflows/tracker-sync.yml}\n", stack)
        self.assertIn("  - {from: scripts/tracker_sync.py, to: scripts/tracker_sync.py}\n", stack)

    def test_core_generates_its_copy(self) -> None:
        """Core runs the workflow that products get, generated by factory sync (spec 480 FR-001, spec 507 FR-004, FR-005)."""
        self.assertTrue(CORE_COPY.is_file(), "core's copy .github/workflows/tracker-sync.yml is missing: run uv run generator/factory_sync.py")
        profile = PROFILE.read_text(encoding="utf-8")
        self.assertRegex(profile, r"\nmanaged-copies:[^\n]*\n  - \.github/workflows/tracker-sync\.yml\b",
                      "core's profile lists the bot's workflow under managed-copies:, so factory sync --check keeps it equal (ADR-0098)")


# What would be a call to Jira, or a way to one, in a CI or merge train file (ADR-0078).
JIRA = re.compile(r"atlassian|JIRA_TOKEN|JIRA_USER|environment:\s*jira|tracker_sync\.py|/rest/api/3/", re.IGNORECASE)
# Core CI may check that a product made by init has the bot, and run it with the overlay off.
ALLOWED = (
    re.compile(r'test -f "\$PRODUCT/scripts/tracker_sync\.py"'),
    re.compile(r'python3 "\$PRODUCT/scripts/tracker_sync\.py" --mode full --root "\$PRODUCT"'),
)


def no_jira_files() -> list[Path]:
    files = [p for p in sorted((ROOT / ".github/workflows").glob("*.yml")) if p != CORE_COPY]  # spec 480
    files += [p for p in sorted(ROOT.glob("stacks/*/managed/*.yml")) if p.name != "tracker-sync.yml"]
    files += sorted((ROOT / "scripts/ci").glob("*"))
    files += [ROOT / "scripts" / name for name in ("merge-pr.sh", "update-pr-branch.sh", "squash_body.py",
                                                   "merge_registers.py", "release.py", "clean_merged.py")]
    files += [ROOT / "scripts/hooks/pre-push"]
    return [p for p in files if p.is_file()]


class NoJiraInCiOrTheMergeTrain(unittest.TestCase):
    def test_no_call_to_jira(self) -> None:
        found = []
        for path in no_jira_files():
            for number, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                if JIRA.search(line) and not any(allowed.search(line) for allowed in ALLOWED):
                    found.append(f"{path.relative_to(ROOT)}:{number}: {line.strip()}")
        self.assertEqual(found, [], "CI and the merge train never call Jira (ADR-0078)")

    def test_the_guard_sees_a_call(self) -> None:
        for line in ("curl https://api.atlassian.com/ex/jira/x", "JIRA_TOKEN: ${{ secrets.JIRA_TOKEN }}",
                     "    environment: jira", "python3 scripts/tracker_sync.py --mode full"):
            self.assertTrue(JIRA.search(line) and not any(a.search(line) for a in ALLOWED), line)
        self.assertGreater(len(no_jira_files()), 20)

    def test_the_guard_skips_only_cores_copy(self) -> None:
        """Core's copy is the one workflow of core that may call Jira; every other one is scanned (spec 480 FR-003)."""
        scanned = set(no_jira_files())
        self.assertNotIn(CORE_COPY, scanned)
        others = {p for p in (ROOT / ".github/workflows").glob("*.yml") if p != CORE_COPY}
        self.assertTrue(others, "core has workflows besides the bot's")
        self.assertLessEqual(others, scanned)
        for name in ("ci.yml", "review.yml"):
            self.assertIn(ROOT / ".github/workflows" / name, scanned)


if __name__ == "__main__":
    unittest.main()
