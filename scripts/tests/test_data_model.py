"""The data model convention and its guardrails (FR-42, ADR-0068): `scripts/data_model.py`.

One test per GR-DATA check, named with the rule ID (CI `MUST coverage`, ADR-0058); each breaks a
minimal, otherwise clean model and asserts that the rule reports it (other rules may report the same
break too), with one case per branch of the check.

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import importlib.util
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
_spec = importlib.util.spec_from_file_location("data_model", ROOT / "scripts" / "data_model.py")
dm = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = dm
_spec.loader.exec_module(dm)

FORMAT = ROOT / "skills" / "af-derive-model" / "references" / "data-model-format.md"
HEAD = "| Column | Domain | Null | Key | Validation rule | Constraint | Class | Definition | Origin |\n|---|---|---|---|---|---|---|---|---|\n"
REL = ("| Parent | Child | Foreign key | Type | Phrase (parent → child) | Phrase (child → parent) "
       "| Cardinality (parents per child : children per parent) | On delete |\n|---|---|---|---|---|---|---|---|\n")
MINI = (
    "# Data model – mini\n\nA minimal model of the tests.\n\n"
    "![Logical ER diagram](generated/data-model/Mini_logical.svg)\n\n"
    "## Relationships\n\n" + REL +
    "| item_group | item | item_group_key | non-identifying | groups | belongs to | 1 : 0..n | restrict |\n\n"
    "## app_user\n**App User** – A person who signs in through the identity provider and changes rows.\n"
    "Concept: user · System of record: identity provider\nKind: master · Subject areas: Main\n\n" + HEAD +
    "| app_user_key | Surrogate Key | no | PK | – | – | – | Surrogate key of the user. | – |\n"
    "| subject_id | Identifier | no | AK1 | – | length 1..100 | personal | Subject of the user in the tokens. | FR-01 |\n\n"
    "## item_group\n**Item Group** – A group of items kept by administrators, shown as a filter in lists.\n"
    "Concept: item group · System of record: mini\nKind: master · Subject areas: Main · Exposed: yes\n\n" + HEAD +
    "| item_group_key | Surrogate Key | no | PK | – | – | – | Surrogate key of the group. | – |\n"
    "| item_group_uid | Public Identifier | no | AK2 | – | – | – | Identifier of the group in the API. | – |\n"
    "| group_name | Name | no | AK1 | – | length 1..100 | – | Name of the group shown in lists. | FR-01 |\n\n"
    "## item\n**Item** – A thing the product stores, created by a user and moved through its lifecycle.\n"
    "Concept: item · System of record: mini\nKind: transaction · Subject areas: Main\n\n" + HEAD +
    "| item_key | Surrogate Key | no | PK | – | – | – | Surrogate key of the item. | – |\n"
    "| item_group_key | Surrogate Key | no | FK | – | – | – | The group the item belongs to. | FR-02 |\n"
    "| item_status_code | Code | no | – | Item Status | – | – | Stage of the item in its lifecycle. | FR-02 |\n\n"
    "## Validation rules\n\n### Item Status\nList – Stage of an item in its lifecycle.\n\n"
    "| Value | Display name |\n|---|---|\n| draft | Draft |\n| done | Done |\n"
)


def build(text: str = MINI, config: str = "product: mini\n", files: dict[str, str] | None = None):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "factory.yaml").write_text(config, encoding="utf-8")
        for name, content in (files or {}).items():
            (root / name).write_text(content, encoding="utf-8")
        return dm.build(text, root / "factory.yaml", root)


def rules(findings) -> set[str]:
    return {f.rule for f in findings if f.level == "ERROR"}


def row(table: str, cells: str) -> str:
    """MINI with one more column row in `table`'s column table."""
    marker = {"app_user": "| subject_id |", "item_group": "| group_name |", "item": "| item_status_code |"}[table]
    start = MINI.index(marker)
    end = MINI.index("\n", start) + 1
    return MINI[:end] + cells + "\n" + MINI[end:]


