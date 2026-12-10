"""Scripts and evals of the af-intake skill (spec 033 US2; FR-12, ADR-0023).

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CORE = Path(__file__).resolve().parents[2]
SKILL = CORE / "skills" / "af-intake"
ARCHIVE = SKILL / "scripts" / "archive.py"
EML = SKILL / "scripts" / "eml_to_md.py"
CHECK = CORE / "scripts" / "ci" / "check_sources.py"
REGISTER = CORE / "stacks" / "common" / "template" / "docs" / "sources" / "README.md"


class Archive(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        (self.root / "docs/sources").mkdir(parents=True)
        (self.root / "docs/sources/README.md").write_bytes(REGISTER.read_bytes())
        self.inbox = self.root / "chat"
        self.inbox.mkdir()

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def file(self, name: str, data: bytes) -> Path:
        path = self.inbox / name
        path.write_bytes(data)
        return path

    def archive(self, *args: str) -> dict:
        run = subprocess.run([sys.executable, str(ARCHIVE), *args], cwd=self.root, capture_output=True, text=True)
        result = json.loads(run.stdout)
        self.assertEqual(run.returncode, 0 if result["ok"] else 1)
        return result

    def check(self) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(CHECK), str(self.root)], capture_output=True, text=True)

    def test_first_source_and_new_version(self) -> None:
        one = self.archive("--file", str(self.file("Receptura.DOCX", b"v1")), "--title", "Receptura kremu", "--lang", "pl")
        self.assertEqual((one["id"], one["version"], one["supersedes"]), ("SRC-01", "v1", None))
        self.assertEqual(one["original"], "docs/sources/SRC-01-receptura-kremu/v1/original.docx")
        self.assertEqual((self.root / one["original"]).read_bytes(), b"v1")
        two = self.archive("--file", str(self.file("api.json", b"{}")), "--title", "Pricing API", "--lang", "en", "--slug", "pricing-api")
        self.assertEqual(two["citation"], "SRC-02@v1")
        again = self.archive("--file", str(self.file("r2.docx", b"v2")), "--title", "Receptura kremu", "--lang", "pl", "--new-version-of", "SRC-01")
        self.assertEqual((again["citation"], again["supersedes"]), ("SRC-01@v2", "SRC-01@v1"))
        register = (self.root / "docs/sources/README.md").read_text(encoding="utf-8")
        self.assertIn("| SRC-01 | v1 | Receptura kremu | SRC-01-receptura-kremu/v1/original.docx | pl |", register)
        self.assertRegex(register, r"\| SRC-01 \| v1 \|.*\| superseded \| – \|")
        self.assertRegex(register, r"\| SRC-01 \| v2 \|.*\| current \| SRC-01@v1 \|")
        run = self.check()
        self.assertEqual(run.returncode, 0, run.stdout)

    def test_refuses_files_already_archived(self) -> None:
        one = self.archive("--file", str(self.file("a.pdf", b"%PDF")), "--title", "A", "--lang", "en")
        refused = self.archive("--file", str(self.root / one["original"]), "--title", "A", "--lang", "en")
        self.assertIn("only incoming/ may be archived", refused["error"])

    def test_incoming_is_accepted(self) -> None:
        dropped = self.root / "docs/sources/incoming/spec.pdf"
        dropped.parent.mkdir()
        dropped.write_bytes(b"%PDF")
        result = self.archive("--file", str(dropped), "--title", "Spec", "--lang", "en")
        self.assertTrue(result["ok"])
        # the drop folder is emptied, so the router's gate incoming-sources opens (F1.19 C-1)
        self.assertEqual(result["removed"], "docs/sources/incoming/spec.pdf")
        self.assertFalse(dropped.exists())
        self.assertEqual((self.root / result["original"]).read_bytes(), b"%PDF")

    def test_file_outside_incoming_is_kept(self) -> None:
        kept = self.file("brief.pdf", b"%PDF-brief")
        result = self.archive("--file", str(kept), "--title", "Brief", "--lang", "en")
        self.assertIsNone(result["removed"])
        self.assertTrue(kept.exists())

    def test_refuses_a_registered_hash(self) -> None:
        one = self.archive("--file", str(self.file("a.pdf", b"same")), "--title", "A", "--lang", "en")
        before = (self.root / "docs/sources/README.md").read_bytes()
        dropped = self.root / "docs/sources/incoming/copy.pdf"
        dropped.parent.mkdir()
        dropped.write_bytes(b"same")
        refused = self.archive("--file", str(dropped), "--title", "A again", "--lang", "en")
        self.assertIn(f"already archived as {one['citation']}", refused["error"])
        again = self.archive("--file", str(dropped), "--title", "A", "--lang", "en", "--new-version-of", "SRC-01")
        self.assertIn("already archived as SRC-01@v1", again["error"])
        self.assertEqual((self.root / "docs/sources/README.md").read_bytes(), before)
        self.assertTrue(dropped.exists())

    def test_unknown_source_for_new_version(self) -> None:
        refused = self.archive("--file", str(self.file("a.pdf", b"x")), "--title", "A", "--lang", "en", "--new-version-of", "SRC-09")
        self.assertIn("SRC-09 is not in the register", refused["error"])
        self.assertEqual(list((self.root / "docs/sources").iterdir()), [self.root / "docs/sources/README.md"])


class EmlToMarkdown(unittest.TestCase):
    def test_headers_body_and_attachments(self) -> None:
        eml = (
            "From: Jan Kowalski <jan@example.com>\r\nTo: zespol@example.com\r\nSubject: =?utf-8?q?Zmiana_receptury?=\r\n"
            "Date: Mon, 30 Nov 2026 09:00:00 +0100\r\nMIME-Version: 1.0\r\n"
            'Content-Type: multipart/mixed; boundary="b"\r\n\r\n'
            "--b\r\nContent-Type: text/plain; charset=utf-8\r\nContent-Transfer-Encoding: 8bit\r\n\r\n"
            "Faza wodna: zwiększyć o 5%.\r\n"
            '--b\r\nContent-Type: application/pdf\r\nContent-Disposition: attachment; filename="karta.pdf"\r\n'
            "Content-Transfer-Encoding: base64\r\n\r\nJVBERg==\r\n--b--\r\n"
        ).encode("utf-8")
        with tempfile.NamedTemporaryFile(suffix=".eml") as handle:
            handle.write(eml)
            handle.flush()
            run = subprocess.run([sys.executable, str(EML), handle.name], capture_output=True)
        text = run.stdout.decode("utf-8")
        self.assertEqual(run.returncode, 0)
        self.assertTrue(text.startswith("# Zmiana receptury\n"))
        self.assertIn("- **From**: Jan Kowalski <jan@example.com>", text)
        self.assertIn("Faza wodna: zwiększyć o 5%.", text)
        self.assertIn("- karta.pdf (application/pdf, 4 bytes)", text)


class Evals(unittest.TestCase):
    def test_evals_file_shape_and_inputs(self) -> None:
        data = json.loads((SKILL / "evals" / "evals.json").read_text(encoding="utf-8"))
        self.assertEqual(data["skill_name"], "af-intake")
        ids = [case["id"] for case in data["evals"]]
        self.assertEqual(len(ids), len(set(ids)))
        for case in data["evals"]:
            for key in ("prompt", "expected_output", "files", "expectations"):
                self.assertIn(key, case, case["id"])
            self.assertTrue(case["expectations"], case["id"])
            for rel in case["files"]:
                self.assertTrue((SKILL / "evals" / rel).is_file(), rel)
        langs = {case.get("lang") for case in data["evals"]}
        self.assertTrue({"pl", "en"} <= langs, langs)



class JiraIntakeInCore(unittest.TestCase):
    """af-intake serves core too (core FR-56, spec 449): the Jira intake part runs in both."""

    def test_no_product_scope_and_a_generated_copy_in_core(self) -> None:
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertNotIn("kind:product", text.split("---", 2)[1])
        self.assertTrue((CORE / ".claude" / "skills" / "af-intake" / "SKILL.md").is_file())

    def test_claim_comes_before_the_fetch(self) -> None:
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertLess(text.index("--add-assignee @me"), text.index("tracker_read.py fetch N"))


if __name__ == "__main__":
    unittest.main()

