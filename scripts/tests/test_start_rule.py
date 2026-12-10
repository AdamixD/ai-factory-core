"""The always-on start rule and the Spec Kit Python rule in `AGENTS.md` (spec 464 AC US1/1, US1/3, US5/1;
core ADR-0090, ADR-0099, ADR-0104).

Core's own `AGENTS.md` carries both rules; every product gets them from the managed block
`stacks/common/agents-block.md`, which `factory init` and product sync write into its `AGENTS.md`,
and the template's "Start every session" points at that block.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CORE = ROOT / "AGENTS.md"
BLOCK = ROOT / "stacks/common/agents-block.md"
TEMPLATE = ROOT / "stacks/common/template/AGENTS.md"

# What the start rule must say (ADR-0090 as refined by ADR-0099, GR-CHAT-001)
START = (
    "the first answer of every session runs the `af-factory` skill",
    "python3 scripts/factory_status.py --json",
    "one to three recommendations",
    "a first message that names",
    "A start hook's brief state",
    "`/af-factory`, or the word \"menu\",",
)
# What the Spec Kit Python rule must say (ADR-0104)
SPECKIT = (
    "in the same command that runs a Spec Kit script",
    "`SPECKIT_PYTHON_EXECUTABLE=scripts/speckit-python <script>` in a POSIX shell",
    "`$env:SPECKIT_PYTHON_EXECUTABLE='scripts/speckit-python'; <script>` in PowerShell",
    "`.vscode/settings.json`",
)


def flat(path: Path) -> str:
    """The file's text with line breaks and indentation folded into single spaces."""
    return re.sub(r"\s+", " ", path.read_text(encoding="utf-8"))


class StartRule(unittest.TestCase):
    def test_core_and_the_product_block_hold_the_start_rule(self) -> None:
        for path in (CORE, BLOCK):
            text = flat(path)
            for phrase in START:
                with self.subTest(path=path.name, phrase=phrase):
                    self.assertIn(phrase.lower(), text.lower())

    def test_core_and_the_product_block_hold_the_speckit_python_rule(self) -> None:
        for path in (CORE, BLOCK):
            text = flat(path)
            for phrase in SPECKIT:
                with self.subTest(path=path.name, phrase=phrase):
                    self.assertIn(phrase.lower(), text.lower())

    def test_the_template_points_at_the_block_and_drops_the_old_rules(self) -> None:
        text = flat(TEMPLATE)
        self.assertIn("as the session-start rule in the block at the end of this file says", text)
        self.assertNotIn("other agents and terminals run", text)
        self.assertNotIn("other agents and terminals run", flat(CORE))

    def test_the_block_cites_core_ids(self) -> None:
        """A product has its own ADRs: the block cites core's with `core ` (as every distributed text does)."""
        text = flat(BLOCK)
        self.assertIn("(core ADR-0090, core ADR-0099)", text)
        self.assertIn("(core ADR-0104)", text)


if __name__ == "__main__":
    unittest.main()
