"""Check `Vectors` of the invariant vectors (spec 140 US3; FR-29, ADR-0016, ADR-0047).

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CORE = Path(__file__).resolve().parents[2]
CHECK = CORE / "scripts" / "ci" / "check_vectors.py"
SCHEMA = CORE / "stacks" / "common" / "managed" / "invariant-vectors.schema.json"
DOMAIN_MODEL = """\
# Domain model

## Business rules

| ID | Rule | Origin |
|---|---|---|
| BR-01 | A share is greater than 0 and at most 100 with three decimals. | FR-03 |
"""
REGISTER = """\
| ID | Requirement | MoSCoW | Phase | Acceptance criterion (EARS) | Source | Status |
|---|---|---|---|---|---|---|
| FR-03 | Shares | Must | P1 | WHEN … | SRC-02@v1 | accepted |
| FR-04 | Old limits | Must | P1 | WHEN … | SRC-03@v1 | deprecated (→ FR-05) |
| FR-05 | Limits | Must | P1 | WHEN … | CR-001 | proposed |
"""
# A fake validator: fails a file whose text has "BROKEN", in check-jsonschema's output format.
FAKE = (
    "import sys\n"
    "files = sys.argv[sys.argv.index('--schemafile') + 2:]\n"
    "bad = [f for f in files if 'BROKEN' in open(f).read()]\n"
    "if bad:\n"
    "    print('Schema validation errors were encountered.')\n"
    "    for f in bad: print(f'  {f}::$: \\'rules\\' is a required property')\n"
    "sys.exit(1 if bad else 0)\n"
)


def vector(invariant: str = "share", rules: list[str] | None = None, cases: list[dict] | None = None) -> dict:
    return {
        "invariant": invariant,
        "rules": rules if rules is not None else ["BR-01"],
        "cases": cases if cases is not None else [
            {"name": "three decimals", "input": "12.345", "valid": True},
            {"name": "four decimals", "input": "12.3456", "valid": False, "errorCode": "share-too-many-decimals"},
        ],
    }


class VectorsCase(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.write(".factory/schemas/invariant-vectors.schema.json", SCHEMA.read_text(encoding="utf-8"))
        self.write("docs/domain-model.md", DOMAIN_MODEL)
        self.write("docs/requirements/requirements.md", REGISTER)
        self.write("tests/vectors/README.md", "# Invariant vectors\n")
        fake = self.root / "fake_validator.py"
        fake.write_text(FAKE, encoding="utf-8")
        self.env = {**os.environ, "AF_JSONSCHEMA_VALIDATOR": f"{sys.executable} {fake}"}

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, rel: str, content: str) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def put(self, name: str, data: dict | str) -> None:
        self.write(f"tests/vectors/{name}.json", data if isinstance(data, str) else json.dumps(data, indent=2))

    def run_check(self, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, str(CHECK), str(self.root)], capture_output=True, text=True, env=env or self.env)

    def assertFails(self, *fragments: str, env: dict[str, str] | None = None) -> None:
        result = self.run_check(env)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("[FAIL] Vectors", result.stdout)
        for fragment in fragments:
            self.assertIn(fragment, result.stdout)

    def assertPasses(self, note: str) -> None:
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn(f"[ok] Vectors ({note})", result.stdout)

    # passing states
    def test_no_vectors_passes_without_a_validator(self) -> None:
        self.assertEqual(self.run_check({**os.environ, "AF_JSONSCHEMA_VALIDATOR": "no-such-validator-af"}).returncode, 0)
        self.assertPasses("no vectors")

    def test_clean_vectors_before_p3(self) -> None:
        self.put("share", vector())
        self.put("limit", vector("limit", ["FR-03", "FR-05"]))
        self.assertPasses("2 vector files")

    def test_clean_vectors_with_contract(self) -> None:
        self.put("share", vector())
        self.write("contracts/openapi.yaml", "openapi: 3.1.0\ncomponents:\n  schemas:\n    Line:\n      properties:\n        share:\n          type: string\n          x-invariants: [share]  # BR-01\n")
        self.assertPasses("1 vector files")

    def test_contract_without_names_and_no_vectors(self) -> None:
        self.write("contracts/openapi.yaml", "openapi: 3.1.0\npaths: {}\n")
        self.assertPasses("no vectors")

    # errors
    def test_invalid_json(self) -> None:
        self.put("share", "{not json")
        self.assertFails("tests/vectors/share.json: not valid JSON")

    def test_schema_error_is_reported_per_file(self) -> None:
        self.put("share", {**vector(), "note": "BROKEN"})
        self.assertFails("tests/vectors/share.json: $: 'rules' is a required property (.factory/schemas/invariant-vectors.schema.json)")

    def test_missing_schema(self) -> None:
        (self.root / ".factory/schemas/invariant-vectors.schema.json").unlink()
        self.put("share", vector())
        self.assertFails(".factory/schemas/invariant-vectors.schema.json is missing")

    def test_missing_validator(self) -> None:
        self.put("share", vector())
        self.assertFails("no-such-validator-af not found – install uv", env={**os.environ, "AF_JSONSCHEMA_VALIDATOR": "no-such-validator-af"})

    def test_invariant_differs_from_file_name(self) -> None:
        self.put("share-range", vector())
        self.assertFails("tests/vectors/share-range.json: invariant 'share' differs from the file name 'share-range'")

    def test_duplicate_case_name(self) -> None:
        cases = vector()["cases"] + [{"name": "three decimals", "input": "1.5", "valid": True}]
        self.put("share", vector(cases=cases))
        self.assertFails("case name 'three decimals' appears twice")

    def test_undefined_business_rule(self) -> None:
        self.put("share", vector(rules=["BR-07"]))
        self.assertFails("tests/vectors/share.json: rule BR-07 is not defined in docs/domain-model.md")

    def test_deprecated_requirement(self) -> None:
        self.put("share", vector(rules=["FR-04"]))
        self.assertFails("rule FR-04 is not defined in docs/requirements/requirements.md (or deprecated there)")

    def test_contract_name_without_file(self) -> None:
        self.put("share", vector())
        self.write("contracts/openapi.yaml", "openapi: 3.1.0\nx-a:\n  x-invariants: [share, share-limit]\n")
        self.assertFails("x-invariants names 'share-limit' but tests/vectors/share-limit.json does not exist")

    def test_file_the_contract_never_names(self) -> None:
        self.put("share", vector())
        self.write("contracts/openapi.yaml", "openapi: 3.1.0\npaths: {}\n")
        self.assertFails("tests/vectors/share.json: no x-invariants in contracts/openapi.yaml names 'share'")

    def test_malformed_x_invariants(self) -> None:
        self.put("share", vector())
        self.write("contracts/openapi.yaml", "openapi: 3.1.0\nx-a:\n  x-invariants:\n    - share\n")
        self.assertFails("contracts/openapi.yaml:3: write x-invariants as a flow list")

    def test_x_invariants_name_not_kebab_case(self) -> None:
        self.write("contracts/openapi.yaml", "openapi: 3.1.0\nx-a:\n  x-invariants: [ShareRange]\n")
        self.assertFails("contracts/openapi.yaml:3: write x-invariants as a flow list")


@unittest.skipUnless(shutil.which("uvx"), "uvx not installed")
class RealValidatorCase(unittest.TestCase):
    """The pinned check-jsonschema against the core schema (needs uv and, the first time, the network)."""

    def run_on(self, data: dict) -> subprocess.CompletedProcess[str]:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".factory/schemas").mkdir(parents=True)
            (root / ".factory/schemas/invariant-vectors.schema.json").write_text(SCHEMA.read_text(encoding="utf-8"))
            (root / "docs").mkdir()
            (root / "docs/domain-model.md").write_text(DOMAIN_MODEL)
            (root / "tests/vectors").mkdir(parents=True)
            (root / f"tests/vectors/{data.get('invariant', 'x')}.json").write_text(json.dumps(data))
            env = {k: v for k, v in os.environ.items() if k != "AF_JSONSCHEMA_VALIDATOR"}
            return subprocess.run([sys.executable, str(CHECK), str(root)], capture_output=True, text=True, env=env)

    def test_valid_file(self) -> None:
        result = self.run_on(vector())
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_schema_rules(self) -> None:
        bad = {
            "errorCode on a valid case": vector(cases=[{"name": "a", "input": "1", "valid": True, "errorCode": "x"}, vector()["cases"][1]]),
            "no errorCode on an invalid case": vector(cases=[vector()["cases"][0], {"name": "b", "input": "0", "valid": False}]),
            "only valid cases": vector(cases=[vector()["cases"][0], {"name": "b", "input": "2", "valid": True}]),
            "no rules": {k: v for k, v in vector().items() if k != "rules"},
            "message as code": vector(cases=[vector()["cases"][0], {"name": "b", "input": "0", "valid": False, "errorCode": "Share must be > 0"}]),
            "unknown key": {**vector(), "schema": "ShareSchema"},
        }
        for label, data in bad.items():
            with self.subTest(label):
                result = self.run_on(data)
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn("invariant-vectors.schema.json", result.stdout)


if __name__ == "__main__":
    unittest.main()
