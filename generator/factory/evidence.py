"""Checks that cite a guardrail ID (ADR-0058 "Coverage evidence").

One implementation for CI `MUST coverage` (`scripts/ci/check_must_coverage.py`) and the
policies index of products (`index.py`). A check cites a rule when its name contains the ID:
- a CI step `name:` of a workflow file;
- a Python `def test…` or `class` whose name holds `gr_<dom>_<nnn>` (any case) when neither it
  nor an enclosing class has a decorator naming `skip` (read with `ast`);
- the title of a TypeScript `it`, `test` or `describe` call in code (not in a comment or a
  string), optionally `.only`, `.concurrent` or `.sequential`, never `.skip`, `.todo` or `.fails`.
Comments are never evidence. In a git work tree only tracked and new unignored files are read.
"""

from __future__ import annotations

import ast
import os
import re
import subprocess
import warnings
from dataclasses import dataclass
from pathlib import Path

import yaml

ID = re.compile(r"GR-[A-Z]{2,5}-\d{3}")
PY_ID = re.compile(r"gr_([a-z]{2,5})_(\d{3})", re.IGNORECASE)
TS_TITLE = re.compile(
    r"(?<![\w.$])(?:it|test|describe)(?:\.(?:only|concurrent|sequential))*\s*\(\s*([\"'`])((?:\\.|(?!\1).)*)\1"
)
TS_SUFFIXES = (".test.ts", ".test.tsx", ".spec.ts", ".spec.tsx")


@dataclass(frozen=True)
class Check:
    layer: str
    where: str  # path:line
    name: str


def files_under(root: Path, base: str, suffixes: tuple[str, ...], prefix: str = "") -> list[Path]:
    """Files under `base`: in a git work tree the tracked and new unignored ones, else every file."""
    start = root / base
    if not start.is_dir():
        return []
    paths: list[Path] | None = None
    if (root / ".git").exists():
        try:
            listed = subprocess.run(
                ["git", "-C", str(root), "ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", base],
                capture_output=True,
            )
        except FileNotFoundError:  # no git binary: fall back to every file
            listed = None
        if listed is not None and listed.returncode == 0:
            paths = [root / os.fsdecode(raw) for raw in listed.stdout.split(b"\0") if raw]
    if paths is None:
        paths = [p for p in start.rglob("*") if p.is_file()]
    return sorted(
        p for p in paths
        if p.is_file() and "node_modules" not in p.parts and p.name.startswith(prefix) and p.name.endswith(suffixes)
    )


def test_files(root: Path, base: str) -> list[Path]:
    return files_under(root, base, (".py",), "test_") + files_under(root, base, TS_SUFFIXES)


def is_test_file(name: str) -> bool:
    """Whether a file name is a test file read for evidence (the rule of `test_files`)."""
    return (name.startswith("test_") and name.endswith(".py")) or name.endswith(TS_SUFFIXES)


def workflow_checks(layer: str, path: Path, where: str, errors: list[str]) -> list[Check]:
    """CI steps of one workflow file whose `name:` cites an ID; `where` is the path to report."""
    try:
        text = path.read_text(encoding="utf-8")
        workflow = yaml.safe_load(text) or {}
    except (OSError, yaml.YAMLError) as exc:
        errors.append(f"{where}: cannot read the workflow: {exc}")
        return []
    checks: list[Check] = []
    lines = text.splitlines()
    for job in (workflow.get("jobs") or {}).values():
        for step in (job or {}).get("steps") or []:
            name = str(step.get("name", "")) if isinstance(step, dict) else ""
            if ID.search(name):
                line = next((i for i, text in enumerate(lines, 1) if name in text), 0)
                checks.append(Check(layer, f"{where}:{line}", name))
    return checks


def ts_code(text: str) -> tuple[str, set[int]]:
    """The text with comments blanked (newlines kept) and the offsets inside string literals."""
    out = list(text)
    strings: set[int] = set()
    i, n = 0, len(text)
    while i < n:
        two = text[i : i + 2]
        if two in ("//", "/*"):
            end = text.find("\n" if two == "//" else "*/", i + 2)
            end = n if end == -1 else (end if two == "//" else end + 2)
            for j in range(i, end):
                if out[j] != "\n":
                    out[j] = " "
            i = end
        elif text[i] in "\"'`":
            quote, j = text[i], i + 1
            while j < n and text[j] != quote and not (quote != "`" and text[j] == "\n"):
                j += 2 if text[j] == "\\" else 1
            strings.update(range(i + 1, j))
            i = j + 1
        else:
            i += 1
    return "".join(out), strings


def skipped(node: ast.AST) -> bool:
    return any("skip" in ast.unparse(d).lower() for d in getattr(node, "decorator_list", ()))


def python_checks(layer: str, where: str, tree: ast.Module) -> list[Check]:
    """Test functions and classes named with a rule ID, unless they or a class around them are skipped."""
    checks: list[Check] = []

    def visit(node: ast.AST, inside_skipped: bool) -> None:
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                off = inside_skipped or skipped(child)
                is_test = isinstance(child, ast.ClassDef) or child.name.startswith("test")
                ids = [f"GR-{d.upper()}-{n}" for d, n in PY_ID.findall(child.name)]
                if ids and is_test and not off:
                    checks.append(Check(layer, f"{where}:{child.lineno}", " ".join(ids) + f" ({child.name})"))
                visit(child, off)

    visit(tree, False)
    return checks


def ts_checks(layer: str, where: str, text: str) -> list[Check]:
    """Titles of TypeScript `it` / `test` / `describe` calls in code that cite an ID."""
    checks: list[Check] = []
    code, strings = ts_code(text)
    for match in TS_TITLE.finditer(code):
        if match.start() not in strings and ID.search(match.group(2)):
            number = code.count("\n", 0, match.start()) + 1
            checks.append(Check(layer, f"{where}:{number}", match.group(2)))
    return checks


def test_file_checks(layer: str, path: Path, where: str, errors: list[str]) -> list[Check]:
    """Tests of one Python or TypeScript test file that cite an ID; `where` is the path to report."""
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        errors.append(f"{where}: cannot read the test file: {exc}")
        return []
    if path.suffix == ".py":
        try:
            with warnings.catch_warnings():  # a test file's own warnings (escapes) are not ours
                warnings.simplefilter("ignore")
                tree = ast.parse(text, filename=where)
        except SyntaxError as exc:
            errors.append(f"{where}:{exc.lineno}: cannot parse the test file: {exc.msg}")
            return []
        return python_checks(layer, where, tree)
    return ts_checks(layer, where, text)
