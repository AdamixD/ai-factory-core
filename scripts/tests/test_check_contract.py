"""CI check `Contract` (spec 041 US5; NFR-09, ADR-0024).

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CHECK = Path(__file__).resolve().parents[1] / "ci" / "check_contract.py"
CONTRACT = """\
openapi: 3.1.0
info:
  title: Demo
  version: 0.1.0
paths: {}
"""
GIT_ENV = {
    "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
    "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid",
}


class ContractCase(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.git("init", "--quiet", "--initial-branch", "develop")
        self.write("README.md", "demo\n")
        self.write("specs/040-ui/contracts/form.md", "# Form contract\n")
        self.commit("chore: #1 init")
        self.git("switch", "--quiet", "--create", "feat/50-x")
        # a fake validator that accepts documents with `info:` and rejects others
        self.validator = self.root.parent / f"{self.root.name}-validator.py"
        self.validator.write_text(
            "import sys\ntext = open(sys.argv[1]).read()\n"
            "sys.exit(0 if 'info:' in text else (print(\"Validation Error: 'info' is a required property\") or 1))\n"
        )
        self.env = {**os.environ, "AF_OPENAPI_VALIDATOR": f"{sys.executable} {self.validator}"}

    def tearDown(self) -> None:
        self._tmp.cleanup()
        self.validator.unlink(missing_ok=True)

    def git(self, *args: str) -> None:
        subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True, env={**os.environ, **GIT_ENV})

    def write(self, rel: str, content: str) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def commit(self, message: str) -> None:
        self.git("add", "-A")
        self.git("commit", "--quiet", "-m", message)

    def run_check(self, *args: str, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(CHECK), str(self.root), *args], capture_output=True, text=True, env=env or self.env
        )


class Contract(ContractCase):
    def test_draft_without_canon_fails_and_with_canon_passes(self) -> None:
        self.write("specs/050-x/contracts/api.yaml", CONTRACT)
        self.commit("feat: #50 draft")
        result = self.run_check("--base", "develop")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("specs/050-x/contracts/api.yaml: this OpenAPI draft changed but contracts/openapi.yaml did not", result.stdout)
        self.write("contracts/openapi.yaml", CONTRACT)
        self.write("specs/050-x/spec.md", "# Spec\n\nChanges `contracts/openapi.yaml`.\n")
        self.commit("feat: #50 canon")
        result = self.run_check("--base", "develop")
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_document_outside_the_canon_fails(self) -> None:
        self.write("web/openapi.json", '{"openapi": "3.1.0", "info": {"title": "x", "version": "0.1.0"}, "paths": {}}')
        result = self.run_check()
        self.assertEqual(result.returncode, 1)
        self.assertIn("web/openapi.json: an OpenAPI document outside contracts/openapi.yaml", result.stdout)

    def test_other_contracts_and_sources_do_not_trigger(self) -> None:
        self.write("specs/050-x/contracts/form.md", "# UI contract\nopenapi: no\n")
        self.write("specs/050-x/contracts/events.yaml", "asyncapi: 3.0.0\n")
        self.write("docs/sources/SRC-01-partner-api/v1/original.yaml", CONTRACT)
        self.commit("feat: #50 ui contracts")
        result = self.run_check("--base", "develop")
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_ignored_files_are_skipped(self) -> None:
        self.write(".gitignore", "node_modules/\n")
        self.write("web/node_modules/pkg/openapi.yaml", CONTRACT)
        self.assertEqual(self.run_check().returncode, 0)

    def test_deleted_draft_needs_the_canon(self) -> None:
        self.git("switch", "--quiet", "develop")
        self.write("specs/045-y/contracts/api.yaml", CONTRACT)
        self.write("contracts/openapi.yaml", CONTRACT)
        self.commit("feat: #45 api")
        self.git("switch", "--quiet", "-C", "feat/50-x")
        (self.root / "specs/045-y/contracts/api.yaml").unlink()
        self.commit("feat: #50 drop draft")
        result = self.run_check("--base", "develop")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("specs/045-y/contracts/api.yaml: this OpenAPI draft changed", result.stdout)

    def test_push_without_base_skips_the_canon_rule(self) -> None:
        self.write("specs/050-x/contracts/api.yaml", CONTRACT)
        self.commit("feat: #50 draft")
        self.assertEqual(self.run_check().returncode, 0)

    def test_remote_ref_and_invalid_canon_fail(self) -> None:
        self.write("contracts/openapi.yaml", CONTRACT + "components:\n  schemas:\n    X:\n      $ref: 'https://example.com/x.yaml'\n")
        result = self.run_check()
        self.assertEqual(result.returncode, 1)
        self.assertIn("contracts/openapi.yaml:9: $ref to a remote document", result.stdout)
        self.write("contracts/openapi.yaml", "openapi: 3.1.0\npaths: {}\n")
        result = self.run_check()
        self.assertEqual(result.returncode, 1)
        self.assertIn("not a valid OpenAPI document (Validation Error: 'info' is a required property", result.stdout)

    def test_missing_validator_is_an_error(self) -> None:
        self.write("contracts/openapi.yaml", CONTRACT)
        result = self.run_check(env={**os.environ, "AF_OPENAPI_VALIDATOR": "no-such-validator-af"})
        self.assertEqual(result.returncode, 1)
        self.assertIn("no-such-validator-af not found", result.stdout)

    @unittest.skipUnless(shutil.which("uvx"), "uvx not installed")
    def test_real_validator(self) -> None:
        env = {k: v for k, v in os.environ.items() if k != "AF_OPENAPI_VALIDATOR"}
        self.write("contracts/openapi.yaml", CONTRACT)
        self.assertEqual(self.run_check(env=env).returncode, 0, self.run_check(env=env).stdout)
        self.write("contracts/openapi.yaml", "openapi: 3.1.0\ninfo:\n  title: Demo\npaths: {}\n")
        result = self.run_check(env=env)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("version", result.stdout)



DECIMALS = """\
openapi: 3.1.0
info:
  title: Demo
  version: 0.1.0
