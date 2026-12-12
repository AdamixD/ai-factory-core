"""The managed workflow tracker-sync and "no Jira from CI and the merge train" (spec 424 FR-014 to FR-016; ADR-0078).

A run that the merge train counts – a push or a pull request's event – only relays a dispatch and never waits in the
concurrency group tracker-sync, so a cancelled bot run never stops the train (core #619, spec 619, ADR-0110).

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
        # relay never takes the place of a pending bot run in the group; job Jira never runs on a push or a pull
        # request, so no run the merge train counts is ever cancelled by the group (#619, ADR-0110)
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
        # on a push and a pull request only the relay runs (ADR-0109, ADR-0110): nothing the merge train counts
        # depends on reading the profile here
        self.assertIn("    if: github.event_name != 'push' && github.event_name != 'pull_request'\n", profile)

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
        # never on a pull request's event: the token runs only develop's and main's code (ADR-0109); never on a push:
        # a push run waiting in the group could be cancelled and stop the merge train (#619, ADR-0110)
        self.assertIn("    if: needs.profile.outputs.tracker == 'jira' && github.event_name != 'push' && "
                      "github.event_name != 'pull_request'\n", jira)
        self.assertIn("    environment: jira\n", jira)
        self.assertIn("JIRA_TOKEN: ${{ secrets.JIRA_TOKEN }}", jira)
        self.assertIn("JIRA_USER: ${{ vars.JIRA_USER }}", jira)
        # the people map is a secret, masked in the log; of a variable only its presence (#673, spec 673 FR-001, FR-002)
        self.assertIn("JIRA_PEOPLE: ${{ secrets.JIRA_PEOPLE }}", jira)
        self.assertIn("JIRA_PEOPLE_VARIABLE: ${{ vars.JIRA_PEOPLE != '' }}", jira)
        self.assertIn("GITHUB_TOKEN: ${{ github.token }}", jira)
        self.assertEqual(self.text.count("secrets."), 2)
        self.assertEqual(self.text.count("environment:"), 1)

    def test_no_workflow_passes_the_people_variable_by_value(self) -> None:
        """GitHub prints a step's environment in the log and masks only secrets: a variable JIRA_PEOPLE passed by
        value published the people map's e-mails in a public repository (#673). Only its presence may be passed."""
        presence = "${{ vars.JIRA_PEOPLE != '' }}"
        files = sorted((ROOT / ".github/workflows").glob("*.yml")) + sorted(ROOT.glob("stacks/*/managed/*.yml"))
        found = [f"{path.relative_to(ROOT)}:{number}: {line.strip()}" for path in files
                 for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1)
                 if "vars.JIRA_PEOPLE" in line.replace(presence, "")]
        self.assertEqual(found, [], "pass the people map as secrets.JIRA_PEOPLE (runbook jira-overlay.md, \"People\")")
        self.assertIn(WORKFLOW, files)
        self.assertIn(CORE_COPY, files)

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
        self.assertEqual(self.mode_args("push")[0], 1)  # a push only relays (#619, ADR-0110)
        self.assertEqual(self.mode_args("issues"), (0, f"--mode project {report}"))  # ADR-0109
        self.assertEqual(self.mode_args("schedule"), (0, f"--mode full {report}"))
        self.assertEqual(self.mode_args("workflow_dispatch", "bootstrap", "true"),
                         (0, f"--mode bootstrap {report} --dry-run"))
        self.assertEqual(self.mode_args("workflow_dispatch", "full", "false"), (0, f"--mode full {report}"))
        self.assertEqual(self.mode_args("pull_request")[0], 1)

    def test_relay_runs_for_a_push_and_a_pull_request_of_the_repository(self) -> None:
        relay = job(WORKFLOW, "relay")
        self.assertIn("    if: github.event_name == 'push' || (github.event_name == 'pull_request' && "
                      "github.event.pull_request.head.repo.full_name == github.repository && "
                      "github.actor != 'dependabot[bot]')\n", relay)
        self.assertNotIn("needs:", relay)  # it reads the profile itself, never the pull request's

    def test_relay_holds_no_secret_and_runs_only_develop_or_the_pushed_commit(self) -> None:
        relay = job(WORKFLOW, "relay")
        self.assertNotIn("secrets.", relay)
        self.assertNotIn("vars.", relay)
        self.assertNotIn("environment:", relay)
        self.assertNotIn("JIRA", relay)
        checkout = steps(relay)[0]
        # a pull request: develop, never the pull request's code; a push: the pushed commit of develop or main
        self.assertIn("          ref: ${{ github.event_name == 'pull_request' && 'develop' || github.sha }}\n", checkout + "\n")
        self.assertIn("persist-credentials: false", checkout)
        self.assertNotIn("github.event.pull_request.head", checkout)
        self.assertNotIn("${{", run_block(steps(relay)[1]))  # values reach the shell only through env
        self.assertIn("GH_TOKEN: ${{ github.token }}", steps(relay)[1])
        self.assertIn("REPOSITORY: ${{ github.repository }}", steps(relay)[1])
        self.assertIn("TARGET: ${{ github.event_name == 'pull_request' && 'develop' || github.ref_name }}", steps(relay)[1])

    def relay(self, tracker: str | None, failures: int = 0, target: str = "develop") -> tuple[int, str, list[str], list[str]]:
        """Run the relay's dispatch step with a stub bot, a `gh` that fails its first `failures` calls, and a `sleep`
        that only records its argument; returns the exit code, stdout+stderr, the gh calls and the sleeps."""
        run = run_block(steps(job(WORKFLOW, "relay"))[1])
        with tempfile.TemporaryDirectory() as tmp:
            stub = Path(tmp, "scripts")
            stub.mkdir()
            if tracker is not None:  # None: a commit without the bot (a product before its first sync to v0.4.x, #640)
                (stub / "tracker_sync.py").write_text(f"import sys\nassert sys.argv[1:] == ['--print-tracker']\nprint({tracker!r})\n",
                                                      encoding="utf-8")
            bin_dir = Path(tmp, "bin")
            bin_dir.mkdir()
            calls = Path(tmp, "calls")
            slept = Path(tmp, "slept")
            gh = bin_dir / "gh"
            gh.write_text(f'#!/bin/sh\nprintf "%s\\n" "$*" >> "{calls}"\n'
                          f'[ "$(wc -l < "{calls}")" -gt {failures} ] || {{ echo "HTTP 502" >&2; exit 1; }}\n',
                          encoding="utf-8")
            gh.chmod(0o755)
            sleep = bin_dir / "sleep"
            sleep.write_text(f'#!/bin/sh\nprintf "%s\\n" "$*" >> "{slept}"\n', encoding="utf-8")
            sleep.chmod(0o755)
            env = {**os.environ, "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}", "GH_TOKEN": "t",
                   "REPOSITORY": "demo/app", "TARGET": target}
            result = subprocess.run(["bash", "-c", run], cwd=tmp, env=env, capture_output=True, text=True, check=False)
            made = calls.read_text(encoding="utf-8").splitlines() if calls.exists() else []
            pauses = slept.read_text(encoding="utf-8").splitlines() if slept.exists() else []
        return result.returncode, result.stdout + result.stderr, made, pauses

    def test_relay_dispatches_project_on_its_target_only_with_the_overlay(self) -> None:
        for target in ("develop", "main"):  # a pull request's event and a push to develop; a push to main (#619)
            with self.subTest(target=target):
                code, out, calls, pauses = self.relay("jira", target=target)
                self.assertEqual(code, 0, out)
                self.assertEqual(calls, [f"workflow run tracker-sync.yml --repo demo/app --ref {target} -f mode=project "
                                         "-f dry-run=false"])
                self.assertEqual(pauses, [])
                self.assertIn(f"dispatched tracker-sync in mode project on {target}", out)
                code, out, calls, _ = self.relay("none", target=target)
                self.assertEqual((code, calls), (0, []))
                self.assertIn(f"external-tracker: none on {target} – the overlay is off, nothing is dispatched", out)

    def test_relay_without_the_bot_passes_with_a_notice(self) -> None:
        """A develop (or pushed commit) without scripts/tracker_sync.py: notice, nothing dispatched, pass (#640)."""
        for target in ("develop", "main"):
            with self.subTest(target=target):
                code, out, calls, pauses = self.relay(None, target=target)
                self.assertEqual((code, calls, pauses), (0, [], []), out)
                self.assertIn(f"::notice title=tracker-sync relay::{target} has no scripts/tracker_sync.py yet (the Jira "
                              "overlay arrives with a core sync); nothing is dispatched", out)
                self.assertNotIn("can't open file", out)

    def test_a_failed_dispatch_is_retried_twice_10_seconds_apart(self) -> None:
        """Three attempts, 10 s apart, then the relay fails visibly (#619, ADR-0110)."""
        dispatch = "workflow run tracker-sync.yml --repo demo/app --ref develop -f mode=project -f dry-run=false"
        code, out, calls, pauses = self.relay("jira", failures=1)  # AC US2/2: one failure, then the dispatch
        self.assertEqual(code, 0, out)
        self.assertEqual((calls, pauses), ([dispatch] * 2, ["10"]))
        self.assertEqual(out.count("::warning title=tracker-sync relay::dispatch attempt 1 of 3 failed"), 1)
        code, out, calls, pauses = self.relay("jira", failures=2)
        self.assertEqual(code, 0, out)
        self.assertEqual((calls, pauses), ([dispatch] * 3, ["10", "10"]))
        self.assertEqual(out.count("::warning title=tracker-sync relay::"), 2)
        self.assertIn("dispatched tracker-sync in mode project on develop", out)
        code, out, calls, pauses = self.relay("jira", failures=3)
        self.assertNotEqual(code, 0)
        self.assertEqual((calls, pauses), ([dispatch] * 3, ["10", "10"]))
        self.assertIn("::error title=tracker-sync relay::the dispatch failed 3 times", out)
        self.assertNotIn("dispatched tracker-sync", out)

    def test_no_run_the_merge_train_counts_waits_in_the_group(self) -> None:
        """Only job Jira is in the group, and it runs neither on a push nor on a pull request's event (#619)."""
        for name in ("profile", "relay"):
            self.assertNotIn("concurrency:", job(WORKFLOW, name))
        for name in ("profile", "jira"):
            self.assertRegex(job(WORKFLOW, name), r"\n    if: [^\n]*github\.event_name != 'push' && github\.event_name != 'pull_request'")
        on = self.text[self.text.index("\non:\n"):self.text.index("\npermissions:")]
        self.assertEqual(set(re.findall(r"(?m)^  ([a-z_]+):", on)), {"push", "issues", "pull_request", "schedule",
                                                                       "workflow_dispatch"})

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
