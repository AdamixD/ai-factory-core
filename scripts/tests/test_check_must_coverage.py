"""CI step `MUST coverage` (constitution VI, ADR-0016, ADR-0058; spec 167 US1): scripts/ci/check_must_coverage.py.

Fixture repositories in temporary directories hold policies, a common layer, stack packages,
workflows and tests. The script needs PyYAML and the generator's dependencies: CI runs this
module in the `MUST coverage` step with `uv run --with pyyaml --with skills-ref`; the plain
`python3 -m unittest discover` of the Python checks skips it when they are missing.
"""

from __future__ import annotations

import importlib.util
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

CORE = Path(__file__).resolve().parents[2]
SCRIPT = CORE / "scripts/ci/check_must_coverage.py"
DEPENDENCIES = all(importlib.util.find_spec(name) for name in ("yaml", "skills_ref"))


def policy(domain: str, applies: str, rules: list[tuple[str, str, str]], scope: str = "org") -> str:
    """A POLICY.md; each rule is (ID, level, note) with note '' or 'scope: …'."""
    intro = "Always on: no path to match.\n\n" if applies == "always" else ""
    body = ""
    for rule_id, level, note in rules:
        mark = f" ({note})" if note else ""
        body += f"### {rule_id}\n**{level}**{mark} – A rule.\n\n```text\n# Incorrect\na\n# Correct\nb\n```\nRationale: because.\n\n"
    return f"---\ndomain: {domain}\nscope: {scope}\napplies-to: {applies}\nversion: 0.1.0\n---\n# Policy: {domain}\n\n{intro}{body}"


def workflow(*steps: str) -> str:
    lines = "".join(f"      - name: {step}\n        run: 'true'\n" for step in steps)
    return f"name: ci\non: push\njobs:\n  check:\n    runs-on: ubuntu-latest\n    steps:\n{lines}"