paths: {}
components:
  schemas:
    Item:
      type: object
      properties:
        share:
          type: string
          format: decimal
          pattern: '^[0-9]{1,2}(\\.[0-9]{1,3})?$'
        price:
          format: decimal
          type: [string, "null"]
          pattern: '^[0-9]+$'
        inline: {type: string, format: decimal, pattern: '^[0-9]+$'}
"""


class CanonRules(ContractCase):
    """Rule 5 (canon check, ADR-0050) and rule 6 (GR-API-001, ADR-0051), spec 195."""

    def test_contract_change_without_its_spec_fails(self) -> None:
        self.write("contracts/openapi.yaml", CONTRACT)
        self.commit("feat: #50 canon")
        result = self.run_check("--base", "develop")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("contracts/openapi.yaml: changed without its feature's spec", result.stdout)
        self.assertIn("fix the code, not the canon", result.stdout)

    def test_a_spec_that_does_not_name_the_file_fails_and_one_that_does_passes(self) -> None:
        self.write("contracts/openapi.yaml", CONTRACT)
        self.write("contracts/upstreams.yaml", "schema: 1\nupstreams: []\n")
        self.write("specs/050-x/spec.md", "# Spec\n\nChanges `contracts/openapi.yaml`.\n")
        self.commit("feat: #50 canon")
        result = self.run_check("--base", "develop")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("contracts/upstreams.yaml: changed without its feature's spec – name it in the spec.md of specs/050-x", result.stdout)
        self.assertNotIn("contracts/openapi.yaml: changed", result.stdout)
        self.write("specs/050-x/spec.md", "# Spec\n\n`contracts/openapi.yaml`, `contracts/upstreams.yaml`.\n")
        self.commit("feat: #50 spec")
        self.assertEqual(self.run_check("--base", "develop").returncode, 0)

    def test_non_ascii_names_are_read_as_written(self) -> None:  # spec 352 US1, #203 E-3
        self.git("config", "core.quotepath", "true")
        self.write("contracts/usługi.yaml", "schema: 1\n")
        self.write("docs/umowa – ł.yaml", CONTRACT)
        self.commit("feat: #50 contracts")
        result = self.run_check("--base", "develop")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("contracts/usługi.yaml: changed without its feature's spec", result.stdout)
        self.assertIn("docs/umowa – ł.yaml: an OpenAPI document outside", result.stdout)

    def test_a_non_ascii_draft_needs_the_canon(self) -> None:  # spec 352 AC US1/3
        self.git("config", "core.quotepath", "true")
        self.write("specs/050-zamówienia/contracts/zamówienia.yaml", CONTRACT)
        self.commit("feat: #50 draft")
        result = self.run_check("--base", "develop")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("specs/050-zamówienia/contracts/zamówienia.yaml: this OpenAPI draft changed but contracts/openapi.yaml "
                      "did not", result.stdout)

    def test_a_quoted_name_fails_closed(self) -> None:  # spec 352 US2
        self.write('contracts/a"b.yaml', "schema: 1\n")
        self.commit("feat: #50 contract")
        result = self.run_check("--base", "develop")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn('quoted path "contracts/a\\"b.yaml"', result.stdout)

    def test_an_existing_spec_does_not_cover_a_new_change(self) -> None:
        self.git("switch", "--quiet", "develop")
        self.write("specs/049-old/spec.md", "Changes `contracts/openapi.yaml`.\n")
        self.commit("feat: #49 old")
        self.git("switch", "--quiet", "--create", "feat/51-y")
        self.write("contracts/openapi.yaml", CONTRACT)
        self.commit("feat: #51 canon")
        self.assertEqual(self.run_check("--base", "develop").returncode, 1)

    def test_GR_API_001_decimals_are_strings_with_a_pattern(self) -> None:
        self.write("contracts/openapi.yaml", DECIMALS)
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_GR_API_001_a_decimal_number_or_a_decimal_without_pattern_fails(self) -> None:
        bad = (DECIMALS.replace("          type: string\n          format: decimal", "          type: number\n          format: decimal")
               .replace("type: [string, \"null\"]\n          pattern: '^[0-9]+$'", "type: [string, \"null\"]")
               .replace("{type: string, format: decimal,", "{type: number, format: decimal,"))
        self.write("contracts/openapi.yaml", bad)
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertEqual(result.stdout.count("GR-API-001"), 3, result.stdout)


KEYED = """\
openapi: 3.1.0
info:
  title: Demo
  version: 0.1.0
