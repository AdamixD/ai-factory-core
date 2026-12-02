"""Issue forms of core and the product template (spec 108; ADR-0040, ADR-0043).

GitHub renders a form field's `description` as Markdown, so text such as `<nn>` outside a
code span is taken for an HTML tag and dropped. A form's top-level `description` is plain
text in the template chooser and is not checked.

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CORE_FORMS = ROOT / ".github/ISSUE_TEMPLATE"
TEMPLATE_FORMS = ROOT / "stacks/common/template/.github/ISSUE_TEMPLATE"
FIELD_DESCRIPTION = re.compile(r"^\s+description:\s*(.*)$")
CODE_SPAN = re.compile(r"`[^`]*`")
TAG_LIKE = re.compile(r"<[^>\s]*>")


def problems(path: Path) -> list[str]:
    """`<…>` outside code spans in the field descriptions of one form."""
    found = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        match = FIELD_DESCRIPTION.match(line)
        if match and TAG_LIKE.search(CODE_SPAN.sub("", match.group(1))):
            found.append(f"{path.relative_to(ROOT)}:{number}: {match.group(1)}")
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

    def test_the_rule_flags_a_bare_placeholder(self) -> None:
        self.assertTrue(TAG_LIKE.search(CODE_SPAN.sub("", "The ID (T-<nn>); otherwise none.")))
        self.assertFalse(TAG_LIKE.search(CODE_SPAN.sub("", "The ID (`T-<nn>`); otherwise none.")))


if __name__ == "__main__":
    unittest.main()