class Format(unittest.TestCase):
    def test_mini_is_clean(self) -> None:
        model, findings = build()
        self.assertEqual([str(f) for f in findings], [])
        self.assertEqual([t.name for t in model.tables], ["App User", "Item Group", "Item"])

    def test_a_hand_written_mermaid_diagram_is_a_warning(self) -> None:
        text = MINI.replace("![Logical ER diagram](generated/data-model/Mini_logical.svg)",
                            "```mermaid\nerDiagram\n  ITEM_GROUP ||--o{ ITEM : groups\n```")
        _, findings = build(text)
        self.assertEqual([f.level for f in findings], ["WARN"])
        self.assertIn("US-30", str(findings[0]))

    def test_format_example_is_clean(self) -> None:
        text = FORMAT.read_text(encoding="utf-8")
        example = next(b for b in re.findall(r"~~~markdown\n(.*?)\n~~~", text, re.S) if "## Relationships" in b)
        model, findings = build(example, "product: rental-desk\n")
        self.assertEqual([str(f) for f in findings], [])
        self.assertEqual(len(model.tables), 5)

    def test_generated_audit_columns_and_relationships(self) -> None:
        model, _ = build()
        item = model.table("item")
        self.assertEqual([c.physical for c in item.columns][-4:], [
            "audit_create_ts", "audit_create_by_app_user_key", "audit_update_ts", "audit_update_by_app_user_key"])
        audit = [r for r in model.relationships if r.audit and r.child == "item"]
        self.assertEqual([r.physical for r in audit], ["fk_app_user_item_audit_create_by", "fk_app_user_item_audit_update_by"])
        self.assertEqual([i.physical for i in model.indexes if i.table == "item"], ["pk_item", "if1_item", "if2_item", "if3_item"])
        self.assertEqual(model.table("item_group").column("item_group_key").generated, "identity")
        self.assertEqual(model.table("item_group").column("item_group_uid").generated, "uuid")

    def test_logical_names(self) -> None:
        abbreviations = dict(dm.CORE_ABBREVIATIONS)
        self.assertEqual(dm.logical_name("load_uom_key", abbreviations), "Load Unit-Of-Measure Key")
        self.assertEqual(dm.logical_name("payload_json", abbreviations), "Payload JSON")
        self.assertEqual(dm.physical_rule_name("Y/N Flag"), "Y_N_Flag")

    def test_logical_name_line_must_match(self) -> None:
        _, findings = build(MINI.replace("**Item Group**", "**Group of Items**"))
        self.assertIn("must be 'Item Group'", "\n".join(map(str, findings)))

    def test_missing_kind_line_and_old_header(self) -> None:
        _, findings = build(MINI.replace("Kind: transaction · Subject areas: Main\n", ""))
        self.assertIn("missing the line 'Kind:", "\n".join(map(str, findings)))
        self.assertEqual(dm.detect(MINI.replace(HEAD.splitlines()[0], "| Column | Type | Null | Key | Constraint | Class | Meaning | Origin |")), "previous")
        self.assertEqual(dm.detect(MINI), "convention")
        self.assertEqual(dm.detect("Format: legacy – migrating in #60\n"), "legacy")

    def test_a_column_holds_a_list_of_data_classes(self) -> None:
        """GR-DATA-015, ADR-0093: '–', one class, or several in catalogue order."""
        for cell, classes in (("–", ()), ("personal", ("personal",)), ("personal, confidential", ("personal", "confidential")),
                              ("special, confidential", ("special", "confidential"))):
            model, findings = build(row("item", f"| owner_name | Name | yes | – | – | – | {cell} | Name of the owner. | FR-03 |"))
            self.assertEqual([str(f) for f in findings], [], cell)
            self.assertEqual(model.table("item").column("owner_name").data_class, classes)
        for cell, message in (("secret", "one or more of"), ("personal,", "one or more of"), ("–, personal", "one or more of"),
                              ("personal, personal", "twice"), ("personal, special", "drop personal"),
                              ("confidential, personal", "in the order")):
            _, findings = build(row("item", f"| owner_name | Name | yes | – | – | – | {cell} | Name of the owner. | FR-03 |"))
            errors = [str(f) for f in findings if f.level == "ERROR" and f.rule is None and "item.owner_name" in f.where]
            self.assertEqual(len(errors), 1, (cell, [str(f) for f in findings]))
            self.assertIn(message, errors[0])

    def test_catalogue_tables_in_the_format_equal_the_constants(self) -> None:
        text = FORMAT.read_text(encoding="utf-8")
        listed = re.findall(r"^\| ([A-Z][A-Za-z /]+) \| `(_[a-z_]+)` \| `([^`]+)`", text, re.M)
        self.assertEqual([(n, s, pg) for n, s, pg in listed], [(d[0], d[2], d[3]) for d in dm.CORE_DOMAINS])
        section = text[text.index("## Abbreviations"):text.index("## Rules")]
        pairs = re.findall(r"\| `([a-z]+)` \| ([A-Za-z-]+) ", section)
        self.assertEqual(pairs, [(a, w) for a, w in dm.CORE_ABBREVIATIONS])


