"""The data model package (FR-42, ADR-0068): `scripts/data_model_package.py` and `scripts/data_model_ddl.py`.

The service-order fixture is the golden test: its package and DDL are regenerated and compared
byte for byte; the header lines are those of the erwin Web Portal export
(`fixtures/data-model/export-headers.txt`).

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import os
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))


def load(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


dm = load("data_model")
pkg = load("data_model_package")
ddl = load("data_model_ddl")

FIXTURE = Path("scripts/tests/fixtures/data-model/service-order")
EXPECTED = FIXTURE / "expected"
HEADERS = ROOT / "scripts/tests/fixtures/data-model/export-headers.txt"


SCHEMA = ROOT / "stacks/common/managed/data-model.schema.json"


def schema_errors(value, schema: dict, root: dict, where: str = "$") -> list[str]:
    """The JSON Schema keywords `data-model.schema.json` uses, checked with the standard library."""
    if "$ref" in schema:
        name = schema["$ref"].rsplit("/", 1)[-1]
        return schema_errors(value, root["$defs"][name], root, where)
    if "oneOf" in schema:
        if sum(not schema_errors(value, option, root, where) for option in schema["oneOf"]) != 1:
            return [f"{where}: not exactly one of oneOf"]
        return []
    errors: list[str] = []
    kinds = {"object": dict, "array": list, "string": str, "boolean": bool, "null": type(None)}
    if "type" in schema:
        types = schema["type"] if isinstance(schema["type"], list) else [schema["type"]]
        ok = any((t == "integer" and isinstance(value, int) and not isinstance(value, bool))
                 or (t != "integer" and isinstance(value, kinds[t]) and not (t != "boolean" and isinstance(value, bool)))
                 for t in types)
        if not ok:
            return [f"{where}: {value!r} is not {types}"]
    if "const" in schema and value != schema["const"]:
        errors.append(f"{where}: not {schema['const']!r}")
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{where}: {value!r} not in enum")
    if isinstance(value, str):
        if "pattern" in schema and not re.search(schema["pattern"], value):
            errors.append(f"{where}: {value!r} does not match {schema['pattern']}")
        if len(value) < schema.get("minLength", 0) or len(value) > schema.get("maxLength", 10**9):
            errors.append(f"{where}: length of {value!r}")
    if isinstance(value, int) and not isinstance(value, bool) and value < schema.get("minimum", -10**18):
        errors.append(f"{where}: {value} below minimum")
    if isinstance(value, dict):
        errors += [f"{where}: missing {key}" for key in schema.get("required", []) if key not in value]
        props = schema.get("properties", {})
        for key, item in value.items():
            if key in props:
                errors += schema_errors(item, props[key], root, f"{where}.{key}")
            elif schema.get("additionalProperties") is False:
                errors.append(f"{where}: unexpected {key}")
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            errors.append(f"{where}: fewer than {schema['minItems']} items")
        if schema.get("uniqueItems") and len({json.dumps(v, sort_keys=True) for v in value}) != len(value):
            errors.append(f"{where}: items not unique")
        for i, item in enumerate(value):
            errors += schema_errors(item, schema.get("items", {}), root, f"{where}[{i}]")
    return errors


def run(main, *args: str) -> tuple[int, str]:
    err, out = io.StringIO(), io.StringIO()
    with contextlib.redirect_stderr(err), contextlib.redirect_stdout(out):
        code = main(list(args))
    return code, err.getvalue() + out.getvalue()


class InRoot(unittest.TestCase):
    def setUp(self) -> None:
        self.cwd = os.getcwd()
        os.chdir(ROOT)
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self) -> None:
        os.chdir(self.cwd)
        shutil.rmtree(self.tmp)

    def generate(self, model: Path = FIXTURE / "data-model.md", config: Path = FIXTURE / "factory.yaml") -> Path:
        code, out = run(ddl.main, "--model", str(model), "--config", str(config), "--out", str(self.tmp / "schema.sql"))
        self.assertEqual(code, 0, out)
        code, out = run(pkg.main, "--model", str(model), "--config", str(config), "--schema", str(self.tmp / "schema.sql"),
                        "--out-dir", str(self.tmp / "pkg"))
        self.assertEqual(code, 0, out)
        return self.tmp / "pkg"

    def check(self, out_dir: Path, schema: Path | None = None) -> tuple[int, str]:
        return run(pkg.main, "--check", "--model", str(FIXTURE / "data-model.md"), "--config", str(FIXTURE / "factory.yaml"),
                   "--schema", str(schema or self.tmp / "schema.sql"), "--out-dir", str(out_dir))


class Golden(InRoot):
    def test_package_and_ddl_equal_the_expected_files(self) -> None:
        out = self.generate()
        expected = sorted(p.name for p in (EXPECTED / "data-model").iterdir())
        self.assertEqual(sorted(p.name for p in out.iterdir()), expected)
        for name in expected:
            self.assertEqual((out / name).read_bytes(), (EXPECTED / "data-model" / name).read_bytes(), name)
        self.assertEqual((self.tmp / "schema.sql").read_bytes(), (EXPECTED / "schema.sql").read_bytes())

    def test_headers_are_the_exports(self) -> None:
        headers = dict(line.split(": ", 1) for line in HEADERS.read_text(encoding="utf-8").splitlines())
        self.assertEqual(list(headers), list(pkg.HEADERS))
        for part, header in headers.items():
            first = (EXPECTED / "data-model" / f"Service Order Desk_{part}.csv").read_bytes().split(b"\n", 1)[0]
            self.assertEqual(first.decode("utf-8"), header, part)

    def test_byte_format(self) -> None:
        for path in (EXPECTED / "data-model").glob("*.csv"):
            data = path.read_bytes()
            self.assertFalse(data.startswith(b"\xef\xbb\xbf"), path.name)
            self.assertNotIn(b"\r", data, path.name)
            self.assertFalse(data.endswith(b"\n"), path.name)
            data.decode("utf-8")
        self.assertEqual(pkg.render_csv(["A", "B"], [["x, y", 'say "hi"'], ["plain", ""]]),
                         'A,B\n"x, y","say ""hi"""\nplain,')

    def test_deterministic(self) -> None:
        first = {p.name: p.read_bytes() for p in self.generate().iterdir()}
        shutil.rmtree(self.tmp / "pkg")
        second = {p.name: p.read_bytes() for p in self.generate().iterdir()}
        self.assertEqual(first, second)

    def test_row_orders_and_values(self) -> None:
        folder = EXPECTED / "data-model"
        columns = (folder / "Service Order Desk_Columns.csv").read_text(encoding="utf-8").splitlines()[1:]
        owners = [line.split(",")[0] for line in columns]
        self.assertEqual(owners, sorted(owners))
        members = (folder / "Service Order Desk_Index Members.csv").read_text(encoding="utf-8").splitlines()[1:]
        self.assertEqual([m.split(",")[0] for m in members], sorted(m.split(",")[0] for m in members))
        self.assertTrue(all(m.split(",")[1] == "" and m.split(",")[4] == m.split(",")[4].lower() for m in members))
        details = (folder / "Service Order Desk_Model Details.csv").read_text(encoding="utf-8").splitlines()[1]
        self.assertEqual(details, "Service Order Desk,Models/Example/Service Order Desk,Portal/Example/Service Order Desk,"
                                  "12/08/2026 09:00 AM,modeller.example,,3")
        model = json.loads((folder / "model.json").read_text(encoding="utf-8"))
        self.assertEqual(model["format"], 2)
        self.assertIn("service_order_key", model["surrogate_key_columns"])
        self.assertEqual([t["kind"] for t in model["tables"]].count("subtype"), 2)

    def test_model_json_follows_the_managed_schema(self) -> None:
        """model.json, read by the diagrams (US-30) and CI Contract, follows data-model.schema.json (FR-007)."""
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        for path in (EXPECTED / "data-model" / "model.json", self.generate() / "model.json"):
            model = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(schema_errors(model, schema, schema), [], path)
        model["tables"][0]["kind"] = "fact"
        del model["relationships"][0]["audit"]
        self.assertEqual(len(schema_errors(model, schema, schema)), 2)

    def test_data_classes_reach_the_comment_and_model_json(self) -> None:
        """ADR-0093: a list of classes in the DDL comment and an array in model.json; one class as before."""
        model = self.tmp / "data-model.md"
        text = (FIXTURE / "data-model.md").read_text(encoding="utf-8")
        old = "| user_name | Name | no | – | – | length 1..200 | personal |"
        self.assertIn(old, text)
        model.write_text(text.replace(old, old.replace("| personal |", "| personal, confidential |")), encoding="utf-8")
        out = self.generate(model)
        schema = (self.tmp / "schema.sql").read_text(encoding="utf-8")
        self.assertIn("Name of the user shown on orders and signatures. Class: personal, confidential.'", schema)
        self.assertIn("tokens. Class: personal.'", schema)
        columns = {c["physical"]: c["data_class"] for t in json.loads((out / "model.json").read_text(encoding="utf-8"))["tables"]
                   for c in t["columns"]}
        self.assertEqual(columns["user_name"], ["personal", "confidential"])
        self.assertEqual(columns["subject_id"], ["personal"])
        self.assertEqual(columns["unit_price_amt"], ["confidential"])
        self.assertIn([], columns.values())

    def test_gr_data_012_generated_files_are_current(self) -> None:
        out = self.generate()
        self.assertEqual(self.check(out)[0], 0)
        target = out / "Service Order Desk_Tables.csv"
        target.write_bytes(target.read_bytes() + b" ")
        code, text = self.check(out)
        self.assertEqual(code, 1)
        self.assertIn("ERROR GR-DATA-012", text)
        target.unlink()
        (out / "Old Name_Tables.csv").write_text("x", encoding="utf-8")
        code, text = self.check(out)
        self.assertIn("is missing", text)
        self.assertIn("is not part of the package", text)
        (out / "Service Order Desk_logical.svg").write_text("<svg/>", encoding="utf-8")
        self.assertNotIn("logical.svg", self.check(out)[1])

    def test_gr_data_012_datatypes_equal_schema_sql(self) -> None:
        out = self.generate()
        schema = self.tmp / "schema.sql"
        schema.write_text(schema.read_text(encoding="utf-8").replace("depot_name varchar(200)", "depot_name text"), encoding="utf-8")
        code, text = self.check(out, schema)
        self.assertEqual(code, 1)
        self.assertIn("GR-DATA-012 depot.depot_name", text)


