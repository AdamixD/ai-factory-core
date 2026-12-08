"""The one-release legacy mode of CI `Data model` (spec 110, FR-28, ADR-0038; kept by ADR-0068 point 11):
`scripts/data_model_legacy.py`, the previous format's generator, unchanged. Remove with it.

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import contextlib
import importlib.util
import io
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("data_model_legacy", ROOT / "scripts" / "data_model_legacy.py")
ddl = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = ddl  # dataclasses resolve annotations through sys.modules
_spec.loader.exec_module(ddl)

FORMAT = ROOT / "scripts" / "tests" / "fixtures" / "data-model" / "legacy-format.md"  # the previous format reference
HEADER = "| Column | Type | Null | Key | Constraint | Class | Meaning | Origin |\n|---|---|---|---|---|---|---|---|\n"
REL_HEADER = ("| Parent | Child | Foreign key | Phrase (parent → child) | Phrase (child → parent) "
              "| Cardinality (parents per child : children per parent) | On delete |\n|---|---|---|---|---|---|---|\n")
DIAGRAM = "```mermaid\nerDiagram\n  CUSTOMER ||--o{ RENTAL : places\n```\n\n"


def examples() -> list[str]:
    return re.findall(r"~~~markdown\n(.*?)\n~~~", FORMAT.read_text(encoding="utf-8"), re.S)


def table(name: str, rows: str, logical: str | None = None) -> str:
    logical = logical or ddl.logical_name(name)
    return f"## {name}\n**{logical}** – A {name}.\nConcept: {name} · System of record: rental-desk\n\n{HEADER}{rows}\n"


CUSTOMER = table("customer", "| id | uuid | no | PK | – | – | Identifier. | – |\n"
                             "| email | text | no | UK | length 3..320 | personal | Address. | FR-01 |\n")


def rental(fk_null: str = "no", rel: str = "| customer | rental | customer_id | places | is placed by | 1 : 0..n | restrict |\n",
           extra: str = "") -> str:
    return (DIAGRAM + "## Relationships\n\n" + REL_HEADER + rel + "\n" + CUSTOMER
            + table("rental", "| id | uuid | no | PK | – | – | Identifier. | – |\n"
                              f"| customer_id | uuid | {fk_null} | FK → customer.id | – | – | The customer. | FR-01 |\n" + extra))


def errors_of(text: str) -> list[str]:
    tables, relationships, errors = ddl.parse(text)
    return errors + ddl.generate(tables, relationships, "docs/data-model.md")[1]


class Example(unittest.TestCase):
    """The logical format's example is valid and gives the DDL the format describes."""

    def setUp(self) -> None:
        self.text = next(b for b in examples() if "## Relationships" in b)
        tables, relationships, errors = ddl.parse(self.text)
        self.ddl, more = ddl.generate(tables, relationships, "docs/data-model.md")
        self.errors = errors + more
        self.tables = tables

    def test_no_errors(self) -> None:
        self.assertEqual(self.errors, [])
        self.assertEqual([t.name for t in self.tables], ["customer", "rental", "rental_line", "damage_report"])

    def test_types_keys_and_checks(self) -> None:
        for line in [
            "    deposit numeric(10,2) NOT NULL",
            "    created_at timestamp with time zone NOT NULL",
            "    phone text",
            "    CONSTRAINT uk_rental_line_rental_id_equipment_code UNIQUE (rental_id, equipment_code)",
            "    CONSTRAINT ck_rental_status_enum CHECK (status IN ('draft', 'active', 'returned', 'closed', 'cancelled'))",
            "    CONSTRAINT ck_rental_ends_on CHECK (ends_on >= starts_on)",
            "    CONSTRAINT ck_rental_line_equipment_code CHECK (equipment_code ~ '^EQ-[0-9]{6}$')",
            "    CONSTRAINT ck_damage_report_repair_cost CHECK (repair_cost BETWEEN 0 AND 100000)",
            "ALTER TABLE rental_line ADD CONSTRAINT fk_rental_line_rental FOREIGN KEY (rental_id) REFERENCES rental (id) ON DELETE CASCADE;",
        ]:
            self.assertIn(line, self.ddl)

    def test_comments(self) -> None:
        self.assertIn("COMMENT ON TABLE rental_line IS 'Rental Line: One equipment item covered by a rental.';", self.ddl)
        self.assertIn("COMMENT ON COLUMN customer.email IS 'Email: Address for rental confirmations. Class: personal.';", self.ddl)
        self.assertIn("Rule: covered by at most one active rental (BR-01).", self.ddl)
        self.assertIn("COMMENT ON CONSTRAINT fk_rental_customer ON rental IS 'Customer places Rental; Rental is placed by Customer. "
                      "Cardinality 1 : 0..n.';", self.ddl)
        self.assertEqual(self.ddl.count("COMMENT ON COLUMN"), 23)

    def test_nothing_stored_example(self) -> None:
        text = next(b for b in examples() if "No stored entities" in b)
        tables, _, errors = ddl.parse(text)
        self.assertEqual((tables, errors), ([], []))


