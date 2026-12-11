"""The managed product workflow `dashboard` (spec 547; core FR-33, ADR-0062).

Reads stacks/common/managed/dashboard.yml as text (no YAML package in the standard library) and runs
its two shell steps – `Assemble the site` and `Decide the publication` – in a temporary product tree
with a stub `scripts/factory_dashboard.py` and a stub `gh`. One case derives the required checks with
scripts/setup_rulesets.py, which needs PyYAML (skipped without it, as test_setup_rulesets.py).

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import functools
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.request
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from test_core_sync_job import job, run_block, steps

ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = ROOT / "stacks/common/managed/dashboard.yml"
CORE_WORKFLOW = ROOT / ".github/workflows/dashboard.yml"  # core's own, built from source with Node
STACK = ROOT / "stacks/common/stack.yaml"
PROFILE = ROOT / ".factory/factory.yaml"
ASSEMBLE = "Assemble the site"
DECIDE = "Decide the publication"
USES = re.compile(r"uses: (\S+@[0-9a-f]{40})")


def step(job_id: str, name: str) -> str:
    return next(s for s in steps(job(WORKFLOW, job_id)) if f"name: {name}" in s.splitlines()[0])


class Workflow(unittest.TestCase):
    """Triggers, jobs, permissions and the publication rule as the YAML states it (spec FR-001 to FR-008)."""

    text = WORKFLOW.read_text(encoding="utf-8")

    def test_managed_header_and_name(self) -> None:
        self.assertTrue(self.text.startswith("# Product workflow dashboard (managed by ai-factory-core;"))
        self.assertIn("Do not edit here: change stacks/common/managed/dashboard.yml in core.", self.text)
        self.assertIn("\nname: dashboard\n", self.text)

    def test_triggers(self) -> None:
        on = self.text[self.text.index("\non:\n"):self.text.index("\npermissions:")]
        self.assertEqual(on, "\non:\n  pull_request:\n    branches: [develop, main]\n"
                             "    types: [opened, synchronize, reopened, closed]\n"
                             "  push:\n    branches: [develop, main]\n  workflow_dispatch:\n")
        for forbidden in ("pull_request_target", "workflow_run", "paths:", "paths-ignore:", "schedule:"):
            self.assertNotIn(forbidden, self.text.split("\njobs:\n", 1)[0].split("\non:\n", 1)[1], forbidden)

    def test_jobs_and_their_check_names(self) -> None:
        self.assertEqual(re.findall(r"(?m)^  ([a-z-]+):\n    name: (.+)$", self.text),
                         [("snapshot", "Dashboard snapshot"), ("pages", "Dashboard on Pages")])

    def test_least_permissions(self) -> None:
        self.assertIn("\npermissions:\n  contents: read\n\njobs:\n", self.text)
        self.assertIn("    permissions:\n      actions: read", job(WORKFLOW, "snapshot"))
        snapshot = job(WORKFLOW, "snapshot")
        for scope in ("actions", "contents", "issues", "pages", "pull-requests"):
            self.assertRegex(snapshot, rf"\n      {scope}: read\b")
        self.assertIn("    permissions:\n      pages: write\n      id-token: write\n", job(WORKFLOW, "pages"))
        self.assertEqual(sorted(re.findall(r"(?m)^ *([a-z-]+): write\b", self.text)), ["id-token", "pages"])

    def test_no_node(self) -> None:
        for word in ("setup-node", "npm ", "node ", ".nvmrc", "package-lock"):
            self.assertNotIn(word, self.text, word)

    def test_actions_are_core_s_pinned_ones(self) -> None:
        ours = set(USES.findall(self.text))
        self.assertEqual(len(ours), 5)
        self.assertLessEqual(ours, set(USES.findall(CORE_WORKFLOW.read_text(encoding="utf-8"))))

    def test_checkout_of_develop_with_history(self) -> None:
        checkout = next(s for s in steps(job(WORKFLOW, "snapshot")) if "actions/checkout@" in s)
        self.assertIn("ref: ${{ github.event_name != 'pull_request' && 'develop' || '' }}", checkout)
        self.assertIn("fetch-depth: 0", checkout)
        self.assertIn("persist-credentials: false", checkout)

    def test_concurrency(self) -> None:
        self.assertIn("    concurrency:\n      group: dashboard-snapshot-${{ github.event.pull_request.number || github.ref }}\n"
                      "      cancel-in-progress: true\n", job(WORKFLOW, "snapshot"))
        self.assertIn("    concurrency:\n      group: dashboard-pages\n      cancel-in-progress: false\n",
                      job(WORKFLOW, "pages"))

    def test_artefacts(self) -> None:
        snapshot = job(WORKFLOW, "snapshot")
        upload = step("snapshot", "Upload the snapshot")
        self.assertNotIn("if:", upload)  # every run keeps its snapshot
        self.assertIn("name: dashboard-snapshot", upload)
        self.assertIn("path: ${{ runner.temp }}/site", upload)
        pages = step("snapshot", "Upload the Pages artefact")
        self.assertIn("if: steps.decide.outputs.publish == 'true'", pages)
        self.assertIn("path: ${{ runner.temp }}/site", pages)
        self.assertIn("    outputs:\n      publish: ${{ steps.decide.outputs.publish }}\n", snapshot)

    def test_pages_job_runs_only_on_the_decision_and_never_privately_or_from_a_pull_request(self) -> None:
        pages = job(WORKFLOW, "pages")
        self.assertIn("    needs: snapshot\n", pages)
        self.assertIn("    if: needs.snapshot.outputs.publish == 'true' && github.event_name != 'pull_request' "
                      "&& !github.event.repository.private\n", pages)
        self.assertIn("    environment:\n      name: github-pages\n", pages)
        self.assertEqual(self.text.count("environment:"), 1)

    def test_pages_failure_names_the_setup_step(self) -> None:
        failure = step("pages", "Name the setup step")
        self.assertIn("if: failure()", failure)
        message = run_block(failure)
        for part in ("::error title=Dashboard on Pages::", "github-pages", "add develop to its deployment branches",
                     "setup step pages", "The dashboard on Pages"):
            self.assertIn(part, message)

    def test_inputs_reach_the_shell_only_through_env(self) -> None:
        for name in (ASSEMBLE, DECIDE):
            self.assertNotIn("${{", run_block(step("snapshot", name)), name)

    def test_managed_into_every_product_and_not_a_core_copy(self) -> None:
        self.assertIn("  - {from: stacks/common/managed/tracker-sync.yml, to: .github/workflows/tracker-sync.yml}\n"
                      "  - {from: stacks/common/managed/dashboard.yml, to: .github/workflows/dashboard.yml}\n",
                      STACK.read_text(encoding="utf-8"))
        copies = PROFILE.read_text(encoding="utf-8").split("\nmanaged-copies:", 1)[1].split("\n", 1)[1]
        copies = copies[:re.search(r"(?m)^\S", copies).start()]
        self.assertNotIn("dashboard.yml", copies)  # core builds its own from source (spec 547 FR-001)


class Steps(unittest.TestCase):
    """The two shell steps run in a product tree (spec US1, US2, US4)."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.repo = self.tmp / "product"
        (self.repo / "scripts").mkdir(parents=True)
        (self.repo / "scripts/factory_dashboard.py").write_text(
            "import sys\nout = sys.argv[sys.argv.index('--output') + 1]\n"
            "assert sys.argv[1:3] == ['--mode', 'snapshot'], sys.argv\n"
            "open(out, 'w').write('{\"schema\": 2, \"run\": \"own\"}\\n')\n", encoding="utf-8")
        self.runner = self.tmp / "runner"
        self.runner.mkdir()
        self.bin = self.tmp / "bin"
        self.bin.mkdir()
        self.calls = self.tmp / "gh-calls"
        gh = self.bin / "gh"
        gh.write_text(f"#!{sys.executable}\n"
                      "import os, sys\n"
                      f"open({str(self.calls)!r}, 'a').write(' '.join(sys.argv[1:]) + '\\n')\n"
                      "error = os.environ.get('GH_ERROR')\n"
                      "if error:\n"
                      "    print(error, file=sys.stderr); sys.exit(1)\n"
                      "print(os.environ.get('GH_ANSWER', 'workflow'))\n", encoding="utf-8")
        gh.chmod(0o755)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def bundle(self, *extra: str) -> None:
        folder = self.repo / ".factory/dashboard"
        (folder / "assets").mkdir(parents=True)
        (folder / "index.html").write_text("<!doctype html><title>dashboard</title>\n", encoding="utf-8")
        (folder / "assets/app-1a2b.js").write_text("console.log(1)\n", encoding="utf-8")
        for name in extra:
            (folder / name).write_text("from the bundle\n", encoding="utf-8")

    def run_step(self, name: str, **env: str) -> tuple[subprocess.CompletedProcess[str], dict[str, str], str]:
        output, summary = self.runner / "output", self.runner / "summary"
        output.write_text("")
        summary.write_text("")
        full = {**os.environ, "PATH": f"{self.bin}{os.pathsep}{os.environ['PATH']}", "RUNNER_TEMP": str(self.runner),
                "GITHUB_OUTPUT": str(output), "GITHUB_STEP_SUMMARY": str(summary), "GH_TOKEN": "t",
                "EVENT": "push", "REF": "refs/heads/develop", "PRIVATE": "false", "REPO": "o/product", **env}
        done = subprocess.run(["bash", "-e", "-c", run_block(step("snapshot", name))], cwd=self.repo, env=full,
                              capture_output=True, text=True, check=False)
        values = dict(line.split("=", 1) for line in output.read_text().splitlines() if "=" in line)
        return done, values, summary.read_text()

    def gh_calls(self) -> list[str]:
        return self.calls.read_text().splitlines() if self.calls.is_file() else []

    def decide(self, **env: str) -> tuple[str, str]:
        done, values, summary = self.run_step(DECIDE, **env)
        self.assertEqual(done.returncode, 0, done.stderr)  # a setting never fails the run (spec FR-007)
        notices = [line for line in done.stdout.splitlines() if line.startswith("::notice")]
        self.assertLessEqual(len(notices), 1)
        if notices:
            self.assertIn(notices[0].split("::", 2)[2], summary)
        return values["publish"], notices[0] if notices else ""

    # --- the site (US1, US4) ---

    def test_site_is_the_bundle_and_the_run_s_own_document(self) -> None:
        self.bundle("dashboard.json")
        done, _, _ = self.run_step(ASSEMBLE)
        self.assertEqual(done.returncode, 0, done.stderr)
        site = self.runner / "site"
        self.assertEqual(sorted(p.relative_to(site).as_posix() for p in site.rglob("*") if p.is_file()),
                         ["assets/app-1a2b.js", "dashboard.json", "index.html"])
        for name in ("index.html", "assets/app-1a2b.js"):
            self.assertEqual((site / name).read_bytes(), (self.repo / ".factory/dashboard" / name).read_bytes())
        self.assertEqual((site / "dashboard.json").read_text(), '{"schema": 2, "run": "own"}\n')

    def test_site_without_a_bundle_is_the_document_alone(self) -> None:
        done, _, _ = self.run_step(ASSEMBLE)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual([p.name for p in (self.runner / "site").iterdir()], ["dashboard.json"])

    def test_a_crash_of_the_document_fails_the_job(self) -> None:
        (self.repo / "scripts/factory_dashboard.py").write_text("raise SystemExit(2)\n", encoding="utf-8")
        self.assertNotEqual(self.run_step(ASSEMBLE)[0].returncode, 0)

    # --- the decision (US1) ---

    def test_publishes_from_develop_of_a_public_repository_with_pages_from_actions(self) -> None:
        self.bundle()
        for event in ("push", "workflow_dispatch"):
            with self.subTest(event=event):
                self.assertEqual(self.decide(EVENT=event), ("true", ""))
        self.assertEqual(self.gh_calls(), ["api repos/o/product/pages --jq .build_type"] * 2)

    # --- never private, never a pull request, only develop (US2) ---

    def test_private_repository_never_publishes_and_asks_nothing(self) -> None:
        self.bundle()
        publish, notice = self.decide(PRIVATE="true")
        self.assertEqual(publish, "false")
        self.assertIn("A private repository never publishes to Pages (core ADR-0062)", notice)
        self.assertEqual(self.gh_calls(), [])

    def test_pull_request_is_quiet_and_asks_nothing(self) -> None:
        self.bundle()
        for private in ("false", "true"):
            self.assertEqual(self.decide(EVENT="pull_request", REF="refs/pull/7/merge", PRIVATE=private), ("false", ""))
        self.assertEqual(self.gh_calls(), [])

    def test_only_develop_publishes(self) -> None:
        self.bundle()
        for ref in ("refs/heads/main", "refs/heads/feat/9-x"):
            with self.subTest(ref=ref):
                publish, notice = self.decide(REF=ref, EVENT="push" if ref.endswith("main") else "workflow_dispatch")
                self.assertEqual(publish, "false")
                self.assertIn(f"Only develop publishes to Pages: this run of {ref}", notice)
        self.assertEqual(self.gh_calls(), [])

    # --- never red for a missing bundle or a Pages setting (US4) ---

    def test_no_bundle_names_the_sync(self) -> None:
        publish, notice = self.decide()
        self.assertEqual(publish, "false")
        self.assertIn("No dashboard bundle in .factory/dashboard", notice)
        self.assertIn("Sync from a core release that ships the dashboard", notice)
        self.assertEqual(self.gh_calls(), [])

    def test_pages_off_names_the_setup_step(self) -> None:
        self.bundle()
        publish, notice = self.decide(GH_ERROR="gh: Not Found (HTTP 404)")
        self.assertEqual(publish, "false")
        self.assertIn("Pages is off: nothing published. Run the setup step pages", notice)
        self.assertIn("section The dashboard on Pages", notice)

    def test_pages_from_a_branch_names_the_setup_step(self) -> None:
        self.bundle()
        publish, notice = self.decide(GH_ANSWER="legacy")
        self.assertEqual(publish, "false")
        self.assertIn("Pages builds from a branch, not GitHub Actions: nothing published. Run the setup step pages", notice)

    def test_unreadable_pages_gives_the_cause(self) -> None:
        self.bundle()
        publish, notice = self.decide(GH_ERROR="HTTP 502: Bad Gateway (https://api.github.com/repos/o/product/pages)")
        self.assertEqual(publish, "false")
        self.assertIn("Pages could not be read (HTTP 502: Bad Gateway", notice)
        self.assertIn("check the setup step pages (core's docs/runbooks/product-sync.md, section The dashboard on Pages)",
                      notice)  # spec FR-007: the cause, the setup step and its runbook


