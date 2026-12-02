"""The "Render the new baselines" step of core `Template smoke` and the product job `Web`
(issue #70, spec 070 FR-004, AC US2/3): the step's own failure shows, and the job summary says
whether there are new baselines to accept or why there are none.

The step's script is taken from each workflow and run, as GitHub runs it, under
`bash -e -o pipefail`, with a stub `npx` that renders images or fails, the way
`npx playwright test --update-snapshots=changed` would. Without any screenshot directory the
count is 0 and the summary still says why (issue #76, R3-1 of #70).
"""

import os
import stat
import subprocess
import tempfile
import textwrap
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORKFLOWS = {
    "core Template smoke": ROOT / ".github/workflows/ci.yml",
    "product Web": ROOT / "stacks/react/managed/ci.yml",
}
STEP = "- name: Render the new baselines"


def step_script(workflow: Path) -> str:
    """The `run: |` block of the render step, dedented."""
    lines = workflow.read_text(encoding="utf-8").splitlines()
    start = next(i for i, line in enumerate(lines) if line.strip() == STEP)
    run = next(i for i in range(start, len(lines)) if lines[i].strip() == "run: |")
    indent = len(lines[run]) - len(lines[run].lstrip()) + 2
    body = []
    for line in lines[run + 1 :]:
        if line.strip() and len(line) - len(line.lstrip()) < indent:
            break
        body.append(line)
    return textwrap.dedent("\n".join(body)) + "\n"


def stub_npx(directory: Path, images: int, status: int) -> None:
    """An `npx` that writes `images` new baselines (creating their directory only then), then
    exits with `status`."""
    script = directory / "npx"
    script.write_text(
        "#!/bin/sh\n"
        + ("mkdir -p e2e/__screenshots__/states.spec.ts\n" if images else "")
        + f"i=0; while [ $i -lt {images} ]; do touch e2e/__screenshots__/states.spec.ts/state-$i-light.png; i=$((i+1)); done\n"
        f"exit {status}\n",
        encoding="utf-8",
    )
    script.chmod(script.stat().st_mode | stat.S_IEXEC)


class RenderBaselinesStep(unittest.TestCase):
    def run_step(self, workflow: Path, *, images: int, status: int, test_results: bool = True,
                 baselines: bool = True):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            web, bin_dir, runner_temp = tmp_path / "web", tmp_path / "bin", tmp_path / "runner"
            for directory in (web, bin_dir, runner_temp):
                directory.mkdir()
            if baselines:  # an existing baseline older than the run is not counted
                old = web / "e2e/__screenshots__/tasks.spec.ts/old-light.png"
                old.parent.mkdir(parents=True)
                old.touch()
                os.utime(old, (1, 1))
            if test_results:
                (web / "test-results").mkdir()
            stub_npx(bin_dir, images, status)
            output, summary = tmp_path / "output", tmp_path / "summary"
            env = {
                "PATH": f"{bin_dir}:/usr/bin:/bin",
                "RUNNER_TEMP": str(runner_temp),
                "GITHUB_OUTPUT": str(output),
                "GITHUB_STEP_SUMMARY": str(summary),
                "GITHUB_RUN_ID": "123",
                "CI": "true",
            }
            done = subprocess.run(
                ["bash", "-e", "-o", "pipefail", "-c", step_script(workflow)], cwd=web, env=env, capture_output=True, text=True
            )
            return (
                done.returncode,
                output.read_text(encoding="utf-8") if output.exists() else "",
                summary.read_text(encoding="utf-8") if summary.exists() else "",
                done.stdout,
            )

    def test_new_baselines_are_counted_and_named_in_the_summary(self):
        for name, workflow in WORKFLOWS.items():
            with self.subTest(name):
                code, output, summary, _ = self.run_step(workflow, images=3, status=0)
                self.assertEqual(code, 0)
                self.assertIn("images=3", output)
                self.assertIn("### Visual baselines", summary)
                self.assertIn("New baselines: 3 images", summary)
                self.assertIn("npm run e2e:accept -- 123", summary)

    def test_no_images_says_the_failure_was_not_a_screenshot(self):
        for name, workflow in WORKFLOWS.items():
            with self.subTest(name):
                code, output, summary, _ = self.run_step(workflow, images=0, status=0)
                self.assertEqual(code, 0)
                self.assertIn("images=0", output)
                self.assertIn("No new baselines: the re-render passed without changing an image", summary)

    def test_a_failed_re_render_fails_the_step_and_says_why(self):
        for name, workflow in WORKFLOWS.items():
            with self.subTest(name):
                code, output, summary, stdout = self.run_step(workflow, images=1, status=1)
                self.assertEqual(code, 1)
                self.assertIn("images=1", output)
                self.assertIn("The re-render failed (exit 1)", summary)
                self.assertIn("::error title=Render the new baselines::", stdout)

    def test_a_run_that_stopped_before_a_comparison_says_so(self):
        for name, workflow in WORKFLOWS.items():
            with self.subTest(name):
                code, output, summary, stdout = self.run_step(workflow, images=2, status=0, test_results=False)
                self.assertEqual(code, 1)
                self.assertIn("images=0", output)
                self.assertIn("the tests stopped before a screenshot comparison", summary)
                self.assertIn("::error", stdout)

    def test_without_a_screenshot_directory_the_count_is_0_and_the_summary_says_why(self):
        for name, workflow in WORKFLOWS.items():
            with self.subTest(name, re_render="passes"):
                code, output, summary, _ = self.run_step(workflow, images=0, status=0, baselines=False)
                self.assertEqual(code, 0)
                self.assertIn("images=0", output)
                self.assertIn("### Visual baselines", summary)
                self.assertIn("No new baselines: the re-render passed without changing an image", summary)
            with self.subTest(name, re_render="fails"):
                code, output, summary, stdout = self.run_step(workflow, images=0, status=1, baselines=False)
                self.assertEqual(code, 1)
                self.assertIn("images=0", output)
                self.assertIn("The re-render failed (exit 1)", summary)
                self.assertIn("0 new or changed images", summary)
                self.assertIn("::error title=Render the new baselines::", stdout)

    def test_the_upload_runs_only_when_images_were_rendered(self):
        for name, workflow in WORKFLOWS.items():
            with self.subTest(name):
                text = workflow.read_text(encoding="utf-8")
                upload = text[text.index("- name: Upload the new baselines") :]
                self.assertIn("fromJSON(steps.render.outputs.images || '0') > 0", upload.splitlines()[1])
                self.assertIn("if-no-files-found: error", upload.split("\n\n")[0])
                self.assertNotIn("|| true", text[text.index(STEP) : text.index("- name: Upload the new baselines")])


if __name__ == "__main__":
    unittest.main()
