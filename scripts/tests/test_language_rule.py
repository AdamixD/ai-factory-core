"""Every text that states the language rule states the same one (spec 072, constitution VIII).

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
# Core's constitution, the product constitution template, both AGENTS.md and the standards checklist.
TEXTS = (
    ".specify/memory/constitution.md",
    "speckit/presets/ai-factory-base/templates/constitution-template.md",
    "AGENTS.md",
    "stacks/common/template/AGENTS.md",
    "skills/af-code-review/references/axis-standards.md",
)
OLD_RULE = re.compile(r"everything in (this|the) repository[^.]*is in english", re.IGNORECASE)


def text(path: str) -> str:
    return " ".join((ROOT / path).read_text(encoding="utf-8").split())


class LanguageRule(unittest.TestCase):
    def test_every_text_states_the_data_rule(self) -> None:
        for path in TEXTS:
            with self.subTest(path=path):
                body = text(path)
                self.assertRegex(body, r"(writes|What the repository writes)[^.]*in English", "what the repository writes is in English")
                self.assertRegex(body, r"keeps? its language", "data in another language keeps its language")
                self.assertIsNone(OLD_RULE.search(body), "the absolute rule of constitution 1.1.0 is gone")

    def test_every_text_names_the_kinds_of_data(self) -> None:
        for path in TEXTS[:2] + TEXTS[3:]:
            with self.subTest(path=path):
                body = text(path)
                self.assertRegex(body, r"(UI|user interface) translations|translations of the user interface")
                self.assertRegex(body, r"verbatim|quoted")
                self.assertRegex(body, r"source")


if __name__ == "__main__":
    unittest.main()
