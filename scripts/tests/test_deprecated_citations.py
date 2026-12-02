"""No deprecated requirement is cited outside docs/ and specs/ (spec 102 FR-001; CR-001).

A changed requirement gets a new row and the old one becomes `deprecated (→ X)`
(docs/requirements/requirements.md). `docs/` and `specs/` keep citing the old ID where
they record history; every other tracked text file cites the current one. Files that
reach products or hold product fixtures (`skills/`, `agents/`, `.claude/`, `stacks/`,
any `tests/` or `evals/` directory) use bare IDs for a product's own records (the
`FR-01` of an example), so there only `core <ID>` is a citation of core; everywhere
else (AGENTS.md, workflows, scripts, the generator) a bare ID is one too. The test
names `path:line`, the ID and X.

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REGISTER = ROOT / "docs" / "requirements" / "requirements.md"
HISTORY = ("docs/", "specs/")
SUFFIXES = {".md", ".py", ".sh", ".yml", ".yaml", ".json", ".toml", ".ts", ".tsx", ".txt"}
PRODUCT_FACING = ("skills/", "agents/", ".claude/", "stacks/")
FIXTURE_PARTS = {"tests", "evals"}
ROW = re.compile(r"^\|\s*(N?FR-\d{2,3})\s*\|.*\|\s*deprecated \(→ ([^)]+)\)\s*\|\s*$")


def deprecated(register: str) -> dict[str, str]:
    """Map each deprecated FR or NFR of the register to its replacement."""
    return {match.group(1): match.group(2).strip()
            for match in map(ROW.match, register.splitlines()) if match}


def violations(text: str, ids: dict[str, str], qualified_only: bool = False) -> list[str]:
    """Deprecated IDs cited in `text`; with `qualified_only`, only as `core <ID>`."""
    if not ids:
        return []
    prefix = r"\b(?:ai-factory-)?core " if qualified_only else r"(?<![\w-])"
    pattern = re.compile(prefix + "(" + "|".join(map(re.escape, sorted(ids))) + r")(?![\w-])")
    return [f"{number}: {match.group(1)} is deprecated (→ {ids[match.group(1)]})"
            for number, line in enumerate(text.splitlines(), start=1)
            for match in pattern.finditer(line)]


def qualified_only(path: str) -> bool:
    """Product-facing or fixture files, where a bare ID names a product's record."""
    return path.startswith(PRODUCT_FACING) or bool(FIXTURE_PARTS & set(Path(path).parts[:-1]))


def scanned_files() -> list[str]:
    listed = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, check=True,
                            capture_output=True, text=True).stdout.split("\0")
    return sorted(path for path in listed
                  if path and not path.startswith(HISTORY) and Path(path).suffix in SUFFIXES
                  and (ROOT / path).is_file())


class DeprecatedCitations(unittest.TestCase):
    def test_register(self) -> None:
        register = ("| FR-90 | Old | Must | F1 | … | issue #1 | deprecated (→ FR-91) |\n"
                    "| FR-91 | New | Must | F1 | … | CR-009; replaces FR-90 | accepted |\n"
                    "| NFR-90 | Old | Must | F1 | … | issue #1 | deprecated (→ NFR-91) |")
        self.assertEqual(deprecated(register), {"FR-90": "FR-91", "NFR-90": "NFR-91"})

    def test_rule(self) -> None:
        ids = {"FR-90": "FR-91", "NFR-90": "NFR-91"}
        self.assertEqual(violations("cites core FR-91 and NFR-91\nNFR-901, FR-900", ids), [])
        self.assertEqual(violations("ok\n(FR-90, ADR-0030) and `NFR-90`", ids),
                         ["2: FR-90 is deprecated (→ FR-91)", "2: NFR-90 is deprecated (→ NFR-91)"])
        self.assertEqual(violations("FR-90", {}), [])
        self.assertEqual(violations("| US-01 | FR-90 |\n(core FR-90; ai-factory-core NFR-90)", ids, qualified_only=True),
                         ["2: FR-90 is deprecated (→ FR-91)", "2: NFR-90 is deprecated (→ NFR-91)"])

    def test_scope(self) -> None:
        for path in ("skills/af-pr/SKILL.md", ".claude/skills/af-pr/SKILL.md", "agents/af-reviewer.md",
                     "stacks/common/managed/review.yml", "scripts/tests/test_x.py",
                     "skills/af-factory/evals/evals.json", "generator/tests/fixtures/a.md"):
            self.assertTrue(qualified_only(path), path)
        for path in ("AGENTS.md", ".github/workflows/ci.yml", "scripts/merge-pr.sh",
                     "scripts/ci/check_review_record.py", "generator/factory_sync.py"):
            self.assertFalse(qualified_only(path), path)

    def test_register_has_deprecated_rows(self) -> None:
        self.assertTrue(deprecated(REGISTER.read_text(encoding="utf-8")))

    def test_files_outside_docs_and_specs(self) -> None:
        ids = deprecated(REGISTER.read_text(encoding="utf-8"))
        files = scanned_files()
        self.assertTrue(files)
        found = [f"{path}:{violation}" for path in files
                 for violation in violations((ROOT / path).read_text(encoding="utf-8", errors="replace"), ids,
                                             qualified_only(path))]
        self.assertEqual(found, [])


if __name__ == "__main__":
    unittest.main()
