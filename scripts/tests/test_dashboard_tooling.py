"""The dashboard keeps the template's gates and publishes only as decided (spec 235; ADR-0037, ADR-0062).

1. The tooling `dashboard/` copies from `stacks/react/template` stays equal to it, so the
   template's own rule tests (eslint.rules.test.ts, playwright.rules.test.ts, …) prove the
   dashboard's gates too; the two stated differences are checked as differences.
2. `.github/workflows/dashboard.yml` publishes to GitHub Pages only on a push to develop or main
   and on demand, only from a public repository, and never runs with a write token on a pull
   request event (the maintainer's choice of 2026-12-06).

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEMPLATE = ROOT / "stacks/react/template"
DASHBOARD = ROOT / "dashboard"
WORKFLOW = ROOT / ".github/workflows/dashboard.yml"

SAME = (
    "eslint.config.js",
    "vitest.config.ts",
    "tsconfig.json",
    "e2e/state.ts",
    "scripts/check-bundle.mjs",
    "scripts/check-licenses.mjs",
    "scripts/e2e-shots.mjs",
    ".nvmrc",
)


def text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


class Tooling(unittest.TestCase):
    def test_copies_equal_the_template(self) -> None:
        for name in SAME:
            with self.subTest(file=name):
                self.assertEqual(text(DASHBOARD / name), text(TEMPLATE / name),
                                 f"dashboard/{name} differs from stacks/react/template/{name}: copy it again")

    def test_playwright_config_differs_only_in_the_web_server(self) -> None:
        mine, theirs = text(DASHBOARD / "playwright.config.ts"), text(TEMPLATE / "playwright.config.ts")
        server = re.compile(r"\n(  // [^\n]*\n)*  webServer: \{.*?\n  \},", re.S)
        self.assertEqual(server.sub("", mine), server.sub("", theirs))
        self.assertIn("npm run build && npx vite preview --port ${port} --strictPort", mine)
        # The web server block differs only in its command: both wait 900 s under emulation (#526).
        timeout = '    timeout: process.env.AF_E2E_EMULATED === "1" ? 900_000 : 60_000,\n'
        for name, config in (("dashboard", mine), ("template", theirs)):
            with self.subTest(copy=name):
                self.assertIn(timeout, server.search(config).group(0))

    def test_ci_never_marks_emulation(self) -> None:
        # Only scripts/baselines.mjs sets AF_E2E_EMULATED, on a host that emulates amd64; CI runs amd64
        # natively, so a server that never starts fails there within 60 s (#526, spec 526 SC-002).
        for workflow in (*sorted((ROOT / ".github/workflows").glob("*.yml")), ROOT / "stacks/react/managed/ci.yml"):
            with self.subTest(workflow=workflow.name):
                self.assertNotIn("AF_E2E_EMULATED", text(workflow))

    def test_baselines_script_differs_only_in_the_mount(self) -> None:
        mine, theirs = text(DASHBOARD / "scripts/baselines.mjs"), text(TEMPLATE / "scripts/baselines.mjs")
        header = re.compile(r"^(//[^\n]*\n)+", re.S)
        run = re.compile(r"(  // The dashboard reads[^\n]*\n)?  const result = spawnSync\(\n    \"docker\",\n    \[[^\n]*\n")
        self.assertEqual(run.sub("", header.sub("", mine)), run.sub("", header.sub("", theirs)))
        self.assertIn('`${resolve(WEB, "..")}:/repo`', mine)


class PagesWorkflow(unittest.TestCase):
    def setUp(self) -> None:
        self.workflow = text(WORKFLOW)

    def job(self, name: str) -> str:
        match = re.search(rf"^  {name}:\n(.*?)(?=^  \w[\w-]*:\n|\Z)", self.workflow, re.S | re.M)
        self.assertIsNotNone(match, f"job {name} is missing")
        return match.group(1)

    def test_triggers_without_a_write_token_on_pull_requests(self) -> None:
        code = "\n".join(line for line in self.workflow.splitlines() if not line.lstrip().startswith("#"))
        self.assertNotIn("pull_request_target", code)
        self.assertNotIn("workflow_run", code)
        self.assertIn("\npermissions:\n  contents: read\n", self.workflow)

    def test_pages_only_from_pushes_and_on_demand_of_a_public_repository(self) -> None:
        pages = self.job("pages")
        self.assertIn("if: github.event_name != 'pull_request' && !github.event.repository.private", pages)
        self.assertIn("pages: write", pages)
        self.assertIn("name: github-pages", pages)
        snapshot = self.job("snapshot")
        upload = snapshot[snapshot.index("Upload the Pages artefact"):]
        self.assertIn("if: github.event_name != 'pull_request' && !github.event.repository.private", upload)
        self.assertNotIn("pages: write", snapshot)
        self.assertNotIn("contents: write", self.workflow)

    def test_checkouts_keep_no_credentials(self) -> None:
        checkouts = self.workflow.count("uses: actions/checkout@")
        self.assertEqual(self.workflow.count("persist-credentials: false"), checkouts)

    def test_actions_are_pinned_by_sha(self) -> None:
        for line in re.findall(r"uses: (\S+)", self.workflow):
            with self.subTest(action=line):
                self.assertRegex(line, r"@[0-9a-f]{40}$")


if __name__ == "__main__":
    unittest.main()
