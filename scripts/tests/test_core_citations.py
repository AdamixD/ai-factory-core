"""Skills and agents cite core IDs with the prefix `core` (spec 096 FR-007; F1.19 D-1).

Products receive `skills/` (without `evals/`) and `agents/`, and have their own
requirements, ADRs, specs and constitution: an unqualified `FR-21` or `ADR-0034` there
names the product's record, not core's. Outside code spans and fenced blocks (where the
examples of product records live), every `FR-NN`, `NFR-NN`, `ADR-NNNN` and `spec NNN`
is preceded by `core ` (a spec's own requirement: `core spec 061 FR-003`), and no
constitution principle is cited by number: the principles of core and of a product are
numbered differently, so cite one by name.

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SUFFIXES = {".md", ".py", ".sh"}
FENCE = re.compile(r"^\s*(```|~~~)")
CODE_SPAN = re.compile(r"(`+)(?:(?!\1).)+?\1")
ID = re.compile(r"\b(?:N?FR-\d{2,3}|ADR-\d{4}|spec \d{3})\b")
QUALIFIED = re.compile(r"(?:core|ai-factory-core) (?:spec \d{3} )?$")
CONSTITUTION = re.compile(r"\bconstitution (?:principle )?[IVX]+\b")


def distributed_files() -> list[Path]:
    files = [path for path in (ROOT / "skills").rglob("*")
             if path.is_file() and path.suffix in SUFFIXES and "evals" not in path.relative_to(ROOT / "skills").parts]
    files += sorted((ROOT / "agents").glob("*.md"))
    return sorted(files)


def prose_lines(text: str) -> list[tuple[int, str]]:
    """Lines outside fenced blocks, with code spans removed."""
    lines: list[tuple[int, str]] = []
    fenced = False
    for number, line in enumerate(text.splitlines(), start=1):
        if FENCE.match(line):
            fenced = not fenced
            continue
        if not fenced:
            lines.append((number, CODE_SPAN.sub("", line)))
    return lines


def violations(text: str) -> list[str]:
    found: list[str] = []
    for number, line in prose_lines(text):
        for match in ID.finditer(line):
            if not QUALIFIED.search(line[:match.start()]):
                found.append(f"{number}: {match.group(0)} without `core `")
        for match in CONSTITUTION.finditer(line):
            found.append(f"{number}: {match.group(0)} – cite the principle by name")
    return found


class CoreCitations(unittest.TestCase):
    def test_rule(self) -> None:
        self.assertEqual(violations("Triage (core FR-21, core ADR-0034); core spec 061 FR-003; `FR-01` is an example."), [])
        self.assertEqual(violations("```\n| US-01 | FR-01 |\n```\nmixed: ai-factory-core ADR-0011"), [])
        self.assertEqual(violations("(FR-21, core ADR-0034) and spec 061"),
                         ["1: FR-21 without `core `", "1: spec 061 without `core `"])
        self.assertEqual(violations("in English (constitution VIII)"),
                         ["1: constitution VIII – cite the principle by name"])

    def test_distributed_skills_and_agents(self) -> None:
        files = distributed_files()
        self.assertTrue(files)
        for path in files:
            with self.subTest(path=path.relative_to(ROOT).as_posix()):
                self.assertEqual(violations(path.read_text(encoding="utf-8")), [])


if __name__ == "__main__":
    unittest.main()
