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


LINT = ("eslint . --max-warnings=0 && node scripts/tokens.mjs --check && node scripts/check-catalogue.mjs"
        " && node scripts/check-licenses.mjs")


class CatalogueChanges(unittest.TestCase):
    @staticmethod
    def package(lint: str, **deps: str) -> str:
        return json.dumps({"name": "web", "scripts": {"lint": lint}, "dependencies": deps}, indent=2) + "\n"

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

    def test_added_catalogue_file_fails(self) -> None:
        self.change("web/src/components/ui/date-picker.tsx")
        self.assertEqual(self.run_check("--head-branch", "feat/2-x").returncode, 1)

    def test_removed_catalogue_file_fails(self) -> None:
        self.git("rm", "-q", "web/src/components/ui/button.tsx")
        self.git("commit", "-q", "-m", "feat: #2 remove")
        self.assertEqual(self.run_check("--head-branch", "feat/2-x").returncode, 1)

    def test_product_tokens_and_enforcement_files_fail(self) -> None:
        for rel in ("web/src/styles/brand.css", ".factory/design/DESIGN.md", "web/scripts/tokens.mjs", "web/scripts/check-licenses.mjs", "web/eslint.config.js",
                    ".github/workflows/react.yml", "scripts/ci/check_catalogue_changes.py"):
            with self.subTest(rel=rel):
                self.git("reset", "-q", "--hard", "develop")
                self.change(rel)
                done = self.run_check("--head-branch", "feat/2-x")
                self.assertEqual(done.returncode, 1)
                self.assertIn(rel, done.stderr)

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
            LINT + "; true",
        ):
            with self.subTest(lint=lint):
                self.git("reset", "-q", "--hard", "develop")
                self.write("web/package.json", self.package(lint))
                self.git("add", "-A")
                self.git("commit", "-q", "-m", "feat: #2 faster lint")
                done = self.run_check("--head-branch", "feat/2-x")
                self.assertEqual(done.returncode, 1)
                self.assertIn("the lint script must be", done.stderr)

    def commit_file(self, rel: str, text: str) -> None:
        self.write(rel, text)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "feat: #2 change")

    def test_disabling_a_catalogue_rule_fails(self) -> None:
        for comment in (
            "// eslint-disable-next-line no-restricted-imports",
            "/* eslint-disable no-restricted-syntax */",
            "{/* eslint-disable-line better-tailwindcss/no-restricted-classes -- brand */}",
            "/* eslint-disable */",
            '/* eslint no-restricted-imports: "off" */',
            "/* eslint no-restricted-syntax: 0, react-hooks/rules-of-hooks: 0 */",
            "// eslint-disable-next-line import-x/no-restricted-paths",
            "/*\n eslint-disable no-restricted-imports\n*/",
            '/*\n  eslint no-restricted-syntax: "off"\n*/',
        ):
            with self.subTest(comment=comment):
                self.git("reset", "-q", "--hard", "develop")
                self.commit_file("web/src/features/tasks/Probe.tsx", f"{comment}\nexport const x = 1;\n")
                done = self.run_check("--head-branch", "feat/2-x")
                self.assertEqual(done.returncode, 1, comment)
                self.assertIn("switches off a guarded lint rule", done.stderr)

    def test_disabling_another_rule_passes(self) -> None:
        self.commit_file("web/src/features/tasks/Probe.tsx", "// eslint-disable-next-line react-hooks/exhaustive-deps\n")
        self.assertEqual(self.run_check("--head-branch", "feat/2-x").returncode, 0)

    def test_quoted_path_is_scanned(self) -> None:
        self.commit_file("web/src/features/tâches/Probe.tsx", "/* eslint-disable */\n")
        self.assertEqual(self.run_check("--head-branch", "feat/2-x").returncode, 1)

    def test_url_and_jsdoc_comments_pass(self) -> None:
        self.commit_file(
            "web/src/features/tasks/Probe.ts",
            '/** eslint-disable is not a directive in JSDoc */\nexport const url = "https://example.com"; // eslint is a tool\n',
        )
        self.assertEqual(self.run_check("--head-branch", "feat/2-x").returncode, 0)

    def test_eslint_word_in_code_passes(self) -> None:
        self.commit_file("web/src/features/tasks/Probe.ts", 'import js from "@eslint/js";\nexport const x = js;\n')
        self.assertEqual(self.run_check("--head-branch", "feat/2-x").returncode, 0)

    def test_nested_eslint_config_fails(self) -> None:
        self.commit_file("web/src/features/eslint.config.js", "export default [];\n")
        done = self.run_check("--head-branch", "feat/2-x")
        self.assertEqual(done.returncode, 1)
        self.assertIn("an ESLint configuration besides web/eslint.config.js", done.stderr)

    def test_sync_branch_passes(self) -> None:
        self.change("web/src/components/ui/button.tsx", ".factory/ui.lock.json")
        done = self.run_check("--head-branch", "sync/core-abc123")
        self.assertEqual(done.returncode, 0)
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
        self.assertEqual(LINT, module.LINT)

    def test_bad_base_is_a_usage_error(self) -> None:
        self.assertEqual(self.run_check("--base", "no-such-ref").returncode, 2)


if __name__ == "__main__":
    unittest.main()
