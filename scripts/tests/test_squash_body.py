"""Squash commit body from the pull request description (spec 057 US3, FR-011).

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "squash_body.py"
TEMPLATE = Path(__file__).resolve().parents[2] / ".github" / "pull_request_template.md"


def run(text: str, *args: str) -> str:
    return subprocess.run([sys.executable, str(SCRIPT), *args], input=text, capture_output=True, text=True, check=True).stdout


class SquashBody(unittest.TestCase):
    def test_template_comments_are_removed_and_sections_kept(self) -> None:
        body = run(TEMPLATE.read_text(encoding="utf-8").replace("<issue>", "57", 1))
        self.assertNotIn("<!--", body)
        self.assertNotIn("-->", body)
        self.assertTrue(body.startswith("Closes #57\n\nSpec:"), body)
        for heading in ("## What and why", "## IDs", "## Decisions", "## How it was checked"):
            self.assertIn(heading, body)
        self.assertNotIn("\n\n\n", body)

    def test_filled_description(self) -> None:
        text = "Closes #9\n\n<!-- title hint -->\n\nSpec: lean path\n\n## Decisions\n<!-- Q → A -->\n- Q: x? → A: y.\n"
        self.assertEqual(run(text), "Closes #9\n\nSpec: lean path\n\n## Decisions\n\n- Q: x? → A: y.\n")

    def test_multiline_comment(self) -> None:
        self.assertEqual(run("a\n<!--\nline one\nline two\n-->\nb\n"), "a\n\nb\n")

    def test_comment_inside_a_code_span_is_kept(self) -> None:
        text = "Use `<!--` to open a comment.\n\nmore text -->\n"
        self.assertEqual(run(text), text)

    def test_comment_inside_a_fence_is_kept(self) -> None:
        text = "Example:\n\n```html\n<!-- kept -->\n```\n\n<!-- removed -->\nend\n"
        self.assertEqual(run(text), "Example:\n\n```html\n<!-- kept -->\n```\n\nend\n")

    def test_whitespace_inside_a_fence_is_kept(self) -> None:
        text = "x\n\n```\na = 1  \n\n\n\nb\n```\n"
        self.assertEqual(run(text), text)

    def test_stray_backtick_does_not_protect_a_later_paragraph(self) -> None:
        self.assertEqual(run("a ` stray\n\n<!-- hint -->\nand `x`\n"), "a ` stray\n\nand `x`\n")

    def test_unclosed_comment_is_kept(self) -> None:
        self.assertEqual(run("text <!-- never closed\n"), "text <!-- never closed\n")

    def test_co_authored_by_trailers_are_appended_once(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            messages = Path(tmp) / "messages.txt"
            messages.write_text("fix things\n\nCo-Authored-By: Claude <noreply@anthropic.com>\n"
                                "co-authored-by: Claude <noreply@anthropic.com>\nCo-Authored-By: Ann <ann@example.invalid>\n",
                                encoding="utf-8")
            body = run("Closes #1\n<!-- x -->\n", "--trailers-from", str(messages))
            self.assertEqual(body, "Closes #1\n\nCo-Authored-By: Claude <noreply@anthropic.com>\n"
                                   "Co-Authored-By: Ann <ann@example.invalid>\n")
            self.assertEqual(run("", "--trailers-from", str(messages)).count("Co-Authored-By"), 2)

    def test_crlf_and_empty(self) -> None:
        self.assertEqual(run("a\r\n<!-- x -->\r\nb\r\n"), "a\n\nb\n")
        self.assertEqual(run("<!-- only -->\n"), "")


if __name__ == "__main__":
    unittest.main()
