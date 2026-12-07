"""Product CI check `Catalogue` (spec 062 FR-003, SC-001; FR-20, ADR-0031).

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CHECK = Path(__file__).resolve().parents[1] / "ci" / "check_catalogue_changes.py"
ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}


LINT = ("eslint . --max-warnings=0 --no-inline-config -c eslint.config.js && node scripts/tokens.mjs --check"
        " && node scripts/check-catalogue.mjs && node scripts/check-licenses.mjs")


class CatalogueChanges(unittest.TestCase):
    @staticmethod
    def package(lint: str, extra: dict[str, str] | None = None, **deps: str) -> str:
        template = json.loads((CHECK.parents[2] / "stacks/react/template/package.json").read_text(encoding="utf-8"))
        scripts = {**template["scripts"], "lint": lint, **(extra or {})}
        return json.dumps({"name": "web", "scripts": scripts, "dependencies": deps}, indent=2) + "\n"

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.git("init", "-q", "-b", "develop")
        for rel in ("web/src/components/ui/button.tsx", "web/src/styles/globals.css", ".factory/ui.lock.json",
                    ".factory/design/DESIGN.md", "web/src/features/tasks/TasksPage.tsx", "web/scripts/tokens.mjs",
                    ".github/workflows/react.yml", "scripts/ci/check_catalogue_changes.py"):
            self.write(rel, "v1\n")
        self.write("web/package.json", self.package(LINT))
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "seed")
        self.git("switch", "-q", "-c", "feat/2-x")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def git(self, *args: str) -> str:
        return subprocess.run(["git", *args], cwd=self.root, env=ENV, check=True, capture_output=True, text=True).stdout

    def write(self, rel: str, text: str) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def change(self, *rels: str) -> None:
        for rel in rels:
            self.write(rel, "v2\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "feat: #2 change")

    def run_check(self, *extra: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, str(CHECK), "--base", "develop", *extra], cwd=self.root,
                              capture_output=True, text=True)

    def test_feature_change_passes(self) -> None:
        self.change("web/src/features/tasks/TasksPage.tsx")
        done = self.run_check("--head-branch", "feat/2-x")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("ok", done.stdout)

    def test_catalogue_file_change_fails_and_names_it(self) -> None:
        self.change("web/src/components/ui/button.tsx")
        done = self.run_check("--head-branch", "feat/2-x")
        self.assertEqual(done.returncode, 1)
        self.assertIn("web/src/components/ui/button.tsx", done.stderr)
        self.assertIn("owned by ai-factory-core", done.stderr)

    def test_file_and_lock_changed_together_still_fail(self) -> None:
        self.change("web/src/components/ui/button.tsx", ".factory/ui.lock.json")
        done = self.run_check("--head-branch", "feat/2-x")
        self.assertEqual(done.returncode, 1)
        self.assertIn(".factory/ui.lock.json", done.stderr)

    def test_lock_only_change_fails(self) -> None:
        self.change(".factory/ui.lock.json")
        self.assertEqual(self.run_check("--head-branch", "feat/2-x").returncode, 1)

    def test_block_change_fails_and_names_it(self) -> None:
        self.change("web/src/components/blocks/data-table/toolbar.tsx")
        done = self.run_check("--head-branch", "feat/2-x")
        self.assertEqual(done.returncode, 1)
        self.assertIn("web/src/components/blocks/data-table/toolbar.tsx", done.stderr)

    def test_added_catalogue_file_fails(self) -> None:
        self.change("web/src/components/ui/date-picker.tsx")
        self.assertEqual(self.run_check("--head-branch", "feat/2-x").returncode, 1)

    def test_removed_catalogue_file_fails(self) -> None:
        self.git("rm", "-q", "web/src/components/ui/button.tsx")
        self.git("commit", "-q", "-m", "feat: #2 remove")
        self.assertEqual(self.run_check("--head-branch", "feat/2-x").returncode, 1)

    def test_product_tokens_and_enforcement_files_fail(self) -> None:
        for rel in ("web/src/styles/brand.css", ".factory/design/DESIGN.md", "web/scripts/tokens.mjs", "web/scripts/check-licenses.mjs", "web/scripts/check-bundle.mjs",
                    "web/vite.config.ts", ".factory/design/UX.md", "web/eslint.config.js",
                    ".github/workflows/react.yml", "scripts/ci/check_catalogue_changes.py",
                    # end-to-end gates (spec 061 FR-008, SC-004)
                    "web/e2e/state.ts", "web/playwright.config.ts", "web/scripts/baselines.mjs",
                    "web/scripts/e2e-shots.mjs", "web/e2e/__screenshots__/catalogue.spec.ts/at-rest-light.png"):
            with self.subTest(rel=rel):
                self.git("reset", "-q", "--hard", "develop")
                self.change(rel)
                done = self.run_check("--head-branch", "feat/2-x")
                self.assertEqual(done.returncode, 1)
                self.assertIn(rel, done.stderr)

    def test_product_baselines_and_specs_pass(self) -> None:
        # A product's own screens and their baselines change with the product (spec 061 US3).
        self.change("web/e2e/tasks.spec.ts", "web/e2e/__screenshots__/tasks.spec.ts/no-results-light.png")
        self.assertEqual(self.run_check("--head-branch", "feat/2-x").returncode, 0)

    def test_product_fixed_time_passes(self) -> None:
        # The product owns the fixed time of its end-to-end tests (#146); state.ts stays protected.
        self.change("web/e2e/clock.ts")
        self.assertEqual(self.run_check("--head-branch", "feat/2-x").returncode, 0)

    def test_removed_baseline_script_fails(self) -> None:
        scripts = {"e2e:update": None}
        template = json.loads((CHECK.parents[2] / "stacks/react/template/package.json").read_text(encoding="utf-8"))
        kept = {name: value for name, value in template["scripts"].items() if name not in scripts}
        self.write("web/package.json", json.dumps({"name": "web", "scripts": kept}, indent=2) + "\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "feat: #2 drop a script")
        done = self.run_check("--head-branch", "feat/2-x")
        self.assertEqual(done.returncode, 1)
        self.assertIn("e2e:update", done.stderr)

    def test_new_dependency_passes(self) -> None:
        self.write("web/package.json", self.package(LINT, dayjs="1.11.0"))
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "feat: #2 add a dependency")
        self.assertEqual(self.run_check("--head-branch", "feat/2-x").returncode, 0)

    def test_weakened_lint_script_fails(self) -> None:
        for lint in (
            "eslint . && node scripts/check-licenses.mjs",
            LINT.replace("node scripts/check-catalogue.mjs", "node scripts/check-catalogue.mjs || true"),
            LINT.replace("--max-warnings=0", "--max-warnings=9999"),
            LINT.replace(" --no-inline-config", ""),
            LINT.replace(" -c eslint.config.js", ""),
            LINT + "; true",
        ):
            with self.subTest(lint=lint):
                self.git("reset", "-q", "--hard", "develop")
                self.write("web/package.json", self.package(lint))
                self.git("add", "-A")
                self.git("commit", "-q", "-m", "feat: #2 faster lint")
                done = self.run_check("--head-branch", "feat/2-x")
                self.assertEqual(done.returncode, 1)
                self.assertIn("the script `lint` must be", done.stderr)

    def test_added_lifecycle_script_fails(self) -> None:
        for name in ("prelint", "postinstall", "prepare"):
            with self.subTest(name=name):
                self.git("reset", "-q", "--hard", "develop")
                self.write("web/package.json", self.package(LINT, {name: "echo 'export default []' > eslint.config.js"}))
                self.git("add", "-A")
                self.git("commit", "-q", "-m", "feat: #2 script")
                done = self.run_check("--head-branch", "feat/2-x")
                self.assertEqual(done.returncode, 1)
                self.assertIn(f"the script `{name}` must be", done.stderr)

    def test_sync_branch_is_checked(self) -> None:
        # a branch name alone exempts nothing: only an exempt sync pull request does (ADR-0042, ADR-0064);
        # the decided name sync/<issue>-core-vX.Y.Z without a sync commit (no manifest, no lock)
        self.change("web/src/components/ui/button.tsx", ".factory/ui.lock.json")
        done = self.run_check("--head-branch", "sync/12-core-v0.2.0")
        self.assertEqual(done.returncode, 1)
        self.assertIn("web/src/components/ui/button.tsx", done.stderr)

    def sync_commit(self, *extra: str, tag: str = "v0.2.0") -> None:
        self.git("switch", "-q", "-c", "sync/57-core-v0.2.0", "develop")
        files = {rel: "a" * 64 for rel in ("web/src/components/ui/button.tsx", ".factory/ui.lock.json")}
        self.write(".factory/manifest.json", json.dumps({"schema": 1, "core": {"tag": tag, "commit": "0" * 40},
                                                         "files": files}) + "\n")
        self.write(".factory/factory.lock", json.dumps({"schema": 1, "core": {
            "repository": "o/ai-factory-core", "tag": tag, "commit": "0" * 40}}) + "\n")
        self.change(*files, *extra)

    def test_exempt_sync_pull_request_is_skipped(self) -> None:
        self.sync_commit()
        done = self.run_check("--head-branch", "sync/57-core-v0.2.0")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("skipped (sync pull request from core, ADR-0064)", done.stdout)

    def test_sync_pull_request_with_an_extra_file_is_checked(self) -> None:
        self.sync_commit("web/src/styles/globals.css")
        done = self.run_check("--head-branch", "sync/57-core-v0.2.0")
        self.assertEqual(done.returncode, 1)
        self.assertIn("web/src/styles/globals.css", done.stderr)

    def test_sync_pull_request_with_another_lock_tag_is_checked(self) -> None:
        self.sync_commit(tag="v0.3.0")
        self.assertEqual(self.run_check("--head-branch", "sync/57-core-v0.2.0").returncode, 1)

    def test_exempt_change_on_another_head_is_checked(self) -> None:
        self.sync_commit()
        self.assertEqual(self.run_check("--head-branch", "sync/57-x").returncode, 1)

    def test_check_copied_without_a_helper_exempts_nothing(self) -> None:
        # a merge base without sync_exemption.py (the first sync): the one-time override (ADR-0064)
        self.sync_commit()
        with tempfile.TemporaryDirectory() as temp:
            (Path(temp) / CHECK.name).write_text(CHECK.read_text(encoding="utf-8"), encoding="utf-8")
            done = subprocess.run([sys.executable, str(Path(temp) / CHECK.name), "--base", "develop", "--head-branch",
                                   "sync/57-core-v0.2.0"], cwd=self.root, capture_output=True, text=True)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("web/src/components/ui/button.tsx", done.stderr)

    def test_check_copied_with_the_helper_runs_outside_the_repository(self) -> None:
        # product CI copies the merge-base check and the helper next to each other into $RUNNER_TEMP
        self.sync_commit()
        with tempfile.TemporaryDirectory() as temp:
            for script in (CHECK, CHECK.parent / "sync_exemption.py"):
                (Path(temp) / script.name).write_text(script.read_text(encoding="utf-8"), encoding="utf-8")
            done = subprocess.run([sys.executable, str(Path(temp) / CHECK.name), "--base", "develop", "--head-branch",
                                   "sync/57-core-v0.2.0"], cwd=self.root, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("skipped", done.stdout)

    def test_release_into_main_skipped(self) -> None:
        self.change("web/src/components/ui/button.tsx")
        done = self.run_check("--target-branch", "main", "--head-branch", "develop")
        self.assertEqual(done.returncode, 0)
        self.assertIn("skipped", done.stdout)

    def test_hotfix_into_main_is_checked(self) -> None:
        self.change("web/src/components/ui/button.tsx", ".factory/ui.lock.json")
        done = self.run_check("--target-branch", "main", "--head-branch", "hotfix/9-x")
        self.assertEqual(done.returncode, 1)
        self.assertIn("web/src/components/ui/button.tsx", done.stderr)

    def test_change_on_the_base_after_branching_is_not_counted(self) -> None:
        self.change("web/src/features/tasks/TasksPage.tsx")
        self.git("switch", "-q", "develop")
        self.change("web/src/components/ui/button.tsx")  # e.g. a sync merged into develop
        self.git("switch", "-q", "feat/2-x")
        self.assertEqual(self.run_check("--head-branch", "feat/2-x").returncode, 0)

    def test_lint_matches_the_template(self) -> None:
        import importlib.util

        spec = importlib.util.spec_from_file_location("check_catalogue_changes", CHECK)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        template = json.loads((CHECK.parents[2] / "stacks/react/template/package.json").read_text(encoding="utf-8"))
        self.assertEqual(module.LINT, template["scripts"]["lint"])
        self.assertEqual(module.SCRIPTS, template["scripts"])
        self.assertEqual(LINT, module.LINT)

    def test_bad_base_is_a_usage_error(self) -> None:
        self.assertEqual(self.run_check("--base", "no-such-ref").returncode, 2)


if __name__ == "__main__":
    unittest.main()