@unittest.skipUnless(DEPENDENCIES, "needs PyYAML and skills-ref (CI step `MUST coverage` runs it through uv)")
class MustCoverage(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp())
        self.write(".factory/factory.yaml", "schema: 1\nproduct: core\nkind: core\nstacks: []\n")
        self.write(
            "stacks/common/stack.yaml",
            "schema: 1\nfile-classes:\n  contract: ['contracts/**']\n"
            "managed:\n  - {from: stacks/common/managed/ci.yml, to: .github/workflows/ci.yml}\n",
        )
        self.write(
            "stacks/web/stack.yaml",
            "schema: 1\ndirectory: web\nprovides: [ui]\nfile-classes:\n  source: ['src/**']\n"
            "managed:\n  - {from: stacks/web/managed/ci.yml, to: .github/workflows/web.yml}\n"
            "  - {from: stacks/web/managed/notes.yml, to: docs/notes.yml}\n",
        )
        self.write(
            "stacks/api/stack.yaml",
            "schema: 1\ndirectory: api\nprovides: [api]\nfile-classes:\n  source: ['src/**']\n"
            "managed:\n  - {from: stacks/api/managed/ci.yml, to: .github/workflows/api.yml}\n",
        )
        self.write("policies/secrets/POLICY.md", policy("secrets", "always", [("GR-SEC-001", "MUST", "")]))
        self.write("policies/errors/POLICY.md", policy("errors", "[source, contract]", [
            ("GR-ERR-001", "MUST", ""), ("GR-ERR-003", "MUST", "scope: provides:api"), ("GR-ERR-005", "SHOULD", ""),
        ]))
        self.write("policies/logging/POLICY.md", policy("logging", "[source]", [("GR-LOG-001", "MUST", "")], scope="provides:api"))
        self.write(".github/workflows/ci.yml", workflow("No secret (GR-SEC-001)"))
        self.write("stacks/common/managed/ci.yml", workflow("No secret in the commits (GR-SEC-001)"))
        self.write("stacks/web/managed/ci.yml", workflow("Lint"))
        self.write("stacks/web/managed/notes.yml", workflow("Not a workflow of the product (GR-ERR-001)"))
        self.write("stacks/web/template/eslint.rules.test.ts", 'it("GR-ERR-001: an empty catch is an error", () => {});\n')
        self.write("stacks/api/managed/ci.yml", workflow("Ruff (GR-ERR-001)", "Problem details (GR-ERR-003)"))
        self.write("stacks/api/template/tests/test_logging.py", "class TestLogger:\n    def test_gr_log_001_entry_is_json(self):\n        pass\n")

    def tearDown(self) -> None:
        subprocess.run(["rm", "-rf", str(self.root)], check=False)

    def write(self, path: str, text: str) -> None:
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(textwrap.dedent(text))

    def run_script(self, *args: str, env: dict[str, str] | None = None) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--root", str(self.root), *args], capture_output=True, text=True, env=env
        )

    def assertPasses(self) -> str:
        run = self.run_script("--list")
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        return run.stdout

    def assertFails(self, *needles: str) -> str:
        run = self.run_script()
        self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
        for needle in needles:
            self.assertIn(needle, run.stdout)
        return run.stdout

    def test_fixture_is_covered_in_every_layer_where_a_rule_applies(self) -> None:
        listing = self.assertPasses()
        pairs = {tuple(line.split()[:2]) for line in listing.splitlines() if line.startswith(("core", "common", "web", "api"))}
        self.assertEqual(pairs, {
            ("core", "GR-SEC-001"), ("common", "GR-SEC-001"),
            ("web", "GR-ERR-001"),
            ("api", "GR-ERR-001"), ("api", "GR-ERR-003"), ("api", "GR-LOG-001"),
        })

    def test_gr_must_without_a_check_in_a_stack_fails(self) -> None:
        self.write("stacks/api/managed/ci.yml", workflow("Ruff", "Problem details (GR-ERR-003)"))
        out = self.assertFails("GR-ERR-001 applies to layer api")
        self.assertNotIn("layer web", out)

    def test_a_managed_test_file_is_evidence_of_its_stack(self) -> None:
        # spec 303: a core-owned test reaches products as a managed file, not through template/
        self.write("stacks/api/template/tests/test_logging.py", "def test_logging():\n    pass\n")
        self.assertFails("GR-LOG-001 applies to layer api")
        self.write("stacks/api/stack.yaml", (self.root / "stacks/api/stack.yaml").read_text(encoding="utf-8")
                   + "  - {from: stacks/api/managed/tests/test_log.py, to: api/tests/test_log.py}\n"
                   + "  - {from: stacks/api/managed/tests/helper.py, to: api/tests/helper.py}\n")
        self.write("stacks/api/managed/tests/helper.py", "def test_gr_err_003_not_a_test_file():\n    pass\n")
        self.write("stacks/api/managed/tests/test_log.py", "def test_gr_log_001_entry_is_json():\n    pass\n")
        listing = self.assertPasses()
        self.assertIn("stacks/api/managed/tests/test_log.py", listing)
        self.assertNotIn("helper.py", listing)

    def test_a_comment_is_not_evidence(self) -> None:
        self.write("stacks/web/template/eslint.rules.test.ts", '// GR-ERR-001\nit("an empty catch is an error", () => {});\n')
        self.write("stacks/web/template/eslint.config.js", '"no-empty": "error", // GR-ERR-001\n')
        self.write("stacks/web/managed/ci.yml", "name: ci\non: push\njobs:\n  lint:\n    runs-on: ubuntu-latest\n"
                   "    steps:\n      # GR-ERR-001\n      - name: Lint\n        run: 'true'\n")
        self.assertFails("GR-ERR-001 applies to layer web")

    def test_a_commented_out_or_quoted_test_title_is_not_evidence(self) -> None:
        for code in (
            '// it("GR-ERR-001: an empty catch is an error", () => {});\n',
            'run(); // it("GR-ERR-001: an empty catch is an error", () => {});\n',
            '/*\nit("GR-ERR-001: an empty catch is an error", () => {});\n*/\n',
            '/* it("GR-ERR-001: x", () => {}); */ const a = 1;\n',
            "const sample = 'it(\"GR-ERR-001: x\", () => {})';\n",
            'const sample = `\nit("GR-ERR-001: x", () => {});\n`;\n',
            'runner.it("GR-ERR-001: x", () => {});\n',
        ):
            with self.subTest(code=code):
                self.write("stacks/web/template/eslint.rules.test.ts", code)
                self.assertFails("GR-ERR-001 applies to layer web")

    def test_a_skipped_or_todo_test_is_not_evidence(self) -> None:
        for call in ("it.skip", "test.todo", "describe.skip", "it.fails", "it.only.skip"):
            with self.subTest(call=call):
                self.write("stacks/web/template/eslint.rules.test.ts", f'{call}("GR-ERR-001: x", () => {{}});\n')
                self.assertFails("GR-ERR-001 applies to layer web")
        self.write("stacks/api/template/tests/test_logging.py",
                   "import unittest\n\n@unittest.skip('later')\ndef test_gr_log_001_entry_is_json():\n    pass\n")
        self.assertFails("GR-LOG-001 applies to layer api")

    def test_python_skips_in_any_form_are_not_evidence(self) -> None:
        for code in (
            "import pytest\n\n@pytest.mark.skip(\n    reason='later',\n)\ndef test_gr_log_001_entry_is_json():\n    pass\n",
            "import unittest\n\n@unittest.skip('later')\n# one day\ndef test_gr_log_001_entry_is_json():\n    pass\n",
            "import unittest\n\n@unittest.skip('later')\nclass TestLogger(unittest.TestCase):\n    def test_gr_log_001_entry_is_json(self):\n        pass\n",
            "def helper_gr_log_001():\n    pass\n",
        ):
            with self.subTest(code=code):
                self.write("stacks/api/template/tests/test_logging.py", code)
                self.assertFails("GR-LOG-001 applies to layer api")

    def test_a_python_test_that_does_not_parse_fails(self) -> None:
        self.write("stacks/api/template/tests/test_logging.py", "def test_gr_log_001(:\n")
        self.assertFails("cannot parse the test file")

    def test_only_is_a_live_test(self) -> None:
        self.write("stacks/web/template/eslint.rules.test.ts", 'describe.only("GR-ERR-001: x", () => {});\n')
        self.assertPasses()

    def test_ignored_files_are_not_evidence_in_a_git_work_tree(self) -> None:
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        self.write(".gitignore", "stacks/web/template/local.test.ts\n")
        self.write("stacks/web/template/eslint.rules.test.ts", 'it("an empty catch is an error", () => {});\n')
        self.write("stacks/web/template/local.test.ts", 'it("GR-ERR-001: x", () => {});\n')
        self.assertFails("GR-ERR-001 applies to layer web")
        self.write(".gitignore", "")
        self.assertPasses()

    def test_a_non_ascii_test_path_is_evidence_in_a_git_work_tree(self) -> None:
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        self.write("stacks/web/template/eslint.rules.test.ts", 'it("an empty catch is an error", () => {});\n')
        self.write("stacks/web/template/zażółć.test.ts", 'it("GR-ERR-001: x", () => {});\n')
        self.assertIn("zażółć.test.ts", self.assertPasses())

    def test_a_missing_git_binary_falls_back_to_every_file(self) -> None:
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        self.write("stacks/web/template/eslint.rules.test.ts", 'it("GR-ERR-001: x", () => {});\n')
        run = self.run_script("--list", env={"PATH": str(self.root / "no-bin")})
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)

    def test_a_tree_without_dot_git_does_not_call_git(self) -> None:
        self.write("stacks/web/template/eslint.rules.test.ts", 'it("GR-ERR-001: x", () => {});\n')
        run = self.run_script("--list", env={"PATH": str(self.root / "no-bin")})
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)

    def test_a_title_after_a_comment_with_a_url_is_evidence(self) -> None:
        self.write("stacks/web/template/eslint.rules.test.ts",
                   '// see https://eslint.org/docs/rules/no-empty\nit.concurrent("GR-ERR-001: http://x \\"quoted\\"", () => {});\n')
        self.assertIn("eslint.rules.test.ts:2", self.assertPasses())

    def test_a_python_docstring_or_string_is_not_evidence(self) -> None:
        self.write("stacks/api/template/tests/test_logging.py",
                   'def test_entry_is_json():\n    """GR-LOG-001"""\n    assert "GR-LOG-001"\n')
        self.assertFails("GR-LOG-001 applies to layer api")

    def test_a_workflow_that_is_not_copied_to_github_workflows_is_not_evidence(self) -> None:
        self.write("stacks/web/template/eslint.rules.test.ts", 'it("an empty catch is an error", () => {});\n')
        self.assertFails("GR-ERR-001 applies to layer web")

    def test_rule_scope_note_limits_the_layers(self) -> None:
        listing = self.assertPasses()
        self.assertNotIn("web      GR-ERR-003", listing)
        self.assertNotIn("web      GR-LOG-001", listing)

    def test_should_rules_need_no_check(self) -> None:
        self.assertNotIn("GR-ERR-005", self.assertPasses())

    def test_always_rule_needs_core_and_common(self) -> None:
        self.write(".github/workflows/ci.yml", workflow("No secret"))
        self.assertFails("GR-SEC-001 applies to layer core")

    def test_skill_loaded_rule_needs_core_and_common(self) -> None:
        self.write("policies/coordination/POLICY.md", policy("coordination", "[skill:af-orchestrate]", [("GR-CRD-001", "MUST", "")]))
        out = self.assertFails("GR-CRD-001 applies to layer core")
        self.assertIn("GR-CRD-001 applies to layer common", out)

    def test_kind_product_policy_skips_core(self) -> None:
        self.write("policies/secrets/POLICY.md", policy("secrets", "always", [("GR-SEC-001", "MUST", "")], scope="kind:product"))
        self.write(".github/workflows/ci.yml", workflow("No secret"))
        self.assertNotIn("core     GR-SEC-001", self.assertPasses())

    def test_policy_of_common_classes_only_applies_to_the_common_layer(self) -> None:
        self.write("policies/api/POLICY.md", policy("api", "[contract]", [("GR-API-001", "MUST", "")]))
        out = self.assertFails("GR-API-001 applies to layer common")
        self.assertNotIn("GR-API-001 applies to layer web", out)

    def test_type_selector_selects_every_stack(self) -> None:
        self.write("policies/errors/POLICY.md", policy("errors", "[source]", [
            ("GR-ERR-001", "MUST", ""), ("GR-ERR-003", "MUST", "scope: type:service"),
        ]))
        self.assertFails("GR-ERR-003 applies to layer web")

    def test_test_titles_and_python_names_are_evidence(self) -> None:
        self.write("stacks/web/template/e2e/errors.spec.ts", "describe('GR-ERR-001 errors', () => {});\n")
        self.write("stacks/web/template/eslint.rules.test.ts", 'it("an empty catch is an error", () => {});\n')
        self.assertIn("errors.spec.ts", self.assertPasses())

    def test_unknown_id_in_a_check_fails(self) -> None:
        self.write("stacks/api/managed/ci.yml", workflow("Ruff (GR-ERR-001)", "Problem details (GR-ERR-003)", "Old (GR-ERR-999)"))
        self.assertFails("cites GR-ERR-999, which no policy defines")

    def test_scope_note_outside_the_grammar_fails(self) -> None:
        self.write("policies/errors/POLICY.md", policy("errors", "[source]", [("GR-ERR-001", "MUST", "scope: type `service`")]))
        self.assertFails("GR-ERR-001: scope selector")

    def test_duplicate_id_fails(self) -> None:
        self.write("policies/audit/POLICY.md", policy("audit", "[source]", [("GR-SEC-001", "MUST", "")]))
        self.assertFails("GR-SEC-001 is defined in both")

    def test_core_repository_is_covered(self) -> None:
        run = subprocess.run([sys.executable, str(SCRIPT), "--root", str(CORE)], capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)


if __name__ == "__main__":
    unittest.main()
