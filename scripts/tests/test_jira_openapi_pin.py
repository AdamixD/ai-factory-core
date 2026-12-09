"""The refresh of the pinned Jira OpenAPI extract (scripts/jira_openapi_pin.py; spec 424 FR-013, AC US4/3).

A synthetic upstream file – the committed extract plus an operation and a schema the bot does not
use – stands for a newer download: the script rebuilds the committed extract from it byte for
byte, drops what the bot does not call, keeps path-level parameters and transitive `$ref`s,
records the upstream sha256, and `--check` tells an equal extract from a different one.

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import contextlib
import copy
import hashlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import jira_openapi_pin as pin  # noqa: E402

COMMITTED = pin.EXTRACT.read_text(encoding="utf-8")


def upstream() -> dict:
    """The committed extract as an upstream file, with something the bot does not use."""
    document = json.loads(COMMITTED)
    document.pop("x-pin")
    document["paths"]["/rest/api/3/dashboard"] = {"get": {"operationId": "getAllDashboards", "responses": {
        "200": {"content": {"application/json": {"schema": {"$ref": "#/components/schemas/PageOfDashboards"}}}}}}}
    document["components"]["schemas"]["PageOfDashboards"] = {"type": "object"}
    return document


class Extract(unittest.TestCase):
    def test_rebuilds_the_committed_extract(self) -> None:
        committed = json.loads(COMMITTED)
        x_pin = committed["x-pin"]
        rebuilt = pin.render(pin.extract(upstream(), x_pin["sha256"], x_pin["fetched"]))
        self.assertEqual(rebuilt, COMMITTED)

    def test_keeps_only_the_bot_s_operations_and_their_schemas(self) -> None:
        document = pin.extract(upstream(), "0" * 64, "2026-12-09")
        self.assertNotIn("/rest/api/3/dashboard", document["paths"])
        self.assertNotIn("PageOfDashboards", document["components"]["schemas"])
        self.assertIn("IssueTypeWithStatus", document["components"]["schemas"])  # reached through an array's items
        self.assertIn("StatusCategory", document["components"]["schemas"])  # reached through another schema

    def test_path_level_parameters_are_kept(self) -> None:
        source = upstream()
        source["paths"]["/rest/api/3/myself"]["parameters"] = [{"name": "x", "in": "query"}]
        document = pin.extract(source, "0" * 64, "2026-12-09")
        self.assertEqual(document["paths"]["/rest/api/3/myself"]["parameters"], [{"name": "x", "in": "query"}])

    def test_an_operation_missing_upstream_fails(self) -> None:
        source = upstream()
        del source["paths"]["/rest/api/3/resolution/search"]
        with self.assertRaises(SystemExit) as caught:
            pin.extract(source, "0" * 64, "2026-12-09")
        self.assertIn("resolutions: GET /rest/api/3/resolution/search", str(caught.exception))


class CommandLine(unittest.TestCase):
    def run_pin(self, extract: Path, *args: str) -> tuple[int, str]:
        out = io.StringIO()
        with mock.patch.object(pin, "EXTRACT", extract), mock.patch.object(pin, "ROOT", extract.parent), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            return pin.main(list(args)), out.getvalue()

    def test_write_then_check(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp, "swagger-v3.v3.json")
            source.write_text(json.dumps(upstream()), encoding="utf-8")
            extract = Path(tmp, "extract.json")
            code, out = self.run_pin(extract, "--from", str(source), "--date", "2026-12-09")
            self.assertEqual(code, 0, out)
            sha = hashlib.sha256(source.read_bytes()).hexdigest()
            self.assertIn(f"upstream sha256 {sha}", out)
            self.assertEqual(json.loads(extract.read_text(encoding="utf-8"))["x-pin"],
                             {"source": pin.SOURCE, "sha256": sha, "fetched": "2026-12-09",
                              "operations": sorted(pin.tracker_sync.OPERATIONS)})
            self.assertEqual(self.run_pin(extract, "--from", str(source), "--check")[0], 0)
            changed = copy.deepcopy(upstream())
            changed["components"]["schemas"]["User"]["description"] = "changed upstream"
            source.write_text(json.dumps(changed), encoding="utf-8")
            code, out = self.run_pin(extract, "--from", str(source), "--check")
            self.assertEqual(code, 1)
            self.assertIn("differs", out)


if __name__ == "__main__":
    unittest.main()