class SiteLoads(unittest.TestCase):
    """The published site's page loads `dashboard.json` from its own directory (spec 547 AC US1/5)."""

    def test_the_application_reads_the_document_beside_its_page(self) -> None:
        # relative assets and a relative document: the bundle runs under a Pages sub-path (/<repository>/)
        self.assertIn('  base: "./",\n', (ROOT / "dashboard/vite.config.ts").read_text(encoding="utf-8"))
        api = (ROOT / "dashboard/src/api/dashboard.ts").read_text(encoding="utf-8")
        self.assertIn('export const DOCUMENT = "dashboard.json";', api)
        self.assertIn("fetchDashboard(url: string = DOCUMENT,", api)

    def test_a_built_bundle_serves_its_page_assets_and_document_under_a_sub_path(self) -> None:
        """Runs only beside a build: CI's `Sources` job, which runs these tests, builds no dashboard, so CI never
        runs it (review R2-1). Build first to run it: npm --prefix dashboard ci && npm --prefix dashboard run build.
        In CI the static test above and core's own Pages site, published from the same build settings by
        `.github/workflows/dashboard.yml`, stand for it."""
        dist = ROOT / "dashboard/dist"
        if not (dist / "index.html").is_file():
            self.skipTest("dashboard/dist is not built: npm --prefix dashboard ci && npm --prefix dashboard run build")
        with tempfile.TemporaryDirectory() as tmp:
            product, runner = Path(tmp, "product"), Path(tmp, "runner")
            shutil.copytree(dist, product / ".factory/dashboard", ignore=shutil.ignore_patterns(".vite"))
            (product / "scripts").mkdir()
            (product / "scripts/factory_dashboard.py").write_text(
                "import sys\nopen(sys.argv[sys.argv.index('--output') + 1], 'w').write('{\"schema\": 2}\\n')\n",
                encoding="utf-8")
            runner.mkdir()
            done = subprocess.run(["bash", "-e", "-c", run_block(step("snapshot", ASSEMBLE))], cwd=product,
                                  env={**os.environ, "RUNNER_TEMP": str(runner)}, capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stderr)
            pages = Path(tmp, "pages")
            pages.mkdir()
            (runner / "site").rename(pages / "product")  # served at /<repository>/, as Pages does

            class Quiet(SimpleHTTPRequestHandler):
                def log_message(self, *args: object) -> None:
                    return

            def get(url: str) -> bytes:
                with urllib.request.urlopen(url) as response:
                    self.assertEqual(response.status, 200, url)
                    return response.read()

            handler = functools.partial(Quiet, directory=str(pages))
            server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
            threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                base = f"http://127.0.0.1:{server.server_address[1]}/product/"
                page = get(base).decode("utf-8")
                assets = re.findall(r'(?:src|href)="(\./assets/[^"]+)"', page)
                self.assertTrue(assets, "the page names no relative asset")
                for asset in assets:
                    self.assertTrue(get(base + asset[2:]), asset)
                self.assertEqual(get(base + "dashboard.json"), b'{"schema": 2}\n')
            finally:
                server.shutdown()
                server.server_close()


class RequiredChecks(unittest.TestCase):
    """The rulesets script requires both jobs on develop and main (ADR-0089; spec 547 research R10)."""

    def test_derive(self) -> None:
        try:
            import yaml  # noqa: F401
        except ImportError:
            self.skipTest("PyYAML is missing: uv run --no-project --with pyyaml==6.0.4 python -m unittest ...")
        sys.path.insert(0, str(ROOT / "scripts"))
        try:
            import setup_rulesets
        finally:
            sys.path.pop(0)
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "dashboard.yml").write_text(WORKFLOW.read_text(encoding="utf-8"), encoding="utf-8")
            checks, notes = setup_rulesets.derive(Path(tmp))
        self.assertEqual(notes, [])
        expected = ["Dashboard on Pages", "Dashboard snapshot"]
        self.assertEqual(checks, {"develop": expected, "main": expected})


if __name__ == "__main__":
    unittest.main()