paths:
  /orders/{serviceOrderUid}:
    get:
      parameters:
        - name: serviceOrderUid
          in: path
          required: true
          schema: {type: string, format: uuid}
      responses:
        '200':
          description: The order.
components:
  schemas:
    Order:
      type: object
      properties:
        id:
          type: string
        depotUid:
          type: string
        workspace_keyword:
          type: string
"""


class SurrogateKeys(ContractCase):
    """Rule 7 (GR-DATA-013, ADR-0068, spec 312): no surrogate-key column name in the contract."""

    MODEL = '{"format": 2, "surrogate_key_columns": ["depot_key", "service_order_key", "workspace_key"]}\n'

    def test_gr_data_013_public_identifiers_pass(self) -> None:
        self.write("contracts/openapi.yaml", KEYED)
        self.write("docs/generated/data-model/model.json", self.MODEL)
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_gr_data_013_a_surrogate_key_in_a_path_parameter_or_property_fails(self) -> None:
        bad = (KEYED.replace("/orders/{serviceOrderUid}", "/orders/{serviceOrderKey}")
               .replace("- name: serviceOrderUid", "- name: service_order_key")
               .replace("depotUid:", "depotKey:"))
        self.write("contracts/openapi.yaml", bad)
        self.write("docs/generated/data-model/model.json", self.MODEL)
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertEqual(result.stdout.count("GR-DATA-013"), 3, result.stdout)
        self.assertIn("serviceOrderKey is the surrogate key column service_order_key", result.stdout)
        self.assertNotIn("workspace_keyword", result.stdout)

    def test_gr_data_013_camel_case_equals_the_data_models(self) -> None:
        """GR-DATA-013 (here) and GR-DATA-010 (scripts/data_model.py) must name a column alike."""
        import importlib.util
        spec = importlib.util.spec_from_file_location("data_model_for_contract", CHECK.parents[1] / "data_model.py")
        data_model = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = data_model  # dataclasses resolve annotations through sys.modules
        spec.loader.exec_module(data_model)
        spec = importlib.util.spec_from_file_location("check_contract_module", CHECK)
        contract = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(contract)
        for name in ("depot_key", "service_order_key", "lead_technician_app_user_key", "x", "a_b_c_1_key"):
            self.assertEqual(contract.camel(name), data_model.camel(name), name)

    def test_gr_data_013_without_model_json_is_skipped(self) -> None:
        self.write("contracts/openapi.yaml", KEYED.replace("depotUid:", "depotKey:"))
        self.assertEqual(self.run_check().returncode, 0)


if __name__ == "__main__":
    unittest.main()
