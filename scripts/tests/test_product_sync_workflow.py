"""Core workflow `Product sync` (spec 266 US1, US2, FR-001–FR-003, FR-006, FR-007; plan D2; ADR-0021).

Reads .github/workflows/product-sync.yml as text (no YAML library in this CI job) and runs its
"Resolve the release" step on fixture events with a fake `gh`.

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = ROOT / ".github/workflows/product-sync.yml"
APP_TOKEN = "actions/create-github-app-token@"
PINNED = re.compile(r"^\s*(?:-\s+)?uses:\s+[\w.-]+/[\w./-]+@[0-9a-f]{40}\s+#\s+v\d", re.MULTILINE)


def job(text: str, name: str) -> str:
    match = re.search(rf"^  {name}:\n(?:(?:    .*|)\n)+", text, re.MULTILINE)
    assert match, f"no job {name}"
    return match.group(0)


def steps(text: str) -> list[str]:
    body = text[text.index("    steps:\n") + len("    steps:\n"):]
    return [("      - " + part).rstrip() for part in re.split(r"^      - ", body, flags=re.MULTILINE) if part.strip()]


def run_block(step: str) -> str:
    lines = step.splitlines()
    start = next(i for i, line in enumerate(lines) if line.strip() == "run: |")
    return "\n".join(line[10:] for line in lines[start + 1:]) + "\n"


class ProductSyncWorkflow(unittest.TestCase):
    def setUp(self) -> None:
        self.text = WORKFLOW.read_text(encoding="utf-8")
        self.preflight = steps(job(self.text, "preflight"))
        self.sync_job = job(self.text, "sync")
        self.sync = steps(self.sync_job)

    def step(self, steps_: list[str], name: str) -> str:
        return next(s for s in steps_ if f"name: {name}" in s)

    def test_name_and_triggers(self) -> None:
        self.assertIn("\nname: Product sync\n", "\n" + self.text)
        on = self.text[self.text.index("\non:\n"):self.text.index("\npermissions:")]
        self.assertIn("  release:\n    types: [published]\n", on)
        self.assertIn("  workflow_dispatch:\n", on)
        self.assertNotRegex(on, r"pull_request|push:|schedule|workflow_run")
        self.assertNotRegex(self.text, r"(?m)^\s+pull_request")

    def test_dispatch_inputs(self) -> None:
        self.assertRegex(self.text, r"tag:\n\s+description: .+\n\s+required: true\n\s+type: string")
        self.assertRegex(self.text, r"dry_run:\n\s+description: .+\n\s+required: false\n\s+type: boolean\n\s+default: true\n")
        self.assertRegex(self.text, r"product:\n\s+description: .+\n\s+required: false\n\s+type: string")

    def test_token_reads_only(self) -> None:
        self.assertIn("\npermissions:\n  contents: read\n\n", self.text)
        self.assertEqual(self.text.count("permissions:"), 1, "no job widens GITHUB_TOKEN")

    def test_concurrency_per_tag_never_cancelled(self) -> None:
        self.assertIn("group: product-sync-${{ github.event.release.tag_name || inputs.tag }}", self.text)
        self.assertIn("cancel-in-progress: false", self.text)

    def test_actions_pinned_by_sha(self) -> None:
        uses = re.findall(r"^\s*(?:-\s+)?uses:.*$", self.text, re.MULTILINE)
        self.assertTrue(uses)
        for line in uses:
            self.assertRegex(line, PINNED, line)

    def test_secrets_only_in_app_token_steps(self) -> None:
        for step in self.preflight + self.sync:
            if "secrets." in step:
                self.assertIn(f"uses: {APP_TOKEN}", step)
        self.assertEqual(self.text.count("secrets."), 2)
        self.assertEqual(self.text.count("private-key: ${{ secrets.SYNC_APP_PRIVATE_KEY }}"), 2)
        self.assertEqual(self.text.count("client-id: ${{ vars.SYNC_APP_CLIENT_ID }}"), 2)

    def test_no_expression_inside_run_blocks(self) -> None:
        for step in self.preflight + self.sync:
            if "run: |" in step:
                self.assertNotIn("${{", run_block(step), step.splitlines()[0])

    def test_preflight_checks_list_and_installation(self) -> None:
        self.assertIn("python3 scripts/ci/sync_products.py check", self.text)
        self.assertIn('sync_products.py matrix --product "$PRODUCT"', self.text)
        token = next(s for s in self.preflight if APP_TOKEN in s)
        self.assertIn("permission-metadata: read", token)
        self.assertNotIn("write", token)
        check = self.step(self.preflight, "The sync App is installed on every listed product")
        self.assertIn("/installation/repositories", check)
        self.assertIn("sync_products.py preflight --installed", check)
        self.assertNotIn("persist-credentials: true", self.text)

    def test_sync_matrix_and_scoped_token(self) -> None:
        self.assertIn("needs: preflight", self.sync_job)
        self.assertIn("fail-fast: false", self.sync_job)
        self.assertIn("matrix: ${{ fromJSON(needs.preflight.outputs.matrix) }}", self.sync_job)
        token = next(s for s in self.sync if APP_TOKEN in s)
        self.assertIn("repositories: ${{ matrix.name }}", token)
        for permission in ("contents", "pull-requests", "issues", "workflows"):
            self.assertIn(f"permission-{permission}: write", token)
        self.assertEqual(len(re.findall(r"permission-[a-z-]+:", token)), 4)

    def test_core_is_the_tag_without_credentials(self) -> None:
        core = self.step(self.sync, "Core at the release tag")
        self.assertIn("ref: refs/tags/${{ needs.preflight.outputs.tag }}", core)
        self.assertIn("persist-credentials: false", core)
        self.assertIn("fetch-depth: 0", core)
        self.assertNotIn("token:", core)
        self.assertNotIn("repository:", core, "core is this repository")
        product = self.step(self.sync, "Product develop")
        self.assertIn("token: ${{ steps.app.outputs.token }}", product)
        self.assertIn("ref: develop", product)

    def test_app_token_only_in_sync_steps(self) -> None:
        names = [s.splitlines()[0] for s in self.sync if "steps.app.outputs.token" in s]
        self.assertEqual(len(names), 3, names)
        for step in self.sync[:self.sync.index(next(s for s in self.sync if APP_TOKEN in s))]:
            self.assertNotIn("steps.app.outputs", step)

    def test_bot_identity(self) -> None:
        step = self.step(self.sync, "Commit as the sync App")
        self.assertIn('git -C product config user.name "${SLUG}[bot]"', step)
        self.assertIn('"${id}+${SLUG}[bot]@users.noreply.github.com"', step)

    def test_sync_command_and_dry_run(self) -> None:
        step = self.step(self.sync, "factory sync")
        block = run_block(step)
        self.assertIn("args=(--root core --product product)", block)
        self.assertIn('if [ "$DRY_RUN" = true ]; then mode="dry run"; else mode="pull request"; args+=(--pr); fi', block)
        self.assertEqual(len(re.findall(r"--pr\b", block)), 1, "--pr only outside a dry run")
        self.assertIn('uv run --no-project core/generator/factory_sync.py "${args[@]}"', block)
        self.assertNotIn("--unreleased", block)
        self.assertIn("GH_TOKEN: ${{ steps.app.outputs.token }}", step)
        self.assertIn("$GITHUB_STEP_SUMMARY", block)
        self.assertIn("diff --cached --stat", block)
        self.assertRegex(block, r"1\) echo \"::error title=Product sync::\$PRODUCT: conflicts")
        self.assertRegex(block, r"2\) echo \"::error title=Product sync::\$PRODUCT: refused")
        self.assertIn('exit "$rc"', block)
        summary = block[block.index("{\n"):block.index('} >> "$GITHUB_STEP_SUMMARY"')]
        for rc in ("1", "2"):
            self.assertRegex(summary, rf"{rc}\) echo \".*\[docs/runbooks/product-sync\.md\]", f"exit {rc} summary links the runbook")

    def test_every_job_writes_a_summary(self) -> None:
        pre = self.step(self.preflight, "Preflight summary")
        self.assertIn("if: always()", pre)
        self.assertIn("$GITHUB_STEP_SUMMARY", run_block(pre))
        self.assertIs(self.preflight[-1], pre, "the summary is the preflight's last step")
        late = self.step(self.sync, "Summary when the sync did not run")
        self.assertIn("if: failure() && steps.sync.outcome == 'skipped'", late)
        self.assertIn("$GITHUB_STEP_SUMMARY", run_block(late))
        self.assertIn("id: sync", self.step(self.sync, "factory sync"))
        self.assertIs(self.sync[-1], late)

    # the resolve step on fixture events

    def resolve(self, event: str, **env: str) -> tuple[int, str, str]:
        block = run_block(self.step(self.preflight, "Resolve the release"))
        with tempfile.TemporaryDirectory() as tmp:
            bin_dir = Path(tmp, "bin")
            bin_dir.mkdir()
            gh = bin_dir / "gh"
            gh.write_text('#!/usr/bin/env bash\n[ -n "${FAKE_RELEASE:-}" ] || exit 1\necho "$FAKE_RELEASE"\n')
            gh.chmod(0o755)
            output = Path(tmp, "out")
            output.write_text("")
            base = {"EVENT": event, "RELEASE_TAG": "", "RELEASE_PRERELEASE": "", "RELEASE_DRAFT": "",
                    "INPUT_TAG": "", "INPUT_DRY_RUN": "", "GH_TOKEN": "x", "GITHUB_REPOSITORY": "o/r"}
            done = subprocess.run(["bash", "-c", block], capture_output=True, text=True,
                                  env={**os.environ, **base, **env, "GITHUB_OUTPUT": str(output),
                                       "PATH": f"{bin_dir}:{os.environ['PATH']}"})
            return done.returncode, output.read_text(), done.stdout + done.stderr

    def test_release_event_is_never_a_dry_run(self) -> None:
        rc, out, log = self.resolve("release", RELEASE_TAG="v0.2.0", RELEASE_PRERELEASE="false",
                                    RELEASE_DRAFT="false", INPUT_DRY_RUN="true")
        self.assertEqual(rc, 0, log)
        self.assertEqual(out, "tag=v0.2.0\ndry_run=false\n")

    def test_release_refuses_prerelease_draft_and_bad_tag(self) -> None:
        for env in ({"RELEASE_TAG": "v0.2.0", "RELEASE_PRERELEASE": "true", "RELEASE_DRAFT": "false"},
                    {"RELEASE_TAG": "v0.2.0", "RELEASE_PRERELEASE": "false", "RELEASE_DRAFT": "true"},
                    {"RELEASE_TAG": "v0.2.0-rc.1", "RELEASE_PRERELEASE": "false", "RELEASE_DRAFT": "false"},
                    {"RELEASE_TAG": "0.2.0", "RELEASE_PRERELEASE": "false", "RELEASE_DRAFT": "false"}):
            with self.subTest(env=env):
                rc, out, log = self.resolve("release", **env)
                self.assertEqual(rc, 1, log)
                self.assertEqual(out, "")
                self.assertIn("::error title=Product sync::", log)

    def test_dispatch_keeps_the_dry_run_input(self) -> None:
        rc, out, log = self.resolve("workflow_dispatch", INPUT_TAG="v0.2.0", INPUT_DRY_RUN="true", FAKE_RELEASE="false false")
        self.assertEqual((rc, out), (0, "tag=v0.2.0\ndry_run=true\n"), log)
        rc, out, log = self.resolve("workflow_dispatch", INPUT_TAG="v0.2.0", INPUT_DRY_RUN="false", FAKE_RELEASE="false false")
        self.assertEqual((rc, out), (0, "tag=v0.2.0\ndry_run=false\n"), log)

    def test_dispatch_refuses_bad_tag_missing_release_and_prerelease(self) -> None:
        for env in ({"INPUT_TAG": "main", "FAKE_RELEASE": "false false"},
                    {"INPUT_TAG": "v0.2.0; echo x", "FAKE_RELEASE": "false false"},
                    {"INPUT_TAG": "v0.2.0"},
                    {"INPUT_TAG": "v0.2.0", "FAKE_RELEASE": "true false"},
                    {"INPUT_TAG": "v0.2.0", "FAKE_RELEASE": "false true"}):
            with self.subTest(env=env):
                rc, out, log = self.resolve("workflow_dispatch", INPUT_DRY_RUN="true", **env)
                self.assertEqual(rc, 1, log)
                self.assertEqual(out, "")


if __name__ == "__main__":
    unittest.main()
