"""Issue forms of core and the product template (spec 108; ADR-0040, ADR-0043).

GitHub renders a form field's `description` as Markdown, so text such as `<nn>` outside a
code span is taken for an HTML tag and dropped. A form's top-level `description` is plain
text in the template chooser and is not checked.

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import re
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CORE_FORMS = ROOT / ".github/ISSUE_TEMPLATE"
TEMPLATE_FORMS = ROOT / "stacks/common/template/.github/ISSUE_TEMPLATE"
FIELD_DESCRIPTION = re.compile(r"^(\s+)description:\s*(.*)$")
BLOCK_SCALAR = re.compile(r"[|>][+-]?\s*$")
CODE_SPAN = re.compile(r"`[^`]*`")
TAG_LIKE = re.compile(r"<[^>\s]*>")


def bare_tag(text: str) -> bool:
    """True when `text` has `<…>` outside code spans (Markdown would drop it)."""
    return bool(TAG_LIKE.search(CODE_SPAN.sub("", text)))


def problems(path: Path) -> list[str]:
    """`path:line: text` for each field description line with a bare `<…>`, block scalars included."""
    shown = path.relative_to(ROOT) if path.is_relative_to(ROOT) else path
    lines = path.read_text(encoding="utf-8").splitlines()
    found = []
    for number, line in enumerate(lines, 1):
        match = FIELD_DESCRIPTION.match(line)
        if not match:
            continue
        indent, value = len(match.group(1)), match.group(2)
        texts = [(number, value)]
        if BLOCK_SCALAR.fullmatch(value):  # `description: |` – the text is on the deeper lines below
            texts = []
            for offset, follow in enumerate(lines[number:], number + 1):
                if follow.strip() and len(follow) - len(follow.lstrip()) <= indent:
                    break
                texts.append((offset, follow.strip()))
        found += [f"{shown}:{at}: {text}" for at, text in texts if bare_tag(text)]
    return found


class IssueForms(unittest.TestCase):
    def test_field_descriptions_keep_placeholders_in_code_spans(self) -> None:
        found = [problem for path in sorted(CORE_FORMS.glob("*.yml")) for problem in problems(path)]
        self.assertEqual(found, [], "\n".join(found))

    def test_template_forms_equal_core(self) -> None:
        core = {path.name: path.read_text(encoding="utf-8") for path in CORE_FORMS.glob("*.yml")}
        template = {path.name: path.read_text(encoding="utf-8") for path in TEMPLATE_FORMS.glob("*.yml")}
        self.assertTrue(core, "no issue forms in core")
        self.assertEqual(template, core)

    def test_a_bare_placeholder_is_named_by_file_and_line(self) -> None:
        form = (
            "name: Task\n"
            "description: A roadmap task T-<nn>.\n"
            "body:\n"
            "  - type: input\n"
            "    attributes:\n"
            "      label: Roadmap item\n"
            "      description: The ID (T-<nn>); otherwise none.\n"
            "  - type: input\n"
            "    attributes:\n"
            "      label: Kept\n"
            "      description: The ID (`T-<nn>`).\n"
            "  - type: textarea\n"
            "    attributes:\n"
            "      label: Block\n"
            "      description: |\n"
            "        First line.\n"
            "        The ID US-<nn> again.\n"
            "      placeholder: none\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "task.yml"
            path.write_text(form, encoding="utf-8")
            self.assertEqual(problems(path), [f"{path}:7: The ID (T-<nn>); otherwise none.",
                                              f"{path}:17: The ID US-<nn> again."])


if __name__ == "__main__":
    unittest.main()
