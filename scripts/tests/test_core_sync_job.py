"""Product workflow `Core sync` (spec 199 FR-008, US4; plan B.6, I4; ADR-0064; review round 1).

Reads the managed workflow and runs its lock step in throwaway directories; checks that the
three exempting checks take sync_exemption.py from the merge base.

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
WORKFLOW = ROOT / "stacks/common/managed/core-sync.yml"
LOCK_STEP = "Read the core release from .factory/factory.lock"
CORE = "AdamixD/ai-factory-core"
GIT_ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}
BASE_HELPER = 'git show "$base:scripts/ci/sync_exemption.py" > "$dir/sync_exemption.py"'


def job(path: Path, name: str) -> str:
    match = re.search(rf"^  {name}:\n(?:(?:    .*|)\n)+", path.read_text(encoding="utf-8"), re.MULTILINE)
    assert match, f"{path}: no job {name}"
    return match.group(0)


def steps(text: str) -> list[str]:
    """The steps of a job, each as its text from `      - ` to the next step."""
    body = text[text.index("    steps:\n") + len("    steps:\n"):]
    return [("      - " + part).rstrip() for part in re.split(r"^      - ", body, flags=re.MULTILINE) if part.strip()]


def run_block(step: str) -> str:
    lines = step.splitlines()
    start = next(i for i, line in enumerate(lines) if line.strip() == "run: |")
    return "\n".join(line[10:] for line in lines[start + 1:]) + "\n"


def lock(tag: str | None, repository: str = CORE) -> str:
    return json.dumps({"schema": 1, "core": {"repository": repository, "tag": tag, "commit": "0" * 40}}, indent=2) + "\n"


class CoreSyncWorkflow(unittest.TestCase):
    def setUp(self) -> None:
        self.text = WORKFLOW.read_text(encoding="utf-8")
        self.job = job(WORKFLOW, "core-sync")
        self.steps = steps(self.job)
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        (self.root / "product/.factory").mkdir(parents=True)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def step(self, name: str) -> str:
        return next(s for s in self.steps if f"name: {name}" in s.splitlines()[0])

    def read_lock(self, text: str | None = None, event: str = "push") -> tuple[int, dict[str, str], str]:
        if text is not None:
            (self.root / "product/.factory/factory.lock").write_text(text)
        output = self.root / "github_output"
        output.write_text("")
        env = {**os.environ, "GITHUB_OUTPUT": str(output), "EVENT": event, "BASE_REF": "develop"}
        done = subprocess.run(["bash", "-e", "-c", run_block(self.step(LOCK_STEP))], cwd=self.root, env=env,
                              capture_output=True, text=True)
        values = dict(line.split("=", 1) for line in output.read_text().splitlines() if "=" in line)
        return done.returncode, values, done.stdout + done.stderr

    # --- triggers and permissions (R1-4) ---

    def test_runs_as_on_the_base_branch_for_pull_requests(self) -> None:
        on = self.text[self.text.index("\non:\n"):self.text.index("\npermissions:")]
        self.assertIn("  pull_request_target:\n    branches: [develop]\n    types: [opened, synchronize, reopened]\n", on)
        self.assertIn("  push:\n    branches: [develop]\n", on)
        self.assertNotIn("  pull_request:\n", on)

    def test_token_is_read_only_and_no_secret_is_used(self) -> None:
        self.assertIn("\npermissions:\n  contents: read\n", self.text)
        self.assertNotIn("secrets.", self.text)
        self.assertNotIn("token:", self.text)
        self.assertEqual(self.text.count("permissions:"), 1)

    def test_job_name(self) -> None:
        self.assertIn("    name: Core sync\n", self.job)
        self.assertNotRegex(self.job, r"(?m)^    if:")

    # --- the head is data only (R1-4, R1-10) ---

    def test_checks_out_the_head_by_sha_without_credentials(self) -> None:
        first = self.steps[0]
        self.assertIn("actions/checkout@", first)
        self.assertIn("ref: ${{ github.event.pull_request.head.sha || github.sha }}", first)
        self.assertIn("path: product", first)
        self.assertIn("persist-credentials: false", first)

    def test_no_script_of_the_head_runs(self) -> None:
        for step in self.steps:
            for line in step.splitlines():
                self.assertNotRegex(line, r"(python3|bash|sh|uv run|node|npm)\s+(\./)?product/", line)
                self.assertNotIn("working-directory: product", line)
        self.assertIn("python3 -I -c", self.step(LOCK_STEP))

    # --- core: a constant repository at the lock's tag (R1-3) ---

    def test_checks_out_the_constant_core_at_the_tag(self) -> None:
        core = next(s for s in self.steps if "actions/checkout@" in s and "repository:" in s)
        self.assertIn("if: steps.lock.outputs.synced == 'true'", core)
        self.assertIn(f"repository: {CORE}\n", core + "\n")
        self.assertIn("ref: refs/tags/${{ steps.lock.outputs.tag }}", core)
        self.assertIn("path: core", core)
        self.assertIn("persist-credentials: false", core)
        self.assertNotIn("outputs.repository", self.text)

    def test_runs_the_product_mode_check(self) -> None:
        self.assertTrue(any("astral-sh/setup-uv@" in s and "steps.lock.outputs.synced == 'true'" in s for s in self.steps))
        check = self.steps[-1]
        self.assertIn("if: steps.lock.outputs.synced == 'true'", check)
        self.assertIn("uv run --no-project core/generator/factory_sync.py --root core --product product --check", check)

    def test_actions_are_pinned_by_sha(self) -> None:
        for line in self.job.splitlines():
            if "uses:" in line:
                self.assertRegex(line, r"uses: [\w./-]+@[0-9a-f]{40} # v\d")

    def test_managed_entry(self) -> None:
        stack = (ROOT / "stacks/common/stack.yaml").read_text(encoding="utf-8")
        self.assertIn("{from: stacks/common/managed/core-sync.yml, to: .github/workflows/core-sync.yml}", stack)
        self.assertIn("{from: scripts/ci/sync_exemption.py, to: scripts/ci/sync_exemption.py}", stack)
        self.assertNotIn("Core sync", (ROOT / "stacks/common/managed/ci.yml").read_text(encoding="utf-8"))

    # --- the lock step ---

    def test_no_lock_passes_with_the_notice(self) -> None:
        code, values, out = self.read_lock()
        self.assertEqual(code, 0, out)
        self.assertEqual(values.get("synced"), "false")
        self.assertIn("::notice title=Core sync::not synced yet", out)

    def test_unreleased_lock_passes_with_the_notice(self) -> None:
        code, values, out = self.read_lock(lock(None))
        self.assertEqual(code, 0, out)
        self.assertEqual(values.get("synced"), "false")
        self.assertIn("not synced yet", out)

    def test_released_lock_names_the_tag(self) -> None:
        code, values, out = self.read_lock(lock("v0.2.0"))
        self.assertEqual(code, 0, out)
        self.assertEqual(values, {"synced": "true", "tag": "v0.2.0"})

    def test_repository_of_the_lock_is_ignored(self) -> None:
        code, values, out = self.read_lock(lock("v0.2.0", "evil/ai-factory-core"))
        self.assertEqual(code, 0, out)
        self.assertNotIn("evil", out + json.dumps(values))

    def test_invalid_lock_fails(self) -> None:
        for text in ("{not json\n", lock("main"), lock("v0.2.0; rm -rf /"), lock("v0.2.0\n::warning::x")):
            with self.subTest(text=text):
                code, values, out = self.read_lock(text)
                self.assertNotEqual(code, 0)
                self.assertNotIn("synced=true", json.dumps(values))
                self.assertNotIn("rm -rf", out)  # R1-22: values are never echoed into a workflow command
                self.assertNotIn("::warning::x", out)

    # --- R2-8: a pull request cannot drop a released lock ---

    def product_repo(self, base_lock: str | None) -> None:
        product = self.root / "product"

        def git(*args: str) -> None:
            subprocess.run(["git", *args], cwd=product, env=GIT_ENV, check=True, capture_output=True)
        git("init", "-q", "-b", "develop")
        if base_lock is not None:
            (product / ".factory/factory.lock").write_text(base_lock)
        (product / "README.md").write_text("x\n")
        git("add", "-A")
        git("commit", "-q", "-m", "seed")
        git("update-ref", "refs/remotes/origin/develop", "HEAD")
        git("switch", "-q", "-c", "feat/2-x")
        lock_file = product / ".factory/factory.lock"
        if lock_file.exists():
            lock_file.unlink()
        git("add", "-A")
        git("commit", "-q", "--allow-empty", "-m", "head")

    def test_pull_request_dropping_a_released_lock_fails(self) -> None:
        self.product_repo(lock("v0.2.0"))
        code, values, out = self.read_lock(None, "pull_request_target")
        self.assertNotEqual(code, 0, out)
        self.assertIn("merge base", out)
        self.assertNotIn("synced=true", json.dumps(values))

    def test_pull_request_nulling_a_released_lock_fails(self) -> None:
        self.product_repo(lock("v0.2.0"))
        code, _, out = self.read_lock(lock(None), "pull_request_target")
        self.assertNotEqual(code, 0, out)

    def test_pull_request_over_an_invalid_base_lock_fails(self) -> None:
        # R4-5 of #268: an invalid base lock used to count as no released tag.
        for base in ("{not json\n", json.dumps({"schema": 1})):
            with self.subTest(base=base):
                for path in (self.root / "product").iterdir():
                    if path.name != ".factory":
                        subprocess.run(["rm", "-rf", str(path)], check=True)
                self.product_repo(base)
                code, values, out = self.read_lock(None, "pull_request_target")
                self.assertNotEqual(code, 0, out)
                self.assertIn("merge base is not valid", out)
                self.assertNotIn("synced", values)

    def test_pull_request_without_a_lock_on_either_side_passes(self) -> None:
        for base in (None, lock(None)):
            with self.subTest(base=base):
                for path in (self.root / "product").iterdir():
                    if path.name != ".factory":
                        subprocess.run(["rm", "-rf", str(path)], check=True)
                self.product_repo(base)
                code, values, out = self.read_lock(None, "pull_request_target")
                self.assertEqual(code, 0, out)
                self.assertEqual(values.get("synced"), "false")

    def test_symlinked_lock_fails(self) -> None:
        (self.root / "target.json").write_text(lock("v0.2.0"))
        (self.root / "product/.factory/factory.lock").symlink_to(self.root / "target.json")
        code, _, out = self.read_lock()
        self.assertNotEqual(code, 0, out)


class ExemptionFromTheMergeBase(unittest.TestCase):
    """R1-4: the three exempting checks run with the merge base's sync_exemption.py next to them."""

    CASES = (
        ("stacks/common/managed/ci.yml", "spec-artifacts", 'python3 "$dir/check_spec_artifacts.py"'),
        ("stacks/common/managed/review.yml", "review-record", 'python3 "$dir/check_review_record.py"'),
        ("stacks/common/managed/review.yml", "review-summary", 'python3 "$dir/review_summary.py"'),
        ("stacks/react/managed/ci.yml", "catalogue", 'python3 "$check"'),
    )

    def test_helper_comes_from_the_merge_base_only(self) -> None:
        for rel, name, command in self.CASES:
            with self.subTest(job=name):
                text = job(ROOT / rel, name)
                self.assertIn(BASE_HELPER, text)
                self.assertIn(command, text)
                self.assertNotIn("cp scripts/ci/sync_exemption.py", text)
                self.assertNotIn('cp "$helper"', text)
                self.assertNotIn("python3 scripts/ci/", text)


if __name__ == "__main__":
    unittest.main()