class Configuration(unittest.TestCase):
    def test_neutral_defaults(self) -> None:
        findings: list = []
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "factory.yaml"
            path.write_text("product: rental-desk\n", encoding="utf-8")
            cfg = dm.read_config(path, findings)
        self.assertEqual((cfg.name, cfg.schema, cfg.audit_prefix, cfg.user_table), ("Rental Desk", "rental_desk", "audit", "app_user"))
        self.assertEqual(dm.export_values(cfg), {"file-name": "Rental Desk", "mart-path": "", "er360-path": "", "created-on": "",
                                                 "created-by": "", "status": "", "latest-version": 1})
        self.assertEqual(dm.entity_defaults(cfg), {"scd-type": "Not SCD", "refresh-period": "Monthly", "released-on-production": "No"})
        self.assertEqual(findings, [])

    def test_every_key_and_errors(self) -> None:
        config = ("product: p\ndata-model:\n  name: \"Model X\"\n  schema: sch\n  audit-prefix: trk  # comment\n"
                  "  user-table: person\n  export:\n    created-on: 13/01/2026 09:00 AM\n    bogus: 1\n  colour: red\n")
        findings: list = []
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "factory.yaml"
            path.write_text(config, encoding="utf-8")
            cfg = dm.read_config(path, findings)
        self.assertEqual((cfg.name, cfg.schema, cfg.audit_prefix, cfg.user_table), ("Model X", "sch", "trk", "person"))
        text = "\n".join(map(str, findings))
        self.assertIn("unknown key data-model.colour", text)
        self.assertIn("unknown key data-model.export.bogus", text)
        self.assertIn("is not MM/DD/YYYY", text)

    def test_audit_prefix_and_user_table_from_configuration(self) -> None:
        text = MINI.replace("## app_user\n**App User**", "## person\n**Person**").replace("app_user_key", "person_key")
        model, findings = build(text, "product: mini\ndata-model:\n  audit-prefix: trk\n  user-table: person\n")
        self.assertEqual(rules(findings), set())
        self.assertIn("trk_create_by_person_key", [c.physical for c in model.table("item").columns])