class Configuration(InRoot):
    def test_neutral_defaults_without_a_block(self) -> None:
        config = self.tmp / "factory.yaml"
        config.write_text("product: service-desk\n", encoding="utf-8")
        out = self.generate(config=config)
        details = (out / "Service Desk_Model Details.csv").read_text(encoding="utf-8")
        self.assertEqual(details.splitlines()[1], "Service Desk,,,,,,1")
        self.assertIn(",service_desk,", (out / "Service Desk_Schemas.csv").read_text(encoding="utf-8"))
        tables = (out / "Service Desk_Tables.csv").read_text(encoding="utf-8").splitlines()[1]
        self.assertTrue(tables.endswith(",Not SCD,Monthly,No"))
        self.assertIn("audit_create_ts", (out / "Service Desk_Columns.csv").read_text(encoding="utf-8"))

    def test_bad_model_name_and_created_on(self) -> None:
        config = self.tmp / "factory.yaml"
        config.write_text("product: p\ndata-model:\n  name: a/b\n  export:\n    created-on: 2026-12-08\n", encoding="utf-8")
        code, text = run(pkg.main, "--model", str(FIXTURE / "data-model.md"), "--config", str(config), "--out-dir", str(self.tmp / "x"))
        self.assertEqual(code, 1)
        self.assertIn("cannot be part of a file name", text)
        self.assertIn("is not MM/DD/YYYY", text)


