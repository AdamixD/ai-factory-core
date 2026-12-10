"""The ER diagrams of the data model package (US-30, FR-42, ADR-0068 point 9): `scripts/data_model_diagram.py`.

The service-order fixture is the golden test: its two diagrams are regenerated from its
`model.json` and compared byte for byte. Every geometry finding of GR-DATA-019 has a test.

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import ast
import contextlib
import copy
import importlib.util
import io
import json
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def load(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


dd = load("data_model_diagram")

EXPECTED = ROOT / "scripts/tests/fixtures/data-model/service-order/expected"
MODEL_JSON = EXPECTED / "data-model/model.json"     # US-29's fixture output
DIAGRAMS = EXPECTED / "diagrams"                    # this script's expected output


def fixture() -> dict:
    return json.loads(MODEL_JSON.read_text(encoding="utf-8"))


def column(physical: str, pk: bool = False, fk: list[int] | None = None, audit: bool = False,
           ak: list[tuple[int, int]] | None = None, ifs: list[int] | None = None) -> dict:
    return {"physical": physical, "name": physical.replace("_", " ").title(), "pk": pk, "fk": fk or [],
            "ak": [{"number": n, "position": p} for n, p in ak or []], "if": ifs or [], "audit": audit}


def table(physical: str, columns: list[dict], kind: str = "master", area: str = "Main") -> dict:
    return {"physical": physical, "name": physical.replace("_", " ").title(), "kind": kind,
            "subject_areas": [area], "columns": columns}


def relationship(rid: int, parent: str, child: str, kind: str = "Non-Identifying", children: str = "0..n",
                 parents: str = "1", audit: bool = False) -> dict:
    return {"id": rid, "parent": parent, "child": child, "type": kind, "audit": audit,
            "cardinality": {"parents_per_child": parents, "children_per_parent": children}}


def model(tables: list[dict], relationships: list[dict], groups: list[dict] | None = None,
          user: str = "app_user") -> dict:
    areas: list[str] = []
    for t in tables:
        for a in t["subject_areas"]:
            if a not in areas:
                areas.append(a)
    return {"format": 2, "model": {"name": "Tiny", "schema": "tiny", "user_table": user, "subject_areas": areas},
            "domains": [], "tables": tables, "relationships": relationships, "subtype_groups": groups or []}


def tiny() -> dict:
    """Two tables, one nullable non-identifying relationship, one audit line, one technical table."""
    return model(
        [table("app_user", [column("app_user_key", pk=True), column("user_name"),
                            column("audit_create_by_app_user_key", fk=[3], audit=True)]),
         table("depot", [column("depot_key", pk=True), column("depot_name", ak=[(1, 1)]),
                         column("manager_app_user_key", fk=[1], ifs=[1], ak=[(2, 1)]),
                         column("audit_create_by_app_user_key", fk=[2], audit=True)]),
         table("outbox_event", [column("outbox_event_key", pk=True)], kind="technical", area="Technical")],
        [relationship(1, "app_user", "depot", parents="0..1"),
         relationship(2, "app_user", "depot", audit=True),
         relationship(3, "app_user", "app_user", audit=True)])


def run(*argv: str) -> tuple[int, str]:
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        code = dd.main(list(argv))
    return code, out.getvalue()


class Views(unittest.TestCase):
    def test_logical_hides_technical_tables_audit_columns_and_their_lines(self) -> None:
        v = dd.build_view(tiny(), "logical")
        self.assertEqual([b.key for b in v.boxes], ["app_user", "depot"])
        texts = [r.text for b in v.boxes for r in b.keys + b.rest]
        self.assertNotIn("Audit Create By App User Key (FK)", texts)
        self.assertEqual([ln.rid for ln in v.lines], [1])

    def test_physical_shows_every_table_column_and_line(self) -> None:
        v = dd.build_view(tiny(), "physical")
        self.assertEqual([b.key for b in v.boxes], ["app_user", "depot", "outbox_event"])
        self.assertIn("audit_create_by_app_user_key (FK)", [r.text for r in v.boxes[1].rest])
        self.assertEqual(sorted(ln.rid for ln in v.lines), [1, 2, 3])
        self.assertEqual(v.user_table, "app_user")

    def test_row_texts_and_colour(self) -> None:
        depot = dd.build_view(tiny(), "logical").boxes[1]
        self.assertEqual([(r.text, r.fk) for r in depot.rest],
                         [("Depot Name (AK1.1)", False), ("Manager App User Key (FK) (IF1,AK2.1)", True)])
        physical = dd.build_view(tiny(), "physical").boxes[1]
        self.assertEqual(physical.rest[1].text, "manager_app_user_key (FK)")

    def test_line_ends_follow_cardinality_and_null_option(self) -> None:
        m = tiny()
        m["relationships"][0].update(type="Identifying")
        m["relationships"][0]["cardinality"].update(parents_per_child="1", children_per_parent="1..n")
        ln = dd.build_view(m, "logical").lines[0]
        self.assertEqual((ln.dashed, ln.parent_end, ln.child_end), (False, "one", "one-many"))
        ln = dd.build_view(tiny(), "logical").lines[0]
        self.assertEqual((ln.dashed, ln.parent_end, ln.child_end), (True, "zero-one", "zero-many"))

    def test_subtype_group_is_one_symbol_and_a_net(self) -> None:
        m = fixture()
        v = dd.build_view(m, "logical")
        symbols = [b for b in v.boxes if b.symbol]
        self.assertEqual(len(symbols), 1)
        self.assertTrue(symbols[0].symbol["exclusive"])
        self.assertEqual({ln.net for ln in v.lines if ln.parent == symbols[0].key}, {symbols[0].key})
        svg = dd.draw(m, {}).files["Service Order Desk_logical.svg"]
        self.assertIn("A 16 16 0 0 0", svg)
        m["subtype_groups"][0]["exclusive"] = False
        inclusive = dd.draw(m, {}).files["Service Order Desk_logical.svg"]
        self.assertEqual(svg.count(" M "), inclusive.count(" M ") + 1)   # the X is gone

    def test_style_of_the_reference_examples(self) -> None:
        svg = dd.draw(tiny(), {}).files["Tiny_physical.svg"]
        for part in ('font-family="Calibri, Carlito, sans-serif"', 'stroke-dasharray="15,3"', 'fill="#0048be"',
                     'font-size="16.08" font-weight="bold"', 'font-size="13.4"'):
            self.assertIn(part, svg)
        self.assertNotIn(" rx=", svg)

    def test_text_width_takes_the_wider_font(self) -> None:
        self.assertEqual(dd.text_width("", 13.4), 0)
        self.assertGreater(dd.text_width("Wm", 13.4), dd.text_width("il", 13.4))
        self.assertGreaterEqual(dd.text_width("ü", 10), 10)    # outside ASCII: one em

    def test_one_table_without_lines(self) -> None:
        m = model([table("app_user", [column("app_user_key", pk=True)])], [])
        result = dd.draw(m, {})
        self.assertEqual(result.errors, [])
        self.assertEqual(len(result.files), 2)

    def test_self_relationship_goes_round_a_corner(self) -> None:
        v = dd.build_view(tiny(), "physical")
        cells = dd.apply_layout(v, dd.place_auto(v), {})
        self.assertEqual(dd.route(v, cells), [])
        own = next(ln for ln in v.lines if ln.rid == 3)
        self.assertGreaterEqual(len(own.points), 3)
        self.assertEqual(dd.lint(v)[0], [])

    def test_user_table_alone_in_the_leftmost_column_of_the_physical_diagram(self) -> None:
        v = dd.build_view(fixture(), "physical")
        cells = dd.place_auto(v)
        first = min(c for c, _ in cells.values())
        self.assertEqual([k for k, (c, _) in cells.items() if c == first], ["app_user"])

    def test_standard_library_only(self) -> None:
        tree = ast.parse((ROOT / "scripts/data_model_diagram.py").read_text(encoding="utf-8"))
        names = {a.name.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
        names |= {n.module.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module}
        self.assertLessEqual(names, set(sys.stdlib_module_names))


class Fixture(unittest.TestCase):
    def test_gr_data_019_fixture_diagrams_are_current_and_deterministic(self) -> None:
        started = time.monotonic()
        first = dd.draw(fixture(), {})
        self.assertLess(time.monotonic() - started, 10)     # SC-003
        second = dd.draw(fixture(), {})
        self.assertEqual(first.errors, [])
        self.assertEqual(first.files, second.files)
        for name, text in first.files.items():
            self.assertEqual((DIAGRAMS / name).read_bytes(), text.encode("utf-8"), name)

    def test_gr_data_019_check_passes_on_the_fixture(self) -> None:
        code, out = run("--model-json", str(MODEL_JSON), "--out-dir", str(DIAGRAMS), "--layout", "/nonexistent/layout.json", "--check")
        self.assertEqual(code, 0, out)


def two_boxes(ax: int, bx: int) -> "dd.View":
    a = dd.Box("a", "a", [dd.Row("a_key", False)], x=ax, y=104, w=96, h=48, label_w=10)
    b = dd.Box("b", "b", [dd.Row("b_key", False)], x=bx, y=104, w=96, h=48, label_w=10)
    return dd.View("physical", "t", [a, b], [], None, {"a": 0, "b": 0})


def line(points: list[tuple[int, int]], rid: int = 1, parent: str = "a", child: str = "b", net: str | None = None) -> "dd.Line":
    return dd.Line(rid, parent, child, False, "one", "zero-many", net=net, points=points)


class Lint(unittest.TestCase):
    def test_gr_data_019_clean_geometry(self) -> None:
        v = two_boxes(40, 240)
        v.lines = [line([(136, 128), (240, 128)])]
        self.assertEqual(dd.lint(v), ([], []))

    def test_gr_data_019_overlapping_boxes(self) -> None:
        errors, _ = dd.lint(two_boxes(40, 140))
        self.assertEqual(errors, ["boxes a and b overlap"])

    def test_gr_data_019_line_through_a_box(self) -> None:
        v = two_boxes(40, 240)
        c = dd.Box("c", "c", [dd.Row("c_key", False)], x=160, y=104, w=48, h=48, label_w=10)
        v.boxes.append(c)
        v.lines = [line([(136, 128), (240, 128)])]
        self.assertIn("line R/1 (a -> b) passes through c", dd.lint(v)[0])

    def test_gr_data_019_line_through_a_name(self) -> None:
        v = two_boxes(40, 240)
        v.lines = [line([(136, 128), (176, 128), (176, 88), (256, 88), (256, 104)])]
        self.assertIn("line R/1 (a -> b) passes through the name of b", dd.lint(v)[0])

    def test_gr_data_019_shared_segment(self) -> None:
        v = two_boxes(40, 240)
        v.lines = [line([(136, 120), (240, 120)]), line([(136, 120 + 8), (184, 128), (184, 120), (200, 120), (200, 136), (240, 136)], rid=2)]
        self.assertIn("lines R/1 and R/2 share a segment at y=120", dd.lint(v)[0])

    def test_gr_data_019_subtype_net_may_share_its_trunk(self) -> None:
        v = two_boxes(40, 240)
        v.lines = [line([(136, 120), (240, 120)], net="n"), line([(136, 120), (240, 120)], rid=2, net="n")]
        self.assertEqual(dd.lint(v)[0], [])

    def test_gr_data_019_end_off_the_border(self) -> None:
        v = two_boxes(40, 240)
        v.lines = [line([(144, 128), (240, 128)])]
        self.assertIn("line R/1 (a -> b) does not end on the border of a", dd.lint(v)[0])

    def test_gr_data_019_two_ends_at_one_point(self) -> None:
        v = two_boxes(40, 240)
        v.lines = [line([(136, 128), (240, 128)]), line([(136, 128), (160, 128), (160, 144), (240, 144)], rid=2)]
        self.assertIn("lines R/1 and R/2 end at one point (136, 128)", dd.lint(v)[0])

    def test_gr_data_019_warns_on_crossings_and_long_lines(self) -> None:
        v = two_boxes(40, 240)
        v.lines = [line([(136, 120), (240, 120)])]
        for i in range(4):     # vertical lines from a's bottom to b's bottom, each crossing nothing but a long detour
            x = 64 + 8 * i
            v.lines.append(line([(x, 152), (x, 1200 + 8 * i), (280 + 8 * i, 1200 + 8 * i), (280 + 8 * i, 152)], rid=2 + i))
        v.lines.append(line([(40, 112), (16, 112), (16, 1300), (500, 1300), (500, 112), (336, 112)], rid=9))
        errors, warns = dd.lint(v)
        self.assertEqual(errors, [])
        self.assertTrue(any("line crossings for 2 tables" in w for w in warns), warns)
        self.assertTrue(any(w.startswith("line R/9") and "more than half the perimeter" in w for w in warns), warns)


class InDirectory(unittest.TestCase):
    """A temporary package directory with model.json (`self.source`) and a placement path."""

    source: dict

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.model = self.dir / "model.json"
        self.model.write_text(json.dumps(self.source), encoding="utf-8")
        self.layout = self.dir / "layout.json"

    def args(self, *extra: str) -> list[str]:
        return ["--model-json", str(self.model), "--layout", str(self.layout), *extra]


class Command(InDirectory):
    source = tiny()

    def test_gr_data_019_writes_then_checks(self) -> None:
        self.assertEqual(run(*self.args())[0], 0)
        self.assertTrue((self.dir / "Tiny_logical.svg").is_file())
        self.assertEqual(run(*self.args("--check"))[0], 0)

    def test_gr_data_019_stale_and_missing_diagrams_fail_the_check(self) -> None:
        run(*self.args())
        (self.dir / "Tiny_logical.svg").write_text("<svg/>\n", encoding="utf-8")
        (self.dir / "Tiny_physical.svg").unlink()
        code, out = run(*self.args("--check"))
        self.assertEqual(code, 1)
        self.assertIn("ERROR GR-DATA-019", out)
        self.assertIn("Tiny_logical.svg is outdated", out)
        self.assertIn("Tiny_physical.svg is missing", out)
        self.assertEqual((self.dir / "Tiny_logical.svg").read_text(encoding="utf-8"), "<svg/>\n")

    def test_gr_data_019_left_over_diagram_fails_the_check_and_is_removed(self) -> None:
        run(*self.args())
        old = self.dir / "Old_logical.svg"
        old.write_text("<svg/>\n", encoding="utf-8")
        code, out = run(*self.args("--check"))
        self.assertEqual(code, 1)
        self.assertIn("Old_logical.svg is not a diagram of the current model", out)
        self.assertEqual(run(*self.args())[0], 0)
        self.assertFalse(old.exists())

    def test_gr_data_019_diagram_without_model_json(self) -> None:
        self.model.unlink()
        self.assertEqual(run(*self.args("--check"))[0], 0)
        (self.dir / "Tiny_logical.svg").write_text("<svg/>\n", encoding="utf-8")
        code, out = run(*self.args("--check"))
        self.assertEqual(code, 1)
        self.assertIn("has no", out)

    def test_gr_data_019_no_route_is_an_error_and_both_diagrams_are_written_for_inspection(self) -> None:
        saved = dd.ROUNDS
        dd.ROUNDS = 0               # no negotiation round: no line gets a route
        try:
            code, out = run(*self.args())
            self.assertEqual(code, 1)
            self.assertIn("ERROR GR-DATA-019 logical: no route for R/1 (app_user -> depot) at the largest gap (200 px)", out)
            self.assertIn("ERROR GR-DATA-019 physical: no route for", out)
            for name in ("Tiny_logical.svg", "Tiny_physical.svg"):
                svg = (self.dir / name).read_text(encoding="utf-8")
                self.assertIn("<rect", svg)
                self.assertNotIn('stroke-dasharray', svg)        # no line was drawn
            code, out = run(*self.args("--check"))
            self.assertEqual(code, 1)
        finally:
            dd.ROUNDS = saved

    def test_write_layout_needs_a_model(self) -> None:
        self.model.unlink()
        code, out = run(*self.args("--write-layout"))
        self.assertEqual(code, 2)
        self.assertIn("nothing to place", out)
        self.assertFalse(self.layout.exists())

    def test_malformed_table_entry_names_the_field(self) -> None:
        bad = tiny()
        del bad["tables"][1]["kind"]
        self.model.write_text(json.dumps(bad), encoding="utf-8")
        code, out = run(*self.args())
        self.assertEqual(code, 1)
        self.assertIn("tables[1].kind is missing", out)

    def test_wrong_model_format(self) -> None:
        bad = tiny()
        bad["format"] = 1
        self.model.write_text(json.dumps(bad), encoding="utf-8")
        code, out = run(*self.args())
        self.assertEqual(code, 1)
        self.assertIn("format must be 2", out)


class Placement(InDirectory):
    source = fixture()

    def test_written_placement_reproduces_the_automatic_diagrams(self) -> None:
        self.assertEqual(run(*self.args())[0], 0)
        self.assertEqual(run(*self.args("--write-layout"))[0], 0)
        data = json.loads(self.layout.read_text(encoding="utf-8"))
        self.assertEqual(data["format"], 1)
        self.assertIn("outbox_event", data["physical"])
        self.assertEqual(run(*self.args("--check"))[0], 0)

    def test_pinned_tables_keep_their_cells(self) -> None:
        self.layout.write_text(json.dumps({"format": 1, "tables": {"role": [9, 0], "uom": [9, 1]}}), encoding="utf-8")
        layout = dd.load_layout(self.layout, fixture())
        result = dd.draw(fixture(), layout)
        self.assertEqual(result.errors, [])
        for view in dd.VIEWS:
            self.assertEqual(result.cells[view]["role"], (9, 0))
            self.assertEqual(result.cells[view]["uom"], (9, 1))
            self.assertEqual(len(set(result.cells[view].values())), len(result.cells[view]))

    def test_crowded_placement_still_routes(self) -> None:
        cells = {t["physical"]: [i % 3, i // 3] for i, t in enumerate(fixture()["tables"])}
        self.layout.write_text(json.dumps({"format": 1, "tables": cells}), encoding="utf-8")
        result = dd.draw(fixture(), dd.load_layout(self.layout, fixture()))
        self.assertEqual(result.errors, [])

    def errors_for(self, data) -> str:
        self.layout.write_text(data if isinstance(data, str) else json.dumps(data), encoding="utf-8")
        code, out = run(*self.args())
        self.assertEqual(code, 1, out)
        return out

    def test_invalid_placement_files(self) -> None:
        cases = [
            ("{", "not readable as JSON"),
            ([], "must be a JSON object"),
            ({"format": 1, "colours": {}}, "colours: unknown key"),
            ({"format": 2}, "format: must be 1"),
            ({"format": 1, "tables": []}, "tables: must be an object"),
            ({"format": 1, "tables": {"nope": [0, 0]}}, "tables.nope: the model has no such table"),
            ({"format": 1, "logical": {"outbox_event": [0, 0]}}, "logical.outbox_event: a technical table"),
            ({"format": 1, "tables": {"role": [0, -1]}}, "tables.role: must be [column, row]"),
            ({"format": 1, "tables": {"role": [0, True]}}, "tables.role: must be [column, row]"),
            ({"format": 1, "tables": {"role": [1, 1], "uom": [1, 1]}}, "role and uom are both in cell [1, 1]"),
        ]
        for data, message in cases:
            with self.subTest(message=message):
                self.assertIn(message, self.errors_for(data))


if __name__ == "__main__":
    unittest.main()