class GuardrailChecks(unittest.TestCase):
    def assertRule(self, rule: str, text: str, config: str = "product: mini\n", files: dict | None = None) -> list:
        _, findings = build(text, config, files)
        mine = [f for f in findings if f.rule == rule]
        self.assertTrue(mine, f"{rule} not reported; findings: {[str(f) for f in findings]}")
        self.assertTrue(all(str(f).startswith(f"{f.level} {rule} ") for f in mine))
        return mine

    def test_gr_data_001_names(self) -> None:
        self.assertRule("GR-DATA-001", row("item", "| Weight_name | Name | yes | – | – | – | – | A name that is not snake case. | FR-03 |"))
        reserved = MINI.replace("## item\n**Item**", "## order\n**Order**").replace("| item_key |", "| order_key |").replace(
            "| item_group | item |", "| item_group | order |")
        mine = self.assertRule("GR-DATA-001", reserved)
        self.assertIn("reserved word", "\n".join(map(str, mine)))
        self.assertRule("GR-DATA-001", row("item", "| " + "a" * 60 + "_name | Name | yes | – | – | – | – | A name that is far too long. | FR-03 |"))
        long_table = MINI.replace("item_group", "item_group_with_a_name_long_enough_to_overflow").replace(
            "Item Group", "Item Group With A Name Long Enough To Overflow").replace("ITEM_GROUP", "GROUP")
        self.assertRule("GR-DATA-001", long_table)

    def test_gr_data_002_keys(self) -> None:
        self.assertRule("GR-DATA-002", MINI.replace("| item_key | Surrogate Key |", "| thing_key | Surrogate Key |"))
        association = MINI.replace("Kind: transaction · Subject areas: Main", "Kind: association · Subject areas: Main")
        self.assertRule("GR-DATA-002", association)
        identifying = MINI.replace("| item_group | item | item_group_key | non-identifying |", "| item_group | item | item_group_key | identifying |")
        mine = self.assertRule("GR-DATA-002", identifying)
        self.assertIn("must be in the primary key", "\n".join(map(str, mine)))
        subtype = MINI.replace("Kind: transaction · Subject areas: Main", "Kind: subtype · Subject areas: Main")
        self.assertIn("exactly one subtype relationship", "\n".join(map(str, self.assertRule("GR-DATA-002", subtype))))
        in_key = MINI.replace("| item_group_key | Surrogate Key | no | FK |", "| item_group_key | Surrogate Key | no | PK, FK |")
        self.assertIn("make it identifying", "\n".join(map(str, self.assertRule("GR-DATA-002", in_key))))

    def test_gr_data_003_foreign_keys(self) -> None:
        self.assertRule("GR-DATA-003", MINI.replace("| item_group_key | Surrogate Key | no | FK |", "| group_key | Surrogate Key | no | FK |")
                        .replace("| item_group | item | item_group_key |", "| item_group | item | group_key |"))
        self.assertRule("GR-DATA-003", MINI.replace("| 1 : 0..n | restrict |", "| 0..1 : 0..n | restrict |"))
        self.assertRule("GR-DATA-003", MINI.replace("| item_group_key | Surrogate Key | no | FK |", "| item_group_key | Surrogate Key | no | – |"))
        twice = MINI.replace("| item_group | item | item_group_key | non-identifying | groups | belongs to | 1 : 0..n | restrict |\n",
                             "| item_group | item | item_group_key | non-identifying | groups | belongs to | 1 : 0..n | restrict |\n"
                             "| item_group | item | item_group_key | non-identifying | holds | is held by | 1 : 0..n | restrict |\n")
        text = "\n".join(map(str, self.assertRule("GR-DATA-003", twice)))
        self.assertIn("is also R/1's", text)
        self.assertIn("exactly one relationship, not 2", text)
        set_null = MINI.replace("| 1 : 0..n | restrict |", "| 1 : 0..n | set null |")
        self.assertIn("'set null'", "\n".join(map(str, self.assertRule("GR-DATA-003", set_null))))

    def test_gr_data_004_domains(self) -> None:
        self.assertRule("GR-DATA-004", MINI.replace("| group_name | Name |", "| group_name | Code |"))
        self.assertRule("GR-DATA-004", MINI.replace("| group_name | Name |", "| group_name | Colour |"))
        self.assertRule("GR-DATA-004", MINI.replace("| length 1..100 | – | Name of the group", "| length 1..300 | – | Name of the group"))
        catalogue = ("Domain,Replaces,Physical Name,Suffix,PostgreSQL Type,Logical Datatype,Logical Datatype Length,"
                     "Logical Datatype Scale,Definition\nKey,Surrogate Key,,,integer,HUGE,N/A,N/A,Changed type.\n")
        self.assertRule("GR-DATA-004", MINI, "product: mini\ndata-model:\n  domains: domains.csv\n", {"domains.csv": catalogue})
        clash = ("Domain,Replaces,Physical Name,Suffix,PostgreSQL Type,Logical Datatype,Logical Datatype Length,"
                 "Logical Datatype Scale,Definition\nOther Name,,,_name,text,TEXT,N/A,N/A,A clash.\n")
        self.assertRule("GR-DATA-004", MINI, "product: mini\ndata-model:\n  domains: domains.csv\n", {"domains.csv": clash})

    def test_gr_data_004_product_catalogue_renames_and_adds(self) -> None:
        catalogue = ("Domain,Replaces,Physical Name,Suffix,PostgreSQL Type,Logical Datatype,Logical Datatype Length,"
                     "Logical Datatype Scale,Definition\nLabel,Name,,,,NVARCHAR,200,N/A,A renamed name.\n"
                     "Email Address,,,_email,varchar(320),VARCHAR,320,N/A,An email address.\n")
        text = MINI.replace("| group_name | Name |", "| group_name | Label |")
        text = text.replace("| group_name |", "| contact_email | Email Address | yes | – | – | – | personal | Address for notices to the group. | FR-04 |\n| group_name |")
        model, findings = build(text, "product: mini\ndata-model:\n  domains: domains.csv\n", {"domains.csv": catalogue})
        self.assertEqual([str(f) for f in findings], [])
        self.assertEqual(model.domain("Email Address").physical(), ("VARCHAR", 320, None))

    def test_gr_data_005_abbreviations(self) -> None:
        self.assertRule("GR-DATA-005", row("item", "| item_number_code | Code | yes | – | – | – | – | Number of the item, as a code. | FR-03 |"))
        self.assertRule("GR-DATA-005", MINI, "product: mini\ndata-model:\n  abbreviations: abbr.csv\n",
                        {"abbr.csv": "Abbreviation,Word\nnum,Numeral\n"})

    def test_gr_data_006_kinds_and_audit_columns(self) -> None:
        self.assertRule("GR-DATA-006", row("item", "| audit_create_ts | Timestamp | no | – | – | – | – | Written by hand by mistake. | FR-03 |"))
        no_user = MINI[: MINI.index("## app_user")] + MINI[MINI.index("## item_group"):]
        self.assertRule("GR-DATA-006", no_user)
        self.assertRule("GR-DATA-006", MINI.replace("Kind: transaction", "Kind: fact"))

    def test_gr_data_007_master_alternate_key(self) -> None:
        self.assertRule("GR-DATA-007", MINI.replace("| group_name | Name | no | AK1 |", "| group_name | Name | no | – |"))

    def test_gr_data_008_validation_rules(self) -> None:
        self.assertRule("GR-DATA-008", MINI.replace("| item_status_code | Code |", "| item_status_code | enum(draft, done) |"))
        self.assertRule("GR-DATA-008", MINI.replace("| Item Status | – | – | Stage", "| – | – | – | Stage"))
        duplicate = MINI + "\n### Item status rule\nList – The same list again.\n\n| Value | Display name |\n|---|---|\n| draft | Draft |\n"
        self.assertRule("GR-DATA-008", duplicate)
        self.assertRule("GR-DATA-008", MINI.replace("| done | Done |", "| Done | Done |"))

    def test_gr_data_009_definitions(self) -> None:
        self.assertRule("GR-DATA-009", MINI.replace("Stage of the item in its lifecycle. |", "Stage — of the item. |"))
        self.assertRule("GR-DATA-009", MINI.replace("Name of the group shown in lists.", "Name of the \u201cgroup\u201d shown in lists."))
        self.assertRule("GR-DATA-009", MINI.replace("A thing the product stores, created by a user and moved through its lifecycle.", "A thing."))
        self.assertRule("GR-DATA-009", MINI.replace("| groups | belongs to |", "| groups | – |"))
        self.assertRule("GR-DATA-009", MINI.replace("Name of the group shown in lists.", "TODO describe the group"))

    def test_gr_data_010_public_identifier(self) -> None:
        self.assertRule("GR-DATA-010", MINI.replace(" · Exposed: yes", ""))
        two = row("item_group", "| other_uid | Public Identifier | no | AK3 | – | – | – | A second public identifier of the group. | FR-03 |")
        self.assertIn("exactly one public identifier", "\n".join(map(str, self.assertRule("GR-DATA-010", two))))
        self.assertRule("GR-DATA-010", MINI.replace("Kind: transaction · Subject areas: Main", "Kind: transaction · Subject areas: Main · Exposed: yes"))
        self.assertRule("GR-DATA-010", MINI.replace("| item_group_uid | Public Identifier | no | AK2 |", "| item_group_uid | Public Identifier | yes | AK2 |"))

    def test_gr_data_010_api_names_do_not_collide(self) -> None:
        exposed = MINI.replace("Kind: transaction · Subject areas: Main", "Kind: transaction · Subject areas: Main · Exposed: yes")
        exposed = exposed.replace("| item_key | Surrogate Key | no | PK | – | – | – | Surrogate key of the item. | – |\n",
                                  "| item_key | Surrogate Key | no | PK | – | – | – | Surrogate key of the item. | – |\n"
                                  "| item_uid | Public Identifier | no | AK1 | – | – | – | Identifier of the item in the API. | – |\n")
        model, findings = build(exposed)
        self.assertEqual(rules(findings), set(), [str(f) for f in findings])
        self.assertEqual(dm.api_name(model, model.table("item"), model.table("item").column("item_group_key")), "itemGroupId")
        clash = exposed.replace("| item_status_code |", "| item_group_id | Identifier | yes | – | – | – | – | Identifier of the group in a partner system. | FR-07 |\n| item_status_code |")
        mine = self.assertRule("GR-DATA-010", clash)
        self.assertIn("'itemGroupId'", str(mine[0]))

    def test_gr_data_011_subtypes(self) -> None:
        self.assertRule("GR-DATA-011", MINI.replace("Kind: transaction · Subject areas: Main", "Kind: transaction · Subject areas: Main · Discriminator: item_status_code (exclusive)"))
        self.assertRule("GR-DATA-011", MINI.replace("Kind: transaction · Subject areas: Main", "Kind: transaction · Subject areas: Main · Supertype: item_group · Discriminator value: draft"))

    def test_gr_data_011_clean_subtype_group(self) -> None:
        text = MINI.replace("Kind: transaction · Subject areas: Main", "Kind: transaction · Subject areas: Main · Discriminator: item_status_code (exclusive)")
        text = text.replace("| 1 : 0..n | restrict |\n", "| 1 : 0..n | restrict |\n| item | draft_item | item_key | subtype | is detailed as | details | 1 : 0..1 | cascade |\n")
        text = text.replace("## Validation rules", "## draft_item\n**Draft Item** – An item that is still a draft; it adds the draft's note to Item.\n"
                            "Concept: draft · System of record: mini\nKind: subtype · Subject areas: Main · Supertype: item · Discriminator value: draft\n\n" + HEAD +
                            "| item_key | Surrogate Key | no | PK, FK | – | – | – | The item that is a draft. | – |\n"
                            "| note_txt | Text | yes | – | – | – | – | Note of the author on the draft. | FR-05 |\n\n## Validation rules")
        model, findings = build(text)
        self.assertEqual([str(f) for f in findings], [])
        self.assertEqual(model.subtype_groups()[0]["subtypes"][0]["discriminator_value"], "draft")
        self.assertNotIn("audit_create_ts", [c.physical for c in model.table("draft_item").columns])

    def test_gr_data_014_warns_without_failing(self) -> None:
        _, findings = build(row("item", "| weight_qty | Quantity | yes | – | – | >= 0 | – | Weight of the item in kilograms. | FR-06 |"))
        warns = [f for f in findings if f.rule == "GR-DATA-014"]
        self.assertEqual([f.level for f in warns], ["WARN"])
        self.assertEqual(rules(findings), set())


if __name__ == "__main__":
    unittest.main()
