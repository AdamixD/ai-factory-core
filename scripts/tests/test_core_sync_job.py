"""Product CI job `Core sync` (spec 199 FR-008, US4; plan B.6, I4; ADR-0064).

Reads the job from the managed workflow and runs its lock step in throwaway repositories.

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = ROOT / "stacks/common/managed/ci.yml"
LOCK_STEP = "Read the core release from .factory/factory.lock"
ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}


def job(name: str = "core-sync") -> str:
    match = re.search(rf"^  {name}:\n(?:(?:    .*|)\n)+", WORKFLOW.read_text(encoding="utf-8"), re.MULTILINE)
    assert match, f"{WORKFLOW}: no job {name}"
    return match.group(0)


def steps(text: str) -> list[str]:
    """The steps of a job, each as its text from `      - ` to the next step."""
    body = text[text.index("    steps:\n") + len("    steps:\n"):]
    return [("      - " + part).rstrip() for part in re.split(r"^      - ", body, flags=re.MULTILINE) if part.strip()]


def run_block(step: str) -> str:
    lines = step.splitlines()
    start = next(i for i, line in enumerate(lines) if line.strip() == "run: |")
    return "\n".join(line[10:] for line in lines[start + 1:]) + "\n"


def lock(tag: str | None, repository: str = "AdamixD/ai-factory-core") -> str:
    return json.dumps({"schema": 1, "core": {"repository": repository, "tag": tag, "commit": "0" * 40}}, indent=2) + "\n"


class CoreSyncJob(unittest.TestCase):
    def setUp(self) -> None:
        self.job = job()
        self.steps = steps(self.job)
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.git("init", "-q", "-b", "develop")
        self.write("README.md", "x\n")
        self.commit()

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def git(self, *args: str) -> str:
        return subprocess.run(["git", *args], cwd=self.root, env=ENV, check=True, capture_output=True,
                              text=True).stdout

    def write(self, rel: str, text: str) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def commit(self) -> None:
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", "chore: #1 x")

    def step(self, name: str) -> str:
        return next(s for s in self.steps if f"name: {name}" in s.splitlines()[0])

    def read_lock(self, event: str = "push", base_ref: str = "") -> tuple[int, dict[str, str], str]:
        output = self.root / "github_output"
        output.write_text("")
        env = {**ENV, "GITHUB_OUTPUT": str(output), "EVENT": event, "BASE_REF": base_ref}
        done = subprocess.run(["bash", "-e", "-c", run_block(self.step(LOCK_STEP))], cwd=self.root, env=env,
                              capture_output=True, text=True)
        values = dict(line.split("=", 1) for line in output.read_text().splitlines() if "=" in line)
        return done.returncode, values, done.stdout + done.stderr

    # --- the job's shape (I4) ---

    def test_job_runs_on_pull_requests_and_pushes(self) -> None:
        self.assertIn("    name: Core sync\n", self.job)
        self.assertNotIn("    if: github.event_name", self.job)

    def test_checks_out_the_head_with_history(self) -> None:
        first = self.steps[0]
        self.assertIn("actions/checkout@", first)
        self.assertIn("ref: ${{ github.event.pull_request.head.sha || github.sha }}", first)
        self.assertIn("fetch-depth: 0", first)

    def test_checks_out_public_core_at_the_tag_without_a_token(self) -> None:
        core = next(s for s in self.steps if "actions/checkout@" in s and "repository:" in s)
        self.assertIn("if: steps.lock.outputs.synced == 'true'", core)
        self.assertIn("repository: ${{ steps.lock.outputs.repository }}", core)
        self.assertIn("ref: refs/tags/${{ steps.lock.outputs.tag }}", core)
        self.assertIn("path: .ai-factory-core", core)
        self.assertIn("persist-credentials: false", core)
        self.assertNotIn("token:", core)

    def test_runs_the_product_mode_check(self) -> None:
        self.assertTrue(any("astral-sh/setup-uv@" in s and "steps.lock.outputs.synced == 'true'" in s for s in self.steps))
        check = self.steps[-1]
        self.assertIn("if: steps.lock.outputs.synced == 'true'", check)
        self.assertIn("uv run .ai-factory-core/generator/factory_sync.py --root .ai-factory-core --product . --check", check)

    def test_actions_are_pinned_by_sha(self) -> None:
        for line in self.job.splitlines():
            if "uses:" in line:
                self.assertRegex(line, r"uses: [\w./-]+@[0-9a-f]{40} # v\d")

    # --- the lock step ---

    def test_no_lock_passes_with_the_notice(self) -> None:
        code, values, out = self.read_lock()
        self.assertEqual(code, 0, out)
        self.assertEqual(values.get("synced"), "false")
        self.assertIn("::notice title=Core sync::not synced yet", out)

    def test_unreleased_lock_passes_with_the_notice(self) -> None:
        self.write(".factory/factory.lock", lock(None))
        code, values, out = self.read_lock()
        self.assertEqual(code, 0, out)
        self.assertEqual(values.get("synced"), "false")
        self.assertIn("not synced yet", out)

    def test_released_lock_names_repository_and_tag(self) -> None:
        self.write(".factory/factory.lock", lock("v0.2.0"))
        code, values, out = self.read_lock()
        self.assertEqual(code, 0, out)
        self.assertEqual(values, {"synced": "true", "repository": "AdamixD/ai-factory-core", "tag": "v0.2.0"})

    def test_invalid_lock_fails(self) -> None:
        for text in ("{not json\n", lock("main"), lock("v0.2.0; rm -rf /"), lock("v0.2.0", "../x")):
            with self.subTest(text=text):
                self.write(".factory/factory.lock", text)
                code, _, _ = self.read_lock()
                self.assertNotEqual(code, 0)

    def test_pull_request_checks_against_the_repository_of_the_merge_base(self) -> None:
        # a pull request cannot point the check at another core (ADR-0064)
        self.write(".factory/factory.lock", lock("v0.1.0"))
        self.commit()
        self.git("update-ref", "refs/remotes/origin/develop", "HEAD")
        self.git("switch", "-q", "-c", "sync/57-core-v0.2.0")
        self.write(".factory/factory.lock", lock("v0.2.0", "evil/ai-factory-core"))
        self.commit()
        code, values, out = self.read_lock("pull_request", "develop")
        self.assertEqual(code, 0, out)
        self.assertEqual((values["repository"], values["tag"]), ("AdamixD/ai-factory-core", "v0.2.0"))

    def test_first_sync_pull_request_uses_its_own_lock(self) -> None:
        self.git("update-ref", "refs/remotes/origin/develop", "HEAD")
        self.git("switch", "-q", "-c", "sync/57-core-v0.2.0")
        self.write(".factory/factory.lock", lock("v0.2.0"))
        self.commit()
        code, values, out = self.read_lock("pull_request", "develop")
        self.assertEqual(code, 0, out)
        self.assertEqual(values["repository"], "AdamixD/ai-factory-core")


if __name__ == "__main__":
    unittest.main()