class Errors(unittest.TestCase):
    """Each format rule of ADR-0038 fails with a message naming the place."""

    def assertError(self, text: str, fragment: str) -> None:
        errors = errors_of(text)
        self.assertTrue(any(fragment in e for e in errors), f"{fragment!r} not in {errors}")

    def test_valid_base(self) -> None:
        self.assertEqual(errors_of(rental()), [])

    def test_reserved_word(self) -> None:
        self.assertError(rental(extra="| order | integer | no | – | – | – | Position. | FR-01 |\n"), "rental.order: 'order' is a PostgreSQL reserved word")
        self.assertError(rental(extra="| left | integer | no | – | – | – | Margin. | FR-01 |\n"), "reserved word")

    def test_cell_count(self) -> None:
        self.assertError(rental(extra="| status | text | no | – | – | Stage. | FR-01 |\n"), "has 7 cells, not 8")

    def test_length_on_integer(self) -> None:
        self.assertError(rental(extra="| days | integer | no | – | length 1..3 | – | Days. | FR-01 |\n"), "'length' applies only to text")

    def test_unknown_type_key_and_constraint(self) -> None:
        self.assertError(rental(extra="| note | varchar(10) | no | – | – | – | Note. | FR-01 |\n"), "unknown type 'varchar(10)'")
        self.assertError(rental(extra="| note | text | no | unique | – | – | Note. | FR-01 |\n"), "unknown key 'unique'")
        self.assertError(rental(extra="| note | text | no | – | not empty | – | Note. | FR-01 |\n"), "constraint 'not empty' is not")

    def test_decimal_and_enum(self) -> None:
        self.assertError(rental(extra="| rate | decimal(2,3) | no | – | – | – | Rate. | FR-01 |\n"), "decimal(p,s) needs")
        self.assertError(rental(extra="| kind | enum(a, a) | no | – | – | – | Kind. | FR-01 |\n"), "enum values are non-empty and distinct")

    def test_fk_to_non_key(self) -> None:
        text = rental().replace("FK → customer.id", "FK → customer.email").replace("| email | text | no | UK |", "| email | text | no | – |")
        self.assertError(text, "is not a single-column PK or UK")

    def test_fk_without_relationship_row(self) -> None:
        self.assertError(rental(rel=""), "no row in Relationships for parent customer")

    def test_relationship_without_fk(self) -> None:
        rel = ("| customer | rental | customer_id | places | is placed by | 1 : 0..n | restrict |\n"
               "| customer | rental | payer_customer_id | pays for | is paid by | 0..1 : 0..n | restrict |\n")
        self.assertError(rental(rel=rel), "column rental.payer_customer_id has no 'FK → customer.<column>' key")

    def test_set_null_needs_nullable(self) -> None:
        rel = "| customer | rental | customer_id | places | is placed by | 1 : 0..n | set null |\n"
        self.assertError(rental(rel=rel), "on delete 'set null' needs a nullable foreign key")

    def test_cardinality_against_nullability(self) -> None:
        self.assertError(rental(fk_null="yes"), "Null must be 'no' for cardinality 1 : 0..n")
        rel = "| customer | rental | customer_id | places | is placed by | 0..1 : 0..n | restrict |\n"
        self.assertError(rental(rel=rel), "Null must be 'yes' for cardinality 0..1 : 0..n")

    def test_missing_phrase_and_bad_cardinality(self) -> None:
        self.assertError(rental(rel="| customer | rental | customer_id | places | – | 1 : 0..n | restrict |\n"), "both phrases are required")
        self.assertError(rental(rel="| customer | rental | customer_id | places | is placed by | 1 : n | restrict |\n"), "cardinality '1 : n'")

    def test_fk_column_name(self) -> None:
        text = rental().replace("customer_id", "client_id")
        self.assertError(text, "a foreign key column is named customer_id or <role>_customer_id")

    def test_role_named_fk(self) -> None:
        rel = ("| customer | rental | customer_id | places | is placed by | 1 : 0..n | restrict |\n"
               "| customer | rental | payer_customer_id | pays for | is paid by | 0..1 : 0..n | set null |\n")
        text = rental(rel=rel, extra="| payer_customer_id | uuid | yes | FK → customer.id | – | – | Who pays. | FR-02 |\n")
        tables, relationships, errors = ddl.parse(text)
        out, more = ddl.generate(tables, relationships, "m")
        self.assertEqual(errors + more, [])
        self.assertIn("ADD CONSTRAINT fk_rental_customer_payer FOREIGN KEY (payer_customer_id) REFERENCES customer (id) ON DELETE SET NULL;", out)

    def test_self_reference(self) -> None:
        text = (DIAGRAM + "## Relationships\n\n" + REL_HEADER
                + "| category | category | parent_category_id | contains | belongs to | 0..1 : 0..n | restrict |\n\n"
                + table("category", "| id | uuid | no | PK | – | – | Identifier. | – |\n"
                                    "| parent_category_id | uuid | yes | FK → category.id | – | – | The parent. | FR-01 |\n"))
        self.assertEqual(errors_of(text), [])

    def test_meaning_origin_class_null(self) -> None:
        self.assertError(rental(extra="| note | text | no | – | – | – | – | FR-01 |\n"), "rental.note: Meaning is required")
        self.assertError(rental(extra="| note | text | no | – | – | – | Note. | – |\n"), "Origin '–' is allowed only for technical columns")
        self.assertError(rental(extra="| note | text | no | – | – | secret | Note. | FR-01 |\n"), "Class 'secret'")
        self.assertError(rental(extra="| note | text | maybe | – | – | – | Note. | FR-01 |\n"), "Null is 'yes' or 'no'")

    def test_logical_name_title_and_concept(self) -> None:
        self.assertError(rental().replace("**Rental** –", "**Rentals** –"), "logical name 'Rentals' must be 'Rental'")
        self.assertError(rental().replace("Concept: rental · System of record: rental-desk\n", ""), "rental: missing the line 'Concept:")
        self.assertEqual(ddl.logical_name("customer_vat_id"), "Customer VAT ID")

    def test_composite_unique_on_every_member(self) -> None:
        extra = ("| code | text | no | UK(customer_id, code) | – | – | Code. | FR-01 |\n")
        self.assertError(rental(extra=extra), "rental.customer_id: member of UK(customer_id, code) without that key")

    def test_no_pk_and_duplicates(self) -> None:
        self.assertError(rental().replace("| id | uuid | no | PK |", "| id | uuid | no | – |"), "no PK")
        self.assertError(rental(extra="| customer_id | uuid | no | – | – | – | Again. | FR-01 |\n"), "the column is defined twice")

    def test_name_length(self) -> None:
        name = "a" * 64
        self.assertError(rental(extra=f"| {name} | text | no | – | – | – | Long. | FR-01 |\n"), "at most 63 bytes")
        name = "b" * 60  # the check constraint ck_rental_<name> is longer than 63 bytes
        self.assertError(rental(extra=f"| {name} | text | no | – | length 1..2 | – | Long. | FR-01 |\n"), "longer than 63 bytes")

    def test_regex_with_bar_and_braces(self) -> None:
        extra = "| code | text | no | – | pattern ^(A\\|B)[0-9]{1,3}$ | – | Code. | FR-01 |\n"
        tables, relationships, errors = ddl.parse(rental(extra=extra))
        out, more = ddl.generate(tables, relationships, "m")
        self.assertEqual(errors + more, [])
        self.assertIn("CHECK (code ~ '^(A|B)[0-9]{1,3}$')", out)

    def test_rule_with_a_comma(self) -> None:
        extra = "| code | text | no | – | rule: unique per customer, case-insensitive (BR-07), length 1..10 | – | Code. | FR-01 |\n"
        tables, relationships, errors = ddl.parse(rental(extra=extra))
        out, more = ddl.generate(tables, relationships, "m")
        self.assertEqual(errors + more, [])
        self.assertIn("Rule: unique per customer, case-insensitive (BR-07).", out)
        self.assertIn("char_length(code) BETWEEN 1 AND 10", out)

    def test_cross_column_check(self) -> None:
        self.assertError(rental(extra="| ends_on | date | no | – | check: ends_on >= created | – | End. | FR-01 |\n"), "names unknown column created")
        extra = ("| starts_on | date | no | – | – | – | Start. | FR-01 |\n"
                 "| ends_on | integer | no | – | check: ends_on >= starts_on | – | End. | FR-01 |\n")
        self.assertError(rental(extra=extra), "compares two columns of the same ordered type")

    def test_constraint_on_the_wrong_type(self) -> None:
        self.assertError(rental(extra="| note | text | no | – | range 1..2 | – | Note. | FR-01 |\n"), "'range' applies only to integer and decimal")
        self.assertError(rental(extra="| note | text | no | – | > 0 | – | Note. | FR-01 |\n"), "'> x' applies only to integer and decimal")
        self.assertError(rental(extra="| days | integer | no | – | pattern ^1$ | – | Days. | FR-01 |\n"), "'pattern' applies only to text")

    def test_empty_length_and_range(self) -> None:
        self.assertError(rental(extra="| note | text | no | – | length 5..1 | – | Note. | FR-01 |\n"), "'length 5..1' is empty")
        self.assertError(rental(extra="| days | integer | no | – | range 9..1 | – | Days. | FR-01 |\n"), "'range 9..1' is empty")

    def test_check_starts_with_its_column(self) -> None:
        extra = ("| starts_on | date | no | – | – | – | Start. | FR-01 |\n"
                 "| ends_on | date | no | – | check: starts_on <= ends_on | – | End. | FR-01 |\n")
        self.assertError(rental(extra=extra), "'check:' starts with the column itself")

    def test_unique_key_members(self) -> None:
        self.assertError(rental(extra="| code | text | no | UK(customer_id) | – | – | Code. | FR-01 |\n"), "does not include the column itself")
        self.assertError(rental(extra="| code | text | no | UK(code, branch) | – | – | Code. | FR-01 |\n"), "UK names unknown columns ['branch']")

    def test_fk_target_missing(self) -> None:
        self.assertError(rental().replace("FK → customer.id", "FK → customer.uid"), "FK target customer.uid does not exist")

    def test_relationship_rows(self) -> None:
        self.assertError(rental(rel="| client | rental | customer_id | places | is placed by | 1 : 0..n | restrict |\n"),
                         "Relationships client → rental: both are tables of this model")
        row = "| customer | rental | customer_id | places | is placed by | 1 : 0..n | restrict |\n"
        self.assertError(rental(rel=row + row), "foreign key rental.customer_id has two rows")
        self.assertError(rental(rel="| customer | rental | customer_id | places | 1 : 0..n | restrict |\n"), "has 6 cells, not 7")
        self.assertError(rental(rel=row.replace("restrict", "nothing")), "on delete 'nothing' is not one of")

    def test_relationships_header(self) -> None:
        text = rental().replace("| Parent | Child |", "| Child | Parent |")
        self.assertError(text, "Relationships: the table's header must be")

    def test_names_in_snake_case(self) -> None:
        self.assertError(rental(extra="| Note | text | no | – | – | – | Note. | FR-01 |\n"), "a column name is lower snake case")
        self.assertError(rental().replace("## rental\n", "## Rental\n"), "a table name is lower snake case")

    def test_title_and_column_table(self) -> None:
        self.assertError(rental().replace("**Rental** – A rental.\n", ""), "rental: missing the line '**<Logical Name>** – <definition>'")
        text = rental().replace("| Column | Type | Null | Key | Constraint | Class | Meaning | Origin |", "| Column | Type | Null | Key | Constraint | Meaning | Class | Origin |")
        self.assertError(text, "the column table's header must be")
        broken = rental().split("## rental")[0] + "## rental\n**Rental** – A rental.\nConcept: rental · System of record: rental-desk\n"
        self.assertError(broken, "rental: missing the column table")

    def test_table_twice_and_empty_origin(self) -> None:
        self.assertError(rental() + CUSTOMER, "customer: the table is defined twice")
        self.assertError(rental(extra="| note | text | no | – | – | – | Note. |  |\n"), "rental.note: Origin is required")

    def test_pattern_with_a_comma(self) -> None:
        extra = "| code | text | no | – | pattern ^[A-Z],[0-9]$, length 3..3 | – | Code. | FR-01 |\n"
        tables, relationships, errors = ddl.parse(rental(extra=extra))
        out, more = ddl.generate(tables, relationships, "m")
        self.assertEqual(errors + more, [])
        self.assertIn("CHECK (code ~ '^[A-Z],[0-9]$' AND char_length(code) BETWEEN 3 AND 3)", out)

    def test_diagram_and_nothing_stored(self) -> None:
        self.assertError(rental().replace(DIAGRAM, ""), "missing the Mermaid erDiagram")
        self.assertError(rental() + "\nNo stored entities: none.\n", "has tables and says 'No stored entities'")
        self.assertError("# Data model – x\n\nNothing here.\n", "writes 'No stored entities: <reason>.'")