class Modes(InRoot):
    LEGACY = ROOT / "scripts/tests/fixtures/data-model/legacy-format.md"

    def legacy_model(self, marker: bool) -> Path:
        import re
        text = self.LEGACY.read_text(encoding="utf-8")
        block = next(b for b in re.findall(r"~~~markdown\n(.*?)\n~~~", text, re.S) if "## Relationships" in b)
        if marker:
            block = block.replace("Terms: `docs/GLOSSARY.md`.", "Terms: `docs/GLOSSARY.md`.\n\nFormat: legacy – migrating in #60", 1)
        path = self.tmp / "data-model.md"
        path.write_text(block + "\n", encoding="utf-8")
        return path

    def test_legacy_marker_keeps_the_old_ddl_and_skips_the_package(self) -> None:
        model = self.legacy_model(marker=True)
        old = load("data_model_legacy")
        code, text = run(ddl.main, "--model", str(model), "--out", str(self.tmp / "schema.sql"))
        self.assertEqual(code, 0, text)
        self.assertEqual(text.count("WARN FR-42"), 1)
        tables, relationships, errors = old.parse(model.read_text(encoding="utf-8"))
        self.assertEqual((self.tmp / "schema.sql").read_text(encoding="utf-8"), old.generate(tables, relationships, str(model))[0])
        code, text = run(pkg.main, "--check", "--model", str(model), "--out-dir", str(self.tmp / "pkg"))
        self.assertEqual(code, 0, text)
        self.assertIn("WARN FR-42", text)
        (self.tmp / "pkg").mkdir()
        (self.tmp / "pkg" / "model.json").write_text("{}", encoding="utf-8")
        self.assertEqual(run(pkg.main, "--check", "--model", str(model), "--out-dir", str(self.tmp / "pkg"))[0], 1)

    def test_previous_format_without_marker_fails(self) -> None:
        model = self.legacy_model(marker=False)
        for main in (ddl.main, pkg.main):
            code, text = run(main, "--check", "--model", str(model))
            self.assertEqual(code, 1)
            self.assertIn("Format: legacy – migrating in #<issue>", text)

    def test_marker_on_the_convention_fails(self) -> None:
        text = (FIXTURE / "data-model.md").read_text(encoding="utf-8").replace("Not a product.", "Not a product.\n\nFormat: legacy – migrating in #60")
        model = self.tmp / "data-model.md"
        model.write_text(text, encoding="utf-8")
        code, out = run(ddl.main, "--check", "--model", str(model), "--out", str(self.tmp / "s.sql"))
        self.assertEqual(code, 1)
        self.assertIn("only for a model in the previous format", out)

    def test_no_model_and_nothing_stored(self) -> None:
        missing = self.tmp / "none.md"
        self.assertEqual(run(ddl.main, "--check", "--model", str(missing), "--out", str(self.tmp / "s.sql"))[0], 0)
        self.assertEqual(run(pkg.main, "--check", "--model", str(missing), "--out-dir", str(self.tmp / "p"))[0], 0)
        (self.tmp / "p").mkdir()
        (self.tmp / "p" / "x_Tables.csv").write_text("x", encoding="utf-8")
        self.assertEqual(run(pkg.main, "--check", "--model", str(missing), "--out-dir", str(self.tmp / "p"))[0], 1)

    def test_ddl_check_detects_an_outdated_file(self) -> None:
        self.generate()
        schema = self.tmp / "schema.sql"
        args = ["--check", "--model", str(FIXTURE / "data-model.md"), "--config", str(FIXTURE / "factory.yaml"), "--out", str(schema)]
        self.assertEqual(run(ddl.main, *args)[0], 0)
        schema.write_text(schema.read_text(encoding="utf-8") + "-- edited\n", encoding="utf-8")
        code, text = run(ddl.main, *args)
        self.assertEqual(code, 1)
        self.assertIn("GR-DATA-012", text)


