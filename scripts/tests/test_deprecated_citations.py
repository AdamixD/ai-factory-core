"""No deprecated requirement is cited outside docs/ and specs/ (spec 102 FR-001; CR-001).

A changed requirement gets a new row and the old one becomes `deprecated (→ X)`
(docs/requirements/requirements.md). `docs/` and `specs/` keep citing the old ID where
they record history; every other tracked text file cites the current one. Files that
reach products or hold product fixtures (`skills/`, `agents/`, `.claude/`, `stacks/`,
any `tests/` or `evals/` directory) use bare IDs for a product's own records (a
fixture's example IDs), so there `core <ID>` is a citation of core and a bare ID
is one only where core speaks for itself: the module docstring and the `#` comments of
`scripts/` and `generator/` (their tests too) and of `stacks/<stack>/managed/`. Everywhere
else (AGENTS.md, workflows, scripts, the generator) every bare ID is a citation too.
The test names `path:line`, the ID and X.

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import ast
import io
import re
import subprocess
import tokenize
import unittest
import warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REGISTER = ROOT / "docs" / "requirements" / "requirements.md"
HISTORY = ("docs/", "specs/")
SUFFIXES = {".md", ".py", ".sh", ".yml", ".yaml", ".json", ".toml", ".ts", ".tsx", ".txt"}
PRODUCT_FACING = ("skills/", "agents/", ".claude/", ".github/skills/", "stacks/")  # .github/skills: spec 463
FIXTURE_PARTS = {"tests", "evals"}
CORE_VOICE = re.compile(r"^(?:scripts/|generator/|stacks/[^/]+/managed/)")
ROW = re.compile(r"^\|\s*(N?FR-\d{2,3})\s*\|.*\|\s*deprecated \(→ ([^)]+)\)\s*\|\s*$")


def deprecated(register: str) -> dict[str, str]:
    """Map each deprecated FR or NFR of the register to its replacement."""
    return {match.group(1): match.group(2).strip()
            for match in map(ROW.match, register.splitlines()) if match}


def violations(text: str, ids: dict[str, str], bare_at: set[int] | None = None) -> list[str]:
    """Deprecated IDs cited in `text`: as `core <ID>` on every line, bare on the lines
    `bare_at` (all lines when it is None)."""
    if not ids:
        return []
    alternatives = "(" + "|".join(map(re.escape, sorted(ids))) + r")(?![\w-])"
    prefixed = re.compile(r"\b(?:ai-factory-)?core " + alternatives)
    bare = re.compile(r"(?<![\w-])" + alternatives)
    found = []
    for number, line in enumerate(text.splitlines(), start=1):
        pattern = bare if bare_at is None or number in bare_at else prefixed
        found += [f"{number}: {match.group(1)} is deprecated (→ {ids[match.group(1)]})"
                  for match in pattern.finditer(line)]
    return found


def product_context(path: str) -> bool:
    """Product-facing or fixture files, where a bare ID names a product's record."""
    return path.startswith(PRODUCT_FACING) or bool(FIXTURE_PARTS & set(Path(path).parts[:-1]))


def core_voice_lines(path: str, text: str) -> set[int]:
    """Lines where a product-context file of core's own tooling speaks for core: the
    Python module docstring and comments of `scripts/`, `generator/` and
    `stacks/<stack>/managed/` (Python: comment tokens, so a `#` inside a string is data;
    other files: lines that start with `#`)."""
    if not CORE_VOICE.match(path):
        return set()
    if not path.endswith(".py"):
        return {number for number, line in enumerate(text.splitlines(), start=1) if line.lstrip().startswith("#")}
    lines: set[int] = set()
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", SyntaxWarning)
            module = ast.parse(text)
        lines |= {token.start[0] for token in tokenize.generate_tokens(io.StringIO(text).readline)
                  if token.type == tokenize.COMMENT}
    except (SyntaxError, tokenize.TokenError):
        return lines
    first = module.body[0] if module.body else None
    if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str):
        lines |= set(range(first.lineno, first.end_lineno + 1))
    return lines


def bare_lines(path: str, text: str) -> set[int] | None:
    """The lines of `path` where a bare ID is a citation of core (None: every line)."""
    return core_voice_lines(path, text) if product_context(path) else None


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
        self.assertEqual(violations("| US-01 | FR-90 |\n(core FR-90; ai-factory-core NFR-90)\n# FR-90", ids, {3}),
                         ["2: FR-90 is deprecated (→ FR-91)", "2: NFR-90 is deprecated (→ NFR-91)",
                          "3: FR-90 is deprecated (→ FR-91)"])

    def test_scope(self) -> None:
        for path in ("skills/af-pr/SKILL.md", ".claude/skills/af-pr/SKILL.md", ".github/skills/speckit-plan/SKILL.md",
                     "agents/af-reviewer.md",
                     "stacks/common/managed/review.yml", "scripts/tests/test_x.py",
                     "skills/af-factory/evals/evals.json", "generator/tests/fixtures/a.md"):
            self.assertTrue(product_context(path), path)
        for path in ("AGENTS.md", ".github/workflows/ci.yml", "scripts/merge-pr.sh",
                     "scripts/ci/check_review_record.py", "generator/factory_sync.py"):
            self.assertFalse(product_context(path), path)
            self.assertIsNone(bare_lines(path, "x"), path)

    def test_core_voice(self) -> None:
        python = ('#!/usr/bin/env python3\n"""Check X (FR-90,\nADR-0030)."""\nROWS = "| FR-90 |"\n# FR-90\n'
                  'DOC = """\n# FR-90 heading\n"""\n')
        self.assertEqual(bare_lines("scripts/tests/test_x.py", python), {1, 2, 3, 5})
        self.assertEqual(violations(python, {"FR-90": "FR-91"}, bare_lines("scripts/tests/test_x.py", python)),
                         ["2: FR-90 is deprecated (→ FR-91)", "5: FR-90 is deprecated (→ FR-91)"])
        shell = "#!/usr/bin/env bash\n# Test Y (FR-90).\nprintf '| FR-90 |'\n"
        self.assertEqual(bare_lines("scripts/tests/test_y.sh", shell), {1, 2})
        self.assertEqual(bare_lines("stacks/common/managed/review.yml", "name: r\n# (FR-90)\n"), {2})
        self.assertEqual(bare_lines("stacks/react/template/docs/a.md", "# FR-90\n"), set())
        self.assertEqual(bare_lines("skills/af-factory/evals/evals.json", "# FR-90\n"), set())

    def test_register_has_deprecated_rows(self) -> None:
        self.assertTrue(deprecated(REGISTER.read_text(encoding="utf-8")))

    def test_files_outside_docs_and_specs(self) -> None:
        ids = deprecated(REGISTER.read_text(encoding="utf-8"))
        files = scanned_files()
        self.assertTrue(files)
        found = [f"{path}:{violation}" for path in files
                 for text in [(ROOT / path).read_text(encoding="utf-8", errors="replace")]
                 for violation in violations(text, ids, bare_lines(path, text))]
        self.assertEqual(found, [])


if __name__ == "__main__":
    unittest.main()