class Main(unittest.TestCase):
    """Modes of the command line: write, --check, no model, nothing stored."""

    def setUp(self) -> None:
        self.dir = tempfile.TemporaryDirectory()
        self.root = Path(self.dir.name)
        self.cwd = os.getcwd()
        os.chdir(self.root)
        (self.root / "docs").mkdir()

    def tearDown(self) -> None:
        os.chdir(self.cwd)
        self.dir.cleanup()

    def run_main(self, *args: str) -> tuple[int, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = ddl.main(list(args))
        return code, out.getvalue() + err.getvalue()

    def test_no_model(self) -> None:
        self.assertEqual(self.run_main("--check"), (0, "Data model: ok (no docs/data-model.md yet)\n"))

    def test_orphan_schema(self) -> None:
        (self.root / "docs/generated").mkdir()
        (self.root / "docs/generated/schema.sql").write_text("-- old\n", encoding="utf-8")
        code, text = self.run_main("--check")
        self.assertEqual(code, 1)
        self.assertIn("exists without docs/data-model.md", text)

    def test_write_then_check_then_outdated(self) -> None:
        (self.root / "docs/data-model.md").write_text(rental(), encoding="utf-8")
        code, text = self.run_main("--check")
        self.assertEqual(code, 1)
        self.assertIn("is outdated", text)
        self.assertEqual(self.run_main()[0], 0)
        self.assertEqual(self.run_main("--check")[0], 0)
        schema = self.root / "docs/generated/schema.sql"
        schema.write_text(schema.read_text(encoding="utf-8") + "-- edited\n", encoding="utf-8")
        self.assertEqual(self.run_main("--check")[0], 1)

    def test_model_errors_fail_without_writing(self) -> None:
        (self.root / "docs/data-model.md").write_text(rental(fk_null="yes"), encoding="utf-8")
        code, text = self.run_main()
        self.assertEqual(code, 1)
        self.assertIn("Data model: rental.customer_id: Null must be 'no'", text)
        self.assertFalse((self.root / "docs/generated/schema.sql").exists())

    def test_nothing_stored(self) -> None:
        text = next(b for b in examples() if "No stored entities" in b)
        (self.root / "docs/data-model.md").write_text(text, encoding="utf-8")
        self.assertEqual(self.run_main("--check"), (0, "Data model: ok (docs/data-model.md stores nothing)\n"))
        self.assertEqual(self.run_main()[0], 0)
        self.assertFalse((self.root / "docs/generated").exists())
        (self.root / "docs/generated").mkdir()
        (self.root / "docs/generated/schema.sql").write_text("-- old\n", encoding="utf-8")
        self.assertEqual(self.run_main("--check")[0], 1)


if __name__ == "__main__":
    unittest.main()