class Ddl(InRoot):
    def test_identity_defaults_keys_and_checks(self) -> None:
        text = (EXPECTED / "schema.sql").read_text(encoding="utf-8")
        self.assertIn("    depot_key bigint GENERATED ALWAYS AS IDENTITY NOT NULL,", text)
        self.assertIn("    depot_uid uuid DEFAULT gen_random_uuid() NOT NULL,", text)
        self.assertIn("    audit_create_ts timestamp with time zone DEFAULT now() NOT NULL,", text)
        self.assertIn("    service_order_key bigint NOT NULL,\n    task_seq_num bigint NOT NULL,", text)
        self.assertIn("CONSTRAINT ak1_service_bay UNIQUE (depot_key, bay_name)", text)
        self.assertIn("CONSTRAINT ck_service_order_order_status_code CHECK (order_status_code IN ('draft', 'scheduled', "
                      "'in_progress', 'completed', 'approved', 'cancelled'))", text)
        self.assertIn("CONSTRAINT ck_service_order_completion_pct CHECK (completion_pct BETWEEN 0 AND 100)", text)
        self.assertIn("ALTER TABLE inspection_task ADD CONSTRAINT fk_service_task_inspection_task FOREIGN KEY "
                      "(service_order_key, task_seq_num) REFERENCES service_task (service_order_key, task_seq_num) ON DELETE CASCADE;", text)
        self.assertIn("CREATE INDEX if2_inspection_task ON inspection_task (service_order_key, task_seq_num);", text)
        self.assertNotIn("audit_create_ts", text[text.index("CREATE TABLE inspection_task"):text.index("CREATE TABLE part_replacement_task")])
        self.assertIn("COMMENT ON COLUMN part.unit_price_amt IS 'Unit Price Amount: Purchase price of one stock unit, in "
                      "currency_code; null when not priced. Class: confidential.';", text)


if __name__ == "__main__":
    unittest.main()
